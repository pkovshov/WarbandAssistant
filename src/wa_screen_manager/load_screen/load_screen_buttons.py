from enum import Enum

from wa_language.LangKey import LangKey
from wa_types import Box
from . import load_screen_config as config


class LoadScreenButton(Enum):
    DELETE = "delete"
    CANCEL = "cancel"
    LOAD = "load"

    def __str__(self):
        return self.value

    def __repr__(self):
        return f"{self.__class__.__name__}.{self.name}"

    @property
    def lang_key(self) -> LangKey:
        return _LANG_KEYS[self]

    @property
    def crop_box(self) -> Box:
        return _CROP_BOXES[self]


_LANG_KEYS = {
    LoadScreenButton.DELETE: LangKey("ui_delete"),
    LoadScreenButton.CANCEL: LangKey("ui_cancel"),
    LoadScreenButton.LOAD: LangKey("ui_restore"),
}

_CROP_BOXES = {
    LoadScreenButton.DELETE: config.delete_box,
    LoadScreenButton.CANCEL: config.cancel_box,
    LoadScreenButton.LOAD: config.load_box,
}
