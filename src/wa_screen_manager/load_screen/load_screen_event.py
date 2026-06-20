from dataclasses import dataclass

from wa_screen_manager.GameScreenEvent import GameScreenEvent
from wa_screen_manager.load_screen.game_slots_widget import SelectedSlotType


class LoadScreenEvent(GameScreenEvent):
    """Base class for Load Screen Events"""

@dataclass(frozen=True)
class LoadScreenInvalidEvent(LoadScreenEvent):
    """Selected game slot cannot be detected"""

@dataclass(frozen=True)
class LoadScreenSlotEvent(LoadScreenEvent):
    selected_game_slot: SelectedSlotType | None
