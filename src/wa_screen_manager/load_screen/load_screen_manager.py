import logging

import numpy as np

from wa_typechecker import typechecked
from wa_language.Language import Language

from .load_screen_button_bar_widget import LoadScreenButtonBarWidget
from .load_screen_confirm_delete_dialog_widget import LoadScreenConfirmDeleteDialogWidget
from .load_screen_event import LoadScreenEvent
from ..BaseScreen.base_screen_manager import BaseScreenManager
from ..utils.widget import UpdateStatus


class LoadScreenManager(BaseScreenManager):
    @typechecked
    def __init__(self,
                 language: Language):
        super().__init__()
        self._button_bar_widget = LoadScreenButtonBarWidget(language=language)
        self._delete_dialog_widget = LoadScreenConfirmDeleteDialogWidget(language=language)

    @typechecked
    def process_screenshot(self, screen: np.ndarray) -> LoadScreenEvent | None:
        button_bar_update = self._button_bar_widget.update(screen=screen)
        delete_dialog_update = self._delete_dialog_widget.update(screen=screen)
        if (button_bar_update is UpdateStatus.UNSTABLE_IMAGE or
            delete_dialog_update is UpdateStatus.UNSTABLE_IMAGE):
            return None
        if not self._button_bar_widget.recognize():
            return None
        return LoadScreenEvent(delete_dialog=self._delete_dialog_widget.recognize())
