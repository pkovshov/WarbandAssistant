from wa_screen_manager.GameScreenEvent import GameScreenEvent
from wa_typechecker import typechecked


class LoadScreenEvent(GameScreenEvent):
    @typechecked
    def __init__(self, delete_dialog: bool):
        self.__delete_dialog = delete_dialog

    def __eq__(self, other):
        if not isinstance(other, LoadScreenEvent):
            return NotImplemented
        return self.__delete_dialog == other.__delete_dialog

    @property
    def delete_dialog(self):
        return self.__delete_dialog
