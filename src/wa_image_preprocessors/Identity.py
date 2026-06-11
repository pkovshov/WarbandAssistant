import numpy as np

from wa_image_preprocessors.Preprocessor import Preprocessor


class IdentityPreprocessor(Preprocessor):
    def _preprocess(self, img: np.ndarray):
        yield img, "origin"
        return img
