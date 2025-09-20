from wa_types import LanguageCode
from wa_screen_manager.BaseScreen.BaseOCR import BaseOCR
from wa_image_preprocessors.FontAndBackDistance import FontAndBackDistancePreprocessor
from wa_image_preprocessors.Grayscale import GrayscalePreprocessor


class DialogScreenTitleOCR(BaseOCR):
    def __init__(self, language_code: LanguageCode, whitelist: str):
        from wa_screen_manager import config
        from . import dialog_screen_config
        crop_box = dialog_screen_config.title_box
        super().__init__(resolution=config.resolution,
                         crop_box=crop_box,
                         language_code=language_code,
                         whitelist=whitelist,
                         preprocessor=GrayscalePreprocessor())


class DialogScreenRelationOCR(BaseOCR):
    def __init__(self, language_code: LanguageCode):
        from wa_config import screen_conf
        from wa_screen_manager import config
        from . import dialog_screen_config
        crop_box = dialog_screen_config.relation_box
        super().__init__(resolution=config.resolution,
                         crop_box=crop_box,
                         language_code=language_code,
                         whitelist=screen_conf.DIGITS + screen_conf.MINUS,
                         preprocessor=GrayscalePreprocessor())


class DialogBodyOCR(BaseOCR):
    def __init__(self, language_code: LanguageCode, whitelist: str):
        from wa_screen_manager import config
        from . import dialog_screen_config
        crop_box = dialog_screen_config.body_box
        super().__init__(resolution=config.resolution,
                         crop_box=crop_box,
                         language_code=language_code,
                         whitelist=whitelist,
                         preprocessor=FontAndBackDistancePreprocessor())
