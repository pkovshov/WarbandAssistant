import logging

import numpy as np

from wa_typechecker import typechecked
from wa_language.Language import Language

from .load_screen_button_bar_widget import _LoadScreenButtonBarButton, _LoadScreenButtonBarButtonWidget
from .load_screen_event import LoadScreenEvent
from ..BaseScreen.base_screen_manager import BaseScreenManager
from ..utils.widget import UpdateStatus


class LoadScreenManager(BaseScreenManager):
    @typechecked
    def __init__(self,
                 language: Language):
        super().__init__()
        self._button_widgets = tuple(
            _LoadScreenButtonBarButtonWidget(button=load_screen_button, language=language)
            for load_screen_button in _LoadScreenButtonBarButton
        )

    @typechecked
    def process_screenshot(self, screen: np.ndarray) -> LoadScreenEvent | None:
        update_statuses = (widget.update(screen=screen)
                           for widget in self._button_widgets)
        if any(update_status is UpdateStatus.UNSTABLE_IMAGE
               for update_status in update_statuses):
            return None
        if all(widget.recognize() for widget in self._button_widgets):
            return LoadScreenEvent()
        return None
