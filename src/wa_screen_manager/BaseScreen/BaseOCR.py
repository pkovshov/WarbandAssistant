from enum import Enum
import logging
from typing import Union

import numpy as np
from wa_typechecker import typechecked

from wa_types import Box, Resolution, is_screenshot, LanguageCode
from wa_image_preprocessors.Preprocessor import Preprocessor
from ..utils.ocrs.tesseract_ocr import tesseract_ocr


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
        self.__language_code = language_code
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
            text_ocr = self._pure_ocr(preprocessed_img,
                                      self.__language_code,
                                      self.__whitelist)
            self.__prev_text_ocr = text_ocr
        self.__prev_crop_img = crop_img
        return self.__prev_text_ocr

    @classmethod
    @typechecked
    def _pure_ocr(cls,
                  image: np.ndarray,
                  language_code: LanguageCode,
                  whitelist: str) -> str:
        return tesseract_ocr(image, language_code, whitelist)
