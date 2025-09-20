from enum import Enum
import logging
from typing import Union

import numpy as np
import pytesseract
from wa_typechecker import typechecked

from wa_types import Box, Resolution, is_screenshot, LanguageCode
from wa_image_preprocessors.Preprocessor import Preprocessor


class NonStableType(Enum):
    NonStable = "NonStable"


NonStable = NonStableType.NonStable


class BaseOCR:
    @typechecked
    def __init__(self,
                 resolution: Resolution,
                 crop_box: Box,
                 language_code: LanguageCode,
                 whitelist: str,
                 preprocessor : Preprocessor):
        self._logger = logging.getLogger(f"{type(self).__module__}.{type(self).__name__}")
        self.__resolution = resolution
        self.__crop_slice = crop_box.slice
        self.__whitelist = whitelist
        match language_code:
            case LanguageCode.EN:
                self.__language_code = "eng"
            case LanguageCode.RU:
                self.__language_code = "rus"
            case _:
                raise ValueError(f"Unknown language code: {language_code}")
        self.__preprocessor = preprocessor
        self.__prev_crop_img = None
        self.__prev_text_ocr = None

    @typechecked
    def ocr(self, img: np.ndarray) -> Union[str, NonStableType]:
        assert is_screenshot(img, self.__resolution)
        crop_img = img[self.__crop_slice]
        if not np.array_equal(crop_img, self.__prev_crop_img):
            self.__prev_text_ocr = NonStable
        elif self.__prev_text_ocr is NonStable:
            preprocessed_img = self.__preprocessor.preprocess(crop_img)
            text_ocr = self._tesseract_ocr(preprocessed_img)
            self.__prev_text_ocr = text_ocr
        self.__prev_crop_img = crop_img
        return self.__prev_text_ocr

    @typechecked
    def _tesseract_ocr(self, img: np.ndarray) -> str:
        whitelist = self.__whitelist
        oem = 1
        pcm = 6
        config = f'--oem {oem} --psm {pcm} -c tessedit_char_whitelist="{whitelist}"'
        result = pytesseract.image_to_string(img, lang=self.__language_code, config=config)
        result = result.strip()
        return result
