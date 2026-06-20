import numpy as np

from wa_typechecker import typechecked
from wa_types import LanguageCode
from wa_screen_manager.BaseScreen.BaseOCR import BaseOCR
from wa_image_preprocessors.Identity import IdentityPreprocessor
from ..utils.ocrs.rapid_ocr import rapid_ocr_two_lines


class MapScreenCalendarOCR(BaseOCR):
    @typechecked
    def __init__(self, language_code: LanguageCode, whitelist: str):
        from wa_screen_manager import config
        from . import map_screen_config
        crop_box = map_screen_config.map_calendar_box
        super().__init__(resolution=config.resolution,
                         crop_box=crop_box,
                         language_code=language_code,
                         whitelist=whitelist,
                         preprocessor=IdentityPreprocessor())

    @classmethod
    def _pure_ocr(cls,
                  image: np.ndarray,
                  language_code: LanguageCode,
                  whitelist: str) -> str:
        top, bottom = rapid_ocr_two_lines(image, language_code, whitelist)        
        return f"{top}\n{bottom}"

