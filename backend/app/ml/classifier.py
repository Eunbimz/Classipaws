"""
ML classifier module.
Loads a Keras model (.keras format) and exposes a predict() function
that takes raw image bytes and returns (label, confidence).
"""

import logging
from io import BytesIO
from pathlib import Path

import numpy as np  # type: ignore
from PIL import Image, ImageOps  # type: ignore

logger = logging.getLogger(__name__)

# Module-level model reference — populated by load_model()
_model = None
_input_shape: tuple[int, int] = (224, 224)  # (height, width), updated on load

# Hardcoded exact class index mapping from the dataset (derived from class_id in list.txt).
# The class list is sorted case-insensitively, matching the dataset's target labels.
CLASS_NAMES = [
    "Abyssinian", "american_bulldog", "american_pit_bull_terrier", "basset_hound", "beagle",
    "Bengal", "Birman", "Bombay", "boxer", "British_Shorthair",
    "chihuahua", "Egyptian_Mau", "english_cocker_spaniel", "english_setter", "german_shorthaired",
    "great_pyrenees", "havanese", "japanese_chin", "keeshond", "leonberger",
    "Maine_Coon", "miniature_pinscher", "newfoundland", "Persian", "pomeranian",
    "pug", "Ragdoll", "Russian_Blue", "saint_bernard", "samoyed",
    "scottish_terrier", "shiba_inu", "Siamese", "Sphynx", "staffordshire_bull_terrier",
    "wheaten_terrier", "yorkshire_terrier"
]

# Set of cat breeds to dynamically check the species of a breed (the rest are Dogs)
CAT_BREEDS = {
    "Abyssinian", "Bengal", "Birman", "Bombay", "British_Shorthair",
    "Egyptian_Mau", "Maine_Coon", "Persian", "Ragdoll", "Russian_Blue",
    "Siamese", "Sphynx"
}



def load_model(model_path: str = None) -> None:
    """
    Load the Keras model from disk using tf.keras.models.load_model.

    This searches multiple directories including:
    - The path passed from config (if any)
    - Local folders: './models/' and './model/'
    - Parent folders: '../models/' and '../model/'
    - Absolute workspace paths
    """
    global _model, _input_shape

    # Construct candidate paths to search
    paths_to_try = []
    if model_path:
        paths_to_try.append(Path(model_path))

    paths_to_try.extend([
        Path("./models/modelv1.keras"),
        Path("./model/modelv1.keras"),
        Path("../models/modelv1.keras"),
        Path("../model/modelv1.keras"),
        Path("D:/Coding/Classipaws/model/modelv1.keras"),
        Path("D:/Coding/Classipaws/models/modelv1.keras")
    ])

    resolved_path = None
    for p in paths_to_try:
        resolved = p.resolve()
        if resolved.exists():
            resolved_path = resolved
            break

    if resolved_path is None:
        raise FileNotFoundError(
            f"Keras model 'modelv1.keras' not found. Tried paths: {[str(p) for p in paths_to_try]}"
        )

    logger.info(f"Loading Keras model from: {resolved_path}")
    import tensorflow as tf
    try:
        _model = tf.keras.models.load_model(str(resolved_path))
    except Exception as e:
        logger.error(f"Failed to load Keras model: {e}")
        raise RuntimeError(f"Failed to load Keras model: {e}") from e

    # Auto-detect expected input dimensions from the model (standard is 224x224)
    shape = _model.input_shape
    if isinstance(shape, list):
        shape = shape[0]
    if shape and len(shape) == 4:
        _input_shape = (shape[1], shape[2])
    else:
        _input_shape = (224, 224)

    logger.info(f"Model loaded successfully. Input shape: {_input_shape}, Output shape: {_model.output_shape}")


def preprocess_image(image_bytes: bytes) -> np.ndarray:
    """
    Preprocess raw image bytes for EfficientNet model inference.

    Steps:
        1. Open with PIL.
        2. Auto-rotate image based on EXIF orientation tags (avoids orientation skew).
        3. Force RGB conversion (removes alpha channels, converts greyscale).
        4. Resize to target dimensions (224, 224) explicitly using Bilinear interpolation.
        5. Convert to float32 numpy array, keeping the raw 0-255 scale (no division by 255).
        6. Expand dimensions to (1, 224, 224, 3) for batching.
    """
    # 1. Open the image
    image = Image.open(BytesIO(image_bytes))
    
    # 2. Transpose orientation if the image has EXIF rotation tags (prevents training/inference skew)
    image = ImageOps.exif_transpose(image)
    
    # 3. Force convert to RGB mode
    image = image.convert("RGB")
    
    # 4. Resize to target size explicitly using Bilinear interpolation
    target_width, target_height = _input_shape[1], _input_shape[0]
    image = image.resize((target_width, target_height), Image.BILINEAR)
    
    # 5. Convert to float32 numpy array (retains raw 0-255 range for EfficientNet internal scaling)
    img_array = np.array(image, dtype=np.float32)

    # 6. Expand dimensions to (1, height, width, 3)
    return np.expand_dims(img_array, axis=0)


def predict(image_bytes: bytes) -> list[dict]:
    """
    Run inference on raw image bytes and return the top 3 predictions.

    Returns:
        List of 3 dictionaries containing keys: 'breed', 'species', 'confidence'
    """
    if _model is None:
        raise RuntimeError("ML model is not loaded. Call load_model() first.")

    # Preprocess image
    input_tensor = preprocess_image(image_bytes)

    # Debugging logs: Log shape and pixel min/max range before inference
    min_pixel = float(input_tensor.min())
    max_pixel = float(input_tensor.max())
    logger.info(
        f"Inference input tensor - Shape: {input_tensor.shape}, "
        f"Min pixel value: {min_pixel:.2f}, Max pixel value: {max_pixel:.2f}"
    )

    # Run model prediction
    prediction = _model.predict(input_tensor, verbose=0)

    if prediction.shape[-1] == len(CLASS_NAMES):
        probs = prediction[0]
        # Get the indices of the top 3 classes sorted by probability descending
        top_indices = np.argsort(probs)[-3:][::-1]
        
        # Log raw top-3 probability values for debugging
        top_probs_log = [f"{CLASS_NAMES[idx]} (idx {idx}): {float(probs[idx]):.6f}" for idx in top_indices]
        logger.info(f"Raw top-3 predictions and probabilities: {top_probs_log}")

        results = []
        for idx in top_indices:
            breed_raw = CLASS_NAMES[idx]
            
            # Determine species dynamically using our CAT_BREEDS set
            species = "Cat" if breed_raw in CAT_BREEDS else "Dog"
            
            # Format breed name for display (e.g. "american_bulldog" -> "American Bulldog")
            breed = breed_raw.replace("_", " ").title()
            
            results.append({
                "breed": breed,
                "species": species,
                "confidence": round(float(probs[idx]) * 100, 1)
            })
            
        logger.info(f"Top prediction: {results[0]['breed']} ({results[0]['confidence']}%)")
        return results
    else:
        raise ValueError(
            f"Model output shape mismatch: expected {len(CLASS_NAMES)} classes, "
            f"but model outputted {prediction.shape[-1]} classes."
        )
