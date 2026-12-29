from pathlib import Path
from threading import Lock

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

MODEL_PATH = Path(__file__).resolve().parent / 'models' / 'smnist.h5'

# The model was trained on Sign Language MNIST: 24 static hand shapes.
# J and Z need movement, so the dataset leaves them out.
LETTERS = 'ABCDEFGHIKLMNOPQRSTUVWXY'
SIZE = 28

_model = None
_lock = Lock()


class BadImage(ValueError):
    pass


class Unavailable(RuntimeError):
    pass


def load():
    global _model
    with _lock:
        if _model is None:
            try:
                from tensorflow import keras
                _model = keras.models.load_model(MODEL_PATH, compile=False)
            except (ImportError, OSError, ValueError) as err:
                raise Unavailable(str(err)) from err
        return _model


def prepare(file):
    try:
        image = ImageOps.exif_transpose(Image.open(file)).convert('L')
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as err:
        raise BadImage('not a readable image') from err
    image = ImageOps.fit(image, (SIZE, SIZE))
    return np.asarray(image, dtype='float32').reshape(1, SIZE, SIZE, 1) / 255.0


def predict(file, model=None):
    pixels = prepare(file)
    scores = np.asarray((model or load()).predict(pixels, verbose=0)[0])
    best = np.argsort(scores)[::-1][:3]
    return [{'letter': LETTERS[i], 'confidence': round(float(scores[i]), 4)} for i in best]
