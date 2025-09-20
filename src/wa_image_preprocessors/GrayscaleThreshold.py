import cv2
import numpy as np

from wa_image_preprocessors.Preprocessor import Preprocessor
from wa_typechecker import typechecked

class GrayscaleThresholdPreprocessor(Preprocessor):
    @typechecked
    def __init__(self, threshold: int):
        self.__threshold = threshold

    def _preprocess(self, img: np.ndarray):
        yield img, f"origin, shape={img.shape}, dtype={img.dtype}"
        grayed = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, threshed = cv2.threshold(grayed,
                                    thresh=self.__threshold,
                                    maxval=255,
                                    type=cv2.THRESH_TRUNC)
        return threshed
