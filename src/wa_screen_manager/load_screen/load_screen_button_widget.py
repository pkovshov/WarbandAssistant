import numpy as np

from wa_config import screen_conf
from wa_image_preprocessors.FontAndBackDistance import FontAndBackDistancePreprocessor
from wa_language.Language import Language
from ..BaseScreen.tesseract_ocr import tesseract_ocr
from ..utils.hashed_image import CRC32HashedImage
from .load_screen_buttons import LoadScreenButton


class NonStableButtonError(Exception):
    """
    Raises when a button screen region has different pictures for two subsequent screens passed to recognition.

    Prevents screen tearing.
    """


_image_preprocessor = FontAndBackDistancePreprocessor()


class LoadScreenButtonWidget:
    def __init__(self, button: LoadScreenButton, language: Language):
        self._button = button
        self._label = str(language[button.lang_key])
        self._language_code = language.language_code
        self._whitelist = screen_conf.ALPHABET[language.language_code]
        self._prev_hashed_region = CRC32HashedImage()
        self._prev_result : bool | None = None

    def _crop_screen(self, screen: np.ndarray) -> np.ndarray:
        return screen[self._button.crop_box.slice]

    def recognize(self, screen: np.ndarray) -> bool:
        region = self._crop_screen(screen)
        if self._prev_hashed_region.update(region):
            self._prev_result = None
            raise NonStableButtonError
        if self._prev_result is None:
            preprocessed_region = _image_preprocessor.preprocess(region)
            text_ocr = tesseract_ocr(preprocessed_region,
                                     language_code=self._language_code,
                                     whitelist=self._whitelist)
            self._prev_result = text_ocr == self._label
        return self._prev_result
