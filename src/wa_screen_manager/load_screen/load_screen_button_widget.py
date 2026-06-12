import numpy as np

from wa_image_preprocessors.FontAndBackDistance import FontAndBackDistancePreprocessor
from wa_language.Language import Language
from ..utils.ocrs.tesseract_ocr import tesseract_ocr
from .load_screen_buttons import LoadScreenButton
from ..utils.widget import BaseWidget


_image_preprocessor = FontAndBackDistancePreprocessor()


class LoadScreenButtonWidget(BaseWidget[bool]):
    def __init__(self, button: LoadScreenButton, language: Language):
        super().__init__(button.crop_box)
        self._button = button
        self._lang_value = language[button.lang_key]
        self._lang_code = language.language_code
        self._whitelist = "".join(set(self._lang_value))

    def _do_recognize(self, image: np.ndarray) -> bool:
        preprocessed_image = _image_preprocessor.preprocess(image)
        text_ocr = tesseract_ocr(preprocessed_image,
                                 language_code=self._lang_code,
                                 whitelist=self._whitelist)
        return text_ocr == self._lang_value
