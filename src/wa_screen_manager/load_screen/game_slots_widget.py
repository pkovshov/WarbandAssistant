"""
GameSlotsWidget

LoadScreenConfirmDeleteDialogWidget is a part of GameSlotsWidget due to
LoadScreenConfirmDeleteDialogWidget overlaps game slots.

Each game slot could be in three states:
- Initial - that could mean non-selected or absent state, because all the game slots
  are unselected when LoadScreen is appeared
- Selected - that means game slot is selected.
  Note that game slot can not be deleted without being selected.
- Deleted - that means the game slot gains to another state (both not Initial and not Selected state)
  after appearing a LoadScreenConfirmDeleteDialogWidget for game slot that is selected
"""
import logging
from dataclasses import dataclass
from enum import Enum
from typing import Literal


from wa_language.Language import Language
from wa_screen_manager.load_screen.load_screen_confirm_delete_dialog_widget import LoadScreenConfirmDeleteDialogWidget, \
    LoadScreenConfirmDeleteDialogWidgetData
from wa_screen_manager.utils.hashed_image import HashedImage
from wa_screen_manager.utils.widget import ContainerDataWidget, UpdateStatus, ImageDataWidget, ImageWidget, \
    AbstractDataWidget


SelectedSlotType = Literal[0, 1, 2, 3, 4, 5, 6, 7, 8]  # int in range(9)


@dataclass(frozen=True)
class LoadScreenGameSlotsWidgetData:
    selected_game_slot: SelectedSlotType | None


class LoadScreenGameSlotsWidgetInvalidData:
    """Selected game slot cannot be detected"""


class LoadScreenGameSlotsWidget(
    ContainerDataWidget[LoadScreenGameSlotsWidgetData | LoadScreenGameSlotsWidgetInvalidData]
):
    _invalid : bool
    _selected: SelectedSlotType | None
    def __init__(self, language: Language):
        from wa_screen_manager.load_screen import load_screen_config
        self._game_slot_sample_widgets = tuple(
            _GameSlotSampleWidget(crop_box=crop_box)
            for crop_box in load_screen_config.game_slot_sample_boxes
        )
        assert len(self._game_slot_sample_widgets) == 9  # SelectedSlotType instance is a correct index
        self._confirm_delete_dialog_widget = LoadScreenConfirmDeleteDialogWidget(language=language)
        super().__init__(self._confirm_delete_dialog_widget,
                         *self._game_slot_sample_widgets,
                         use_background_widget=True)

    def reset(self):
        super().reset()
        self._invalid = False
        self._selected = None

    def _build_data(self) -> LoadScreenGameSlotsWidgetData | LoadScreenGameSlotsWidgetInvalidData:
        if self._invalid:
            return LoadScreenGameSlotsWidgetInvalidData()
        try:
            if self._confirm_delete_dialog_widget.data() is LoadScreenConfirmDeleteDialogWidgetData.VISIBLE:
                if self._selected is None:
                    raise _LoadScreenGameSlotsWidgetError("Confirm delete dialog is visible while no slot is selected")
                self._game_slot_sample_widgets[self._selected].on_dismiss_confirm_delete_dialog_for_selected_slot()
            else:
                try:
                    slot_states = tuple(widget.data() for widget in self._game_slot_sample_widgets)
                except _GameSlotSampleWidgetError as error:
                    raise _LoadScreenGameSlotsWidgetError("Invalid state of Game slot") from error
                selected_slots = tuple(idx for idx, state in enumerate(slot_states) if state is _GameSlotState.SELECTED)
                if len(selected_slots) > 1:
                    raise _LoadScreenGameSlotsWidgetError("More then one selected slot")
                self._selected = next(iter(selected_slots), None)
            return LoadScreenGameSlotsWidgetData(selected_game_slot=self._selected)
        except _LoadScreenGameSlotsWidgetError as error:
            self._invalid = True
            logging.getLogger(__name__).exception(error)
            return LoadScreenGameSlotsWidgetInvalidData()


class _LoadScreenGameSlotsWidgetError(Exception):
    """Selected game slot cannot be detected"""


class _GameSlotState(Enum):
    INITIAL = "INITIAL"
    SELECTED = "SELECTED"
    DELETED = "DELETED"


class _GameSlotSampleWidgetError(Exception):
    """It cannot be detected the game slot state"""


class _GameSlotSampleWidget(ImageWidget, AbstractDataWidget[_GameSlotState]):
    _sample_states : dict[HashedImage, _GameSlotState]
    _confirm_delete_dialog_has_just_been_dismissed : bool

    def on_dismiss_confirm_delete_dialog_for_selected_slot(self):
        """Caution: call for SELECTED game slot only"""
        self._confirm_delete_dialog_has_just_been_dismissed = True

    def reset(self):
        super().reset()
        self._sample_states = {}
        self._confirm_delete_dialog_has_just_been_dismissed = False

    def _build_data(self) -> _GameSlotState:
        state = self._sample_states.get(self.hashed_image, None)
        if isinstance(state, _GameSlotState):
            # Sample is contained in cached sample states
            return state
        if len(self._sample_states) == 0:
            # Cache first stable image as initial state
            state = _GameSlotState.INITIAL
        elif (self._confirm_delete_dialog_has_just_been_dismissed and
              _GameSlotState.DELETED not in self._sample_states.values()
              ):
            # Eliciting new sample hust after dismissing confirm delete dialog
            # means that game slot is deleted for slot that have being selected
            state = _GameSlotState.DELETED
        elif _GameSlotState.SELECTED not in self._sample_states.values():
            # Eliciting new sample with no selected sample
            # means that current sample is selected
            state = _GameSlotState.SELECTED
        if isinstance(state, _GameSlotState):
            self._sample_states[self.hashed_image] = state
            return state
        self._confirm_delete_dialog_has_just_been_dismissed = False
        raise _GameSlotSampleWidgetError
