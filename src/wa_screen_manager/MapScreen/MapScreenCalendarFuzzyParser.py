import logging

from wa_typechecker import typechecked
from wa_language.LanguageModel import LanguageModel
from wa_model.calendar_model import YEAR_VAR, DAY_VAR
from ..BaseScreen.ModelFuzzyParser import ModelFuzzyParser
from .MapScreenEvent import DateTimeofday


class MapScreenCalendarFuzzyParser:
    @typechecked
    def __init__(self, date_model: LanguageModel, timeofday_model: LanguageModel):
        self.__date_model = date_model
        self.__timeofday_model = timeofday_model
        self.__model_fuzzy_parser = ModelFuzzyParser(score_cutoff=60.)
        self.__prev_calendar_ocr = None
        self.__prev_date_timeofday = None

    @typechecked
    def calendar(self, calendar_ocr: str) -> DateTimeofday|None:
        if calendar_ocr != self.__prev_calendar_ocr:
            self.__prev_calendar_ocr = calendar_ocr
            self.__prev_date_timeofday = self.__fuzzy_calendar(calendar_ocr)
        return self.__prev_date_timeofday

    @typechecked
    def __fuzzy_calendar(self, calendar_ocr: str) -> DateTimeofday|None:
        # split on date and time-of-day strings
        split = calendar_ocr.split("\n")
        if len(split) != 2:
            return None
        date_ocr, timeofday_ocr = split
        # find time-of-day bound
        timeofday_bounds = self.__model_fuzzy_parser.bounds(self.__timeofday_model,
                                                            timeofday_ocr).bounds
        if len(timeofday_bounds) == 0:
            return None
        if len(timeofday_bounds) > 1:
            logging.getLogger(__name__).warning(f"Several timeofdays are bound: ocr={repr(timeofday_ocr)}, bounds={timeofday_bounds}")
            return None
        timeofday_bound = timeofday_bounds[0]
        # find date bound
        date_bounds = self.__model_fuzzy_parser.bounds(self.__date_model,
                                                       date_ocr).bounds
        if len(date_bounds) == 0:
            return None
        if len(date_bounds) > 1:
            logging.getLogger(__name__).warning(f"Several dates are bound: ocr={repr(date_ocr)}, bounds={date_bounds}")
            return None
        date_bound = date_bounds[0]
        # build a result
        return DateTimeofday(date_key=date_bound.key,
                             year=date_bound.binding.get(YEAR_VAR),
                             day=date_bound.binding.get(DAY_VAR),
                             timeofday_key=timeofday_bound.key)
