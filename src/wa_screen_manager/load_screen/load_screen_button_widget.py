import zlib
from abc import ABC, abstractmethod
from typing import Hashable, TypeVar, Generic

import numpy as np

from wa_config import screen_conf
from wa_image_preprocessors.FontAndBackDistance import FontAndBackDistancePreprocessor
from wa_language.Language import Language
from ..BaseScreen.tesseract_ocr import tesseract_ocr
from .load_screen_buttons import LoadScreenButton


_HashTypeT = TypeVar("_HashTypeT", bound=Hashable)


class _HashedImage(ABC, Generic[_HashTypeT]):
    def __init__(self, image: np.ndarray):
        self._image = image
        self._hash : _HashTypeT | None = None

    @property
    def image(self) -> np.ndarray:
        return self._image

    @property
    def hash(self) -> _HashTypeT:
        if self._hash is None:
            self._hash = self._do_hash(self._image.tobytes())
        return self._hash

    @classmethod
    @abstractmethod
    def _do_hash(cls, data: bytes) -> _HashTypeT: ...


class _CRC32HashedImage(_HashedImage):
    @classmethod
    def _do_hash(cls, data: bytes) -> int:
        return zlib.crc32(data)


def _update_hashed_image(image: np.ndarray,
                         prev_hashed_image: _HashedImage[_HashTypeT] | None
                         ) -> _HashedImage[_HashTypeT] | None:
    """
    Returns None for the same image that means the previous hashed image is actual.

    :param image: Image to be hashed
    :param prev_hashed_image: Previous hashed image
    """
    hashed_image = _CRC32HashedImage(image)
    if (prev_hashed_image is None or
        prev_hashed_image.hash != hashed_image.hash or
        not np.array_equal(prev_hashed_image.image, hashed_image.image)
        ):
        return hashed_image
    return None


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
        self._prev_hashed_region : _HashedImage | None = None
        self._prev_result : bool | None = None

    def _crop_screen(self, screen: np.ndarray) -> np.ndarray:
        return screen[self._button.crop_box.slice]

    def recognize(self, screen: np.ndarray) -> bool:
        region = self._crop_screen(screen)
        new_hashed_region = _update_hashed_image(region, self._prev_hashed_region)
        if new_hashed_region is not None:
            self._prev_hashed_region = new_hashed_region
            self._prev_result = None
            raise NonStableButtonError
        if self._prev_result is None:
            preprocessed_region = _image_preprocessor.preprocess(region)
            text_ocr = tesseract_ocr(preprocessed_region,
                                     language_code=self._language_code,
                                     whitelist=self._whitelist)
            self._prev_result = text_ocr == self._label
        return self._prev_result
