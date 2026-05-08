import logging

import numpy as np
from wa_typechecker import typechecked

from wa_language.Language import Language
from wa_language.LanguageModel import LanguageModel
from wa_model import calendar_model
from wa_screen_manager.BaseScreen.BaseSampler import BaseSampleReadingSampler
from wa_screen_manager.SampleMatch import SampleMatch
from ..BaseScreen.BaseOCR import NonStable
from ..BaseScreen.GameScreenEventDispatcher import GameScreenEventDispatcher
from .MapScreenEvent import MapScreenEvent
from .MapScreenCalendarOCR import MapScreenCalendarOCR
from .MapScreenCalendarFuzzyParser import MapScreenCalendarFuzzyParser
from ..BaseScreen.base_screen_manager import BaseScreenManager


# TODO: use BaseSampler to prevent reading map_screen_blank_img_path twice


class MapScreenSampler(BaseSampleReadingSampler):
    def __init__(self):
        from .map_screen_config import map_screen_blank_img_path
        from wa_screen_manager.config import resolution
        from .map_screen_config import map_screen_sample_boxes
        super().__init__(sample_img_path=map_screen_blank_img_path,
                         resolution=resolution,
                         sample_boxes=map_screen_sample_boxes)


class MapCalendarSampler(BaseSampleReadingSampler):
    def __init__(self):
        from .map_screen_config import map_screen_blank_img_path
        from wa_screen_manager.config import resolution
        from .map_screen_config import map_calendar_sample_boxes
        super().__init__(sample_img_path=map_screen_blank_img_path,
                         resolution=resolution,
                         sample_boxes=map_calendar_sample_boxes)


class MapScreenManager(BaseScreenManager):
    """MapScreenManager class

    Responsible for:
    - processing Map Screens
    - manage sampler, ocr and fuzzy
    - manage filling inferred dataset
    """
    @typechecked
    def __init__(self,
                 lang: Language):
        super().__init__()
        self.__lang = lang
        date_model = LanguageModel(model=calendar_model.date_model,
                                   language=lang)
        timeofday_model = LanguageModel(model=calendar_model.timeofday_model,
                                        language=lang)
        symbols = "".join(set(timeofday_model.symbols + date_model.symbols))
        self.__calendar_ocr = MapScreenCalendarOCR(language_code=lang.language_code,
                                                   whitelist=symbols)
        self.__calendar_fuzzy_parser = MapScreenCalendarFuzzyParser(date_model,
                                                                    timeofday_model)

    @typechecked
    def process_screenshot(self, img: np.ndarray) -> MapScreenEvent | None:
        event = None
        calendar_ocr = self.__calendar_ocr.ocr(img)
        if calendar_ocr is NonStable:
            calendar_ocr = None
        if calendar_ocr is not None:
            date_timeofday = self.__calendar_fuzzy_parser.calendar(calendar_ocr)
            if date_timeofday is not None:
                event = MapScreenEvent(image=img,
                                       calendar_ocr=calendar_ocr,
                                       calendar_overlapped=None,
                                       date_timeofday=date_timeofday)
        return event
