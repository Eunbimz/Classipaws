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
CLASS_NAMES = ["Cat", "Dog"]  # Index 0 = Cat, Index 1 = Dog (common convention)


def load_model(model_path: str) -> None:
    """
    Load the Keras model from disk.

    This is called once at application startup (lifespan event).
    Uses tensorflow.keras to load the native .keras format.

    Args:
        model_path: Filesystem path to the .keras model file.
    """
    global _model, _input_shape

    resolved_path = Path(model_path).resolve()
    logger.info(f"Loading Keras model from: {resolved_path}")

    if not resolved_path.exists():
        raise FileNotFoundError(f"Model file not found: {resolved_path}")

    import tensorflow as tf
    _model = tf.keras.models.load_model(str(resolved_path))

    # Auto-detect expected input dimensions from the model
    # input_shape is typically (None, height, width, channels)
    shape = _model.input_shape
    if isinstance(shape, list):
        shape = shape[0]  # Multi-input models — take the first
    if shape and len(shape) == 4:
        _input_shape = (shape[1], shape[2])  # (height, width)
    else:
        _input_shape = (224, 224)  # Fallback

    logger.info(f"Model loaded. Expected input shape: {_input_shape}")
    logger.info(f"Model output shape: {_model.output_shape}")


def preprocess_image(image_bytes: bytes) -> np.ndarray:
    """
    Preprocess raw image bytes for model inference.

    Steps:
        1. Open with PIL and convert to RGB.
        2. Resize to model's expected input dimensions.
        3. Normalise pixel values to [0, 1].
        4. Add batch dimension.

    Args:
        image_bytes: Raw image file content.

    Returns:
        NumPy array of shape (1, height, width, 3).
    """
    image = Image.open(BytesIO(image_bytes)).convert("RGB")
    image = image.resize((_input_shape[1], _input_shape[0]))  # PIL uses (width, height)
    img_array = np.array(image, dtype=np.float32) / 255.0
    return np.expand_dims(img_array, axis=0)  # Add batch dim


OXFORD_PET_CLASSES = [
    "Abyssinian", "american_bulldog", "american_pit_bull_terrier", "basset_hound", 
    "beagle", "Bengal", "Birman", "Bombay", "boxer", "British_Shorthair", 
    "chihuahua", "Egyptian_Mau", "english_cocker_spaniel", "english_setter", 
    "german_shorthaired", "great_pyrenees", "havanese", "japanese_chin", 
    "keeshond", "leonberger", "Maine_Coon", "miniature_pinscher", "newfoundland", 
    "Persian", "pomeranian", "pug", "Ragdoll", "Russian_Blue", "samoyed", 
    "scottish_terrier", "shiba_inu", "Siamese", "Sphynx", 
    "staffordshire_bull_terrier", "wheaten_terrier", "yorkshire_terrier", "saint_bernard"
]
# Sort them exactly as image_dataset_from_directory does (ASCII-betical)
OXFORD_PET_CLASSES = sorted(OXFORD_PET_CLASSES)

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

    # Preprocess and predict
    input_tensor = preprocess_image(image_bytes)
    prediction = _model.predict(input_tensor, verbose=0)

    # Handle the model output shapes
    if prediction.shape[-1] == 37:
        # Get top 3 indices
        probs = prediction[0]
        top_indices = np.argsort(probs)[-3:][::-1]
        
        results = []
        for idx in top_indices:
            breed_raw = OXFORD_PET_CLASSES[idx]
            # Cats are uppercase, dogs are lowercase in the dataset
            species = "Cat" if breed_raw[0].isupper() else "Dog"
            # Format breed name: "american_pit_bull_terrier" -> "American Pit Bull Terrier"
            breed = breed_raw.replace("_", " ").title()
            
            results.append({
                "breed": breed,
                "species": species,
                "confidence": round(float(probs[idx]) * 100, 1)
            })
            
        logger.info(f"Top prediction: {results[0]['breed']} ({results[0]['confidence']}%)")
        return results
    else:
        raise ValueError("Model does not output 37 classes.")
