import logging

import numpy as np

from wa_typechecker import typechecked
from wa_language.Language import Language


from .load_screen_buttons import LoadScreenButton
from .load_screen_button_widget import LoadScreenButtonWidget, NonStableButtonError
from .load_screen_event import LoadScreenEvent
from ..BaseScreen.base_screen_manager import BaseScreenManager


class LoadScreenManager(BaseScreenManager):
    @typechecked
    def __init__(self,
                 language: Language):
        super().__init__()
        self._button_widgets = tuple(
            LoadScreenButtonWidget(button=load_screen_button, language=language)
            for load_screen_button in LoadScreenButton
        )

    @typechecked
    def process_screenshot(self, screen: np.ndarray) -> LoadScreenEvent | None:
        try:
            if all(widget.recognize(screen=screen)
                   for widget in self._button_widgets):
                return LoadScreenEvent()
        except NonStableButtonError:
            pass
        return None
