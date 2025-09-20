from wa_typechecker import typechecked
from wa_types import LanguageCode
from wa_screen_manager.BaseScreen.BaseOCR import BaseOCR
from wa_image_preprocessors.GrayscaleThreshold import GrayscaleThresholdPreprocessor
from wa_image_preprocessors.Grayscale import GrayscalePreprocessor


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
                         preprocessor=GrayscaleThresholdPreprocessor(threshold=117))
