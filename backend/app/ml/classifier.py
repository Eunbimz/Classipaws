"""
ML classifier module.
Loads a Keras model (.keras format) and exposes a predict() function
that takes raw image bytes and returns (label, confidence).
"""

import logging
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

logger = logging.getLogger(__name__)

# Module-level model reference — populated by load_model()
_model = None
_input_shape: tuple[int, int] = (224, 224)  # (height, width), updated on load

# The 37 breeds the model was trained on
CAT_BREEDS = [
    "Bengal", "Birman", "Maine Coon", "British Shorthair", "Sphynx", 
    "Russian Blue", "Persian", "Ragdoll", "Siamese", "Abyssinian", 
    "Egyptian Mau", "Bombay"
]

DOG_BREEDS = [
    "american bulldog", "american pit bull terrier", "basset hound", "beagle", 
    "chihuahua", "german shorthaired", "english setter", "havanese", 
    "great pyrenees", "yorkshire terrier", "wheaten terrier", "japanese chin", 
    "leonberger", "pomeranian", "miniature pinscher", "saint bernard", "pug", 
    "samoyed", "shiba inu", "scottish terrier", "boxer", "keeshond", 
    "english cocker spaniel", "newfoundland", "staffordshire bull terrier"
]

# Combined list, sorted alphabetically (case-sensitive ASCII-betical) to match Keras directory loader
# Note: Since Cats are capitalized and Dogs are lowercase, in ASCII-betical sort,
# uppercase letters come before lowercase letters.
# This yields Cats at indices 0-11, and Dogs at indices 12-36.
OXFORD_PET_CLASSES = sorted(CAT_BREEDS + DOG_BREEDS)
CAT_BREEDS_SET = set(CAT_BREEDS)


def load_model(model_path: str = r"D:\Coding\Classipaws\model\modelv1.keras") -> None:
    """
    Load the Keras model from disk.

    This is called once at application startup (lifespan event).
    Uses tensorflow.keras to load the native .keras format.

    Args:
        model_path: Filesystem path to the .keras model file.
    """
    global _model, _input_shape

    resolved_path = Path(model_path).resolve()
    logger.info(f"Attempting to load model from: {resolved_path}")

    if not resolved_path.exists():
        # Fallback to the absolute workspace path
        fallback_path = Path(r"D:\Coding\Classipaws\model\modelv1.keras").resolve()
        logger.warning(f"Model not found at '{resolved_path}'. Trying fallback: {fallback_path}")
        if fallback_path.exists():
            resolved_path = fallback_path
        else:
            raise FileNotFoundError(
                f"Model file not found at primary path '{resolved_path}' or fallback '{fallback_path}'"
            )

    import tensorflow as tf
    try:
        _model = tf.keras.models.load_model(str(resolved_path))
    except Exception as e:
        logger.error(f"Failed to load Keras model from {resolved_path}: {e}")
        raise RuntimeError(f"Failed to load Keras model: {e}") from e

    # Auto-detect expected input dimensions from the model
    shape = _model.input_shape
    if isinstance(shape, list):
        shape = shape[0]
    if shape and len(shape) == 4:
        _input_shape = (shape[1], shape[2])
    else:
        _input_shape = (224, 224)

    logger.info(f"Model loaded successfully. Expected input shape: {_input_shape}")
    logger.info(f"Model output shape: {_model.output_shape}")


def preprocess_image(image_bytes: bytes) -> np.ndarray:
    """
    Preprocess raw image bytes for model inference.

    Steps:
        1. Open with PIL and convert to RGB.
        2. Resize to model's expected input dimensions.
        3. Convert to float numpy array.
        4. Add batch dimension.

    Args:
        image_bytes: Raw image file content.

    Returns:
        NumPy array of shape (1, height, width, 3).
    """
    image = Image.open(BytesIO(image_bytes)).convert("RGB")
    image = image.resize((_input_shape[1], _input_shape[0]))  # PIL uses (width, height)
    
    # Convert image to numpy array
    img_array = np.array(image, dtype=np.float32)

    # ── NOTE ON NORMALIZATION ────────────────────────────────────────────────
    # Our custom model uses an EfficientNetB0 backbone. Keras's EfficientNet
    # implementation includes a built-in Rescaling layer (1/255) as its first layer.
    # Therefore, the model expects inputs in the raw [0, 255] float range.
    # Dividing by 255.0 here causes double scaling, resulting in near-zero inputs
    # and incorrect static predictions (like Sphynx).
    #
    # Change normalization here depending on your backbone:
    # 1. Standard CNN/ResNet/MobileNet (no internal scaling):
    #    img_array = img_array / 255.0
    # 2. ResNet50 preprocess_input (zero-centered to [-1, 1] or channel-mean subtracted):
    #    from tensorflow.keras.applications.resnet50 import preprocess_input
    #    img_array = preprocess_input(img_array)
    # ──────────────────────────────────────────────────────────────────────────

    return np.expand_dims(img_array, axis=0)  # Add batch dim


def predict(image_bytes: bytes) -> list[dict]:
    """
    Run inference on raw image bytes.

    Args:
        image_bytes: Raw uploaded image content.

    Returns:
        List of 3 dictionaries with keys: 'breed', 'species', 'confidence'
        e.g. [{"breed": "Abyssinian", "species": "Cat", "confidence": 97.5}, ...]

    Raises:
        RuntimeError: If the model has not been loaded yet.
    """
    if _model is None:
        raise RuntimeError("ML model is not loaded. Call load_model() first.")

    # Preprocess the image
    input_tensor = preprocess_image(image_bytes)

    # Log min and max pixel values of the tensor before model.predict()
    min_pixel = float(input_tensor.min())
    max_pixel = float(input_tensor.max())
    logger.info(f"Input tensor to model - Shape: {input_tensor.shape}, Min pixel: {min_pixel:.2f}, Max pixel: {max_pixel:.2f}")

    # Run model prediction
    prediction = _model.predict(input_tensor, verbose=0)

    if prediction.shape[-1] == len(OXFORD_PET_CLASSES):
        probs = prediction[0]
        # Get the indices of the top 3 predictions
        top_indices = np.argsort(probs)[-3:][::-1]
        
        # Log the raw probability array for the top 3 predictions
        raw_probs_log = [f"{OXFORD_PET_CLASSES[idx]} (idx {idx}): {float(probs[idx]):.6f}" for idx in top_indices]
        logger.info(f"Raw top-3 model outputs: {raw_probs_log}")

        results = []
        for idx in top_indices:
            breed_raw = OXFORD_PET_CLASSES[idx]
            
            # Determine species using O(1) set lookup
            species = "Cat" if breed_raw in CAT_BREEDS_SET else "Dog"
            
            # Format breed name: "american bulldog" -> "American Bulldog"
            breed = breed_raw.replace("_", " ").title()
            
            results.append({
                "breed": breed,
                "species": species,
                "confidence": round(float(probs[idx]) * 100, 1)
            })
            
        logger.info(f"Prediction result: {results[0]['breed']} ({results[0]['confidence']}%)")
        return results
    else:
        raise ValueError(
            f"Model output shape mismatch: expected {len(OXFORD_PET_CLASSES)} classes, "
            f"but model outputted {prediction.shape[-1]} classes."
        )
