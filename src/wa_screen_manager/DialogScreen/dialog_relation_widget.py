import logging
import zlib
from abc import ABC, abstractmethod
from typing import Hashable, TypeVar, Generic

import numpy as np

from wa_config.screen_conf import DIGITS, MINUS
from wa_image_preprocessors.Grayscale import GrayscalePreprocessor
from wa_language.KeyChecker import key_checker
from wa_language.LangValue import LangValue
from wa_language.LangVar import LangVar
from wa_language.Language import Language, RootLanguage
from wa_language.LanguageModel import LanguageModel
from wa_language.Spreading import Spreading, Spread
from wa_screen_manager.BaseScreen.BaseOCR import BaseOCR
from wa_types import LanguageCode
from .dialog_screen_config import relation_box
from ..BaseScreen.ModelFuzzyParser import ModelFuzzyParser
from ..BaseScreen.tesseract_ocr import tesseract_ocr

_is_relation_key = key_checker("str_relation_reg1",
                              "str_morale_reg1")

_RELATION_VAR = LangVar("reg1")

_relation_model_definition = {
    _is_relation_key: Spreading({_RELATION_VAR: Spread(range(-100, 101))})
}


_HashTypeT = TypeVar("_HashTypeT", bound=Hashable)


def _relation_language(language: Language) -> Language:
    """
    Keep only relation keys and remove from values leading spaces

    Both en and ru game resources contain leading spaces for values at relation keys
    """
    return RootLanguage(
        data={lang_key: lang_value.strip()
              for lang_key, lang_value in language.items()
              if lang_key in _is_relation_key},
        language_code=language.language_code
    )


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


def _crop_screen(screen: np.ndarray) -> np.ndarray:
    return screen[relation_box.slice]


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


class NonStableRegionError(Exception):
    """
    Raises when screen regions have different pictures for two subsequent screens passed to recognition.

    Prevents screen tearing.
    """

class CannotRecognizeRegion(Exception):
    """
    Raises when It's impossible to recognize region
    """


_model_fuzzy_parser = ModelFuzzyParser(score_cutoff=88.)
_image_preprocessor = GrayscalePreprocessor()


def _recognize_pure_number(image: np.ndarray) -> str:
    return tesseract_ocr(image,
                         language_code=LanguageCode.EN,
                         whitelist=DIGITS + MINUS)


def _recognize(region: np.ndarray, language_model: LanguageModel) -> int:
    preprocessed_region = _image_preprocessor.preprocess(region)
    text = tesseract_ocr(image=preprocessed_region,
                         language_code=language_model.language.language_code,
                         whitelist=language_model.symbols)
    text = text.strip()
    bounds_and_score = _model_fuzzy_parser.bounds(language_model,
                                                  text)
    bounds = bounds_and_score.bounds
    if len(bounds) == 0:
        raise CannotRecognizeRegion(f"No matches")
    if len(bounds) >= 2:
        # Number is not recognized or
        # Number is recognized as alphabetical character
        logging.getLogger(__name__).warning(
            "Several matches for text=%s with score=%.2f: %s",
            text, bounds_and_score.score, bounds
        )
        pure_number_text = _recognize_pure_number(preprocessed_region)
        try:
            return int(pure_number_text)
        except ValueError as error:
            raise CannotRecognizeRegion("Several matches, no pure number")
    else:
        lang_value = bounds[0]
        try:
            return int(lang_value.binding.get(_RELATION_VAR))
        except ValueError as error:
            logging.getLogger(__name__).warning(
                "Non-integer relation: %s", lang_value
            )
            raise CannotRecognizeRegion("Non-integer relation") from error


class DialogRelationWidget:
    def __init__(self, language: Language):
        language = _relation_language(language)
        self._relation_model = LanguageModel(model=_relation_model_definition,
                                             language=language)
        self._prev_hashed_region : _HashedImage | None = None
        self._prev_result : int | CannotRecognizeRegion | None = None

    def recognize(self, screen: np.ndarray) -> int:
        region = _crop_screen(screen)
        new_hashed_region = _update_hashed_image(region, self._prev_hashed_region)
        if new_hashed_region is not None:
            self._prev_hashed_region = new_hashed_region
            self._prev_result = None
            raise NonStableRegionError
        if self._prev_result is None:
            try:
                self._prev_result = _recognize(region, self._relation_model)
            except CannotRecognizeRegion as error:
                self._prev_result = error
        if isinstance(self._prev_result, CannotRecognizeRegion):
            raise self._prev_result
        return self._prev_result
