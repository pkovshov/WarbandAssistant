import logging

import numpy as np

from wa_typechecker import typechecked
from wa_language.Language import Language
from .game_slots_widget import LoadScreenGameSlotsWidget, _LoadScreenGameSlotsWidgetError, \
    LoadScreenGameSlotsWidgetData, LoadScreenGameSlotsWidgetInvalidData

from .load_screen_button_bar_widget import LoadScreenButtonBarWidget
from .load_screen_confirm_delete_dialog_widget import LoadScreenConfirmDeleteDialogWidget
from .load_screen_event import LoadScreenSlotEvent, LoadScreenEvent, LoadScreenInvalidEvent
from ..BaseScreen.base_screen_manager import BaseScreenManager, ScreenResult
from ..utils.widget import UpdateStatus


class LoadScreenManager(BaseScreenManager):
    @typechecked
    def __init__(self,
                 language: Language):
        super().__init__()
        self._button_bar_widget = LoadScreenButtonBarWidget(language=language)
        self._game_slots_widget = LoadScreenGameSlotsWidget(language=language)

    @typechecked
    def process_screenshot(self, screen: np.ndarray) -> LoadScreenEvent | ScreenResult:
        button_bar_update = self._button_bar_widget.update(screen=screen)
        game_slots_update = self._game_slots_widget.update(screen=screen)
        if (button_bar_update is UpdateStatus.UNSTABLE_IMAGE or
            game_slots_update is UpdateStatus.UNSTABLE_IMAGE):
            return ScreenResult.UNSTABLE_IMAGE
        if not self._button_bar_widget.data():
            # BUG: After collapsing and subsequent restoring game window
            #      we reset the LoadScreenManager state.
            #      That leads an invalid state for the case
            #      Confirm Delete Dialog Widget was visible while game window was collapsed.
            # suppose exit from the screen by the caller algorithm
            self._game_slots_widget.reset()
            return ScreenResult.UNRECOGNIZED_SCREEN
        game_slots_data = self._game_slots_widget.data()
        if isinstance(game_slots_data, LoadScreenGameSlotsWidgetData):
            return LoadScreenSlotEvent(selected_game_slot=game_slots_data.selected_game_slot)
        elif isinstance(game_slots_data, LoadScreenGameSlotsWidgetInvalidData):
            return LoadScreenInvalidEvent()
        else:
            raise ValueError("LoadScreenGameSlotsWidget.data() returns invalid value")
