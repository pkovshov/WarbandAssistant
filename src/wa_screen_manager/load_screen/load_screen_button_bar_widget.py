from enum import Enum

import numpy as np

from wa_image_preprocessors.FontAndBackDistance import FontAndBackDistancePreprocessor
from wa_language.LangKey import LangKey
from wa_language.Language import Language
from wa_screen_manager.load_screen import load_screen_config as config
from wa_screen_manager.utils.ocrs.tesseract_ocr import tesseract_ocr
from wa_screen_manager.utils.widget import ImageDataWidget, ContainerDataWidget, AbstractWidget
from wa_types import Box


class LoadScreenButtonBarWidget(ContainerDataWidget[bool]):
    def __init__(self, language: Language):
        self._button_widgets : tuple[AbstractWidget[bool], ...] = tuple(
            _LoadScreenButtonBarButtonWidget(button=button,
                                             language=language)
            for button in _LoadScreenButtonBarButton
        )
        super().__init__(*self._button_widgets)

    def _build_data(self) -> bool:
        return all(widget.data() for widget in self._button_widgets)


class _LoadScreenButtonBarButton(Enum):
    DELETE = "delete"
    CANCEL = "cancel"
    LOAD = "load"

    @property
    def crop_box(self) -> Box:
        return _BUTTON_BAR_BUTTON_CROP_BOXES[self]

    @property
    def lang_key(self) -> LangKey:
        return _BUTTON_BAR_BUTTON_LANG_KEYS[self]


class _LoadScreenButtonBarButtonWidget(ImageDataWidget[bool]):
    _image_preprocessor = FontAndBackDistancePreprocessor()

    def __init__(self, button: _LoadScreenButtonBarButton, language: Language):
        super().__init__(button.crop_box)
        self._button = button
        self._lang_value = language[button.lang_key]
        self._lang_code = language.language_code
        self._whitelist = "".join(set(self._lang_value))

    def _build_image_data(self, image: np.ndarray) -> bool:
        preprocessed_image = self._image_preprocessor.preprocess(image)
        text_ocr = tesseract_ocr(preprocessed_image,
                                 language_code=self._lang_code,
                                 whitelist=self._whitelist)
        return text_ocr == self._lang_value

_BUTTON_BAR_BUTTON_CROP_BOXES = {
    _LoadScreenButtonBarButton.DELETE: config.button_bar_delete_box,
    _LoadScreenButtonBarButton.CANCEL: config.button_bar_cancel_box,
    _LoadScreenButtonBarButton.LOAD: config.button_bar_load_box,
}

_BUTTON_BAR_BUTTON_LANG_KEYS = {
    _LoadScreenButtonBarButton.DELETE: LangKey("ui_delete"),
    _LoadScreenButtonBarButton.CANCEL: LangKey("ui_cancel"),
    _LoadScreenButtonBarButton.LOAD: LangKey("ui_restore"),
}

