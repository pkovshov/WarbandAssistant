import logging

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
from ..utils.ocrs.tesseract_ocr import tesseract_ocr
from ..utils.hashed_image import CRC32HashedImage

_is_relation_key = key_checker("str_relation_reg1",
                              "str_morale_reg1")

_RELATION_VAR = LangVar("reg1")

_relation_model_definition = {
    _is_relation_key: Spreading({_RELATION_VAR: Spread(range(-100, 101))})
}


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


def _crop_screen(screen: np.ndarray) -> np.ndarray:
    return screen[relation_box.slice]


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
        self._prev_hashed_region = CRC32HashedImage()
        self._prev_result : int | CannotRecognizeRegion | None = None

    def recognize(self, screen: np.ndarray) -> int:
        region = _crop_screen(screen)
        if self._prev_hashed_region.update(region):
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
