import cv2
import numpy as np

from wa_image_preprocessors.Preprocessor import Preprocessor


class GrayscalePreprocessor(Preprocessor):
    def _preprocess(self, img: np.ndarray):
        yield img, f"origin, shape={img.shape}, dtype={img.dtype}"
        grayed = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        return grayed