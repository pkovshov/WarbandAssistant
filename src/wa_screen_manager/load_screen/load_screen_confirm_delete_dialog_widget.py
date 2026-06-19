from enum import Enum

import numpy as np

from wa_image_preprocessors.Grayscale import GrayscalePreprocessor
from wa_language.LangKey import LangKey
from wa_language.Language import Language
from wa_types import Box
from . import load_screen_config as config
from ..utils.ocrs.tesseract_ocr import tesseract_ocr
from ..utils.widget import ImageDataWidget, ContainerDataWidget, AbstractWidget


class LoadScreenConfirmDeleteDialogWidgetData(Enum):
    VISIBLE = "VISIBLE"
    HIDDEN = "HIDDEN"


class LoadScreenConfirmDeleteDialogWidget(ContainerDataWidget[LoadScreenConfirmDeleteDialogWidgetData]):
    def __init__(self, language: Language):
        self._dialog_widgets : tuple[ImageDataWidget[bool], ...] = (
            _LoadScreenDeleteDialogButtonWidget(button=_LoadScreenDeleteDialogButton.YES,
                                                language=language),
            _LoadScreenDeleteDialogButtonWidget(button=_LoadScreenDeleteDialogButton.NO,
                                                language=language),
            _LoadScreenDeleteDialogBodyWidget(language=language)
        )
        super().__init__(*self._dialog_widgets)

    def _build_data(self) -> LoadScreenConfirmDeleteDialogWidgetData:
        return (LoadScreenConfirmDeleteDialogWidgetData.VISIBLE
                if all(widget.data() for widget in self._dialog_widgets)
                else LoadScreenConfirmDeleteDialogWidgetData.HIDDEN)


class _LoadScreenDeleteDialogButton(Enum):
    YES = "yes"
    NO = "no"

    @property
    def crop_box(self) -> Box:
        return _DELETE_DIALOG_BUTTON_CROP_BOXES[self]

    @property
    def lang_key(self) -> LangKey:
        return _DELETE_DIALOG_BUTTON_LANG_KEYS[self]


class _LoadScreenDeleteDialogButtonWidget(
    # If the caption recognized (True) or not (False)
    ImageDataWidget[bool]
):
    _image_preprocessor = GrayscalePreprocessor()

    def __init__(self, button: _LoadScreenDeleteDialogButton, language: Language):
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


class _LoadScreenDeleteDialogBodyWidget(
    # If the caption recognized (True) or not (False)
    ImageDataWidget[bool]
):
    _image_preprocessor = GrayscalePreprocessor()

    def __init__(self, language: Language):
        super().__init__(config.delete_dialog_body_box)
        self._lang_value = language[_DELETE_DIALOG_BODY_LANG_KEY]
        self._lang_code = language.language_code
        self._whitelist = "".join(set(self._lang_value))

    def _build_image_data(self, image: np.ndarray) -> bool:
        preprocessed_image = self._image_preprocessor.preprocess(image)
        text_ocr = tesseract_ocr(preprocessed_image,
                                 language_code=self._lang_code,
                                 whitelist=self._whitelist)
        return text_ocr == self._lang_value


_DELETE_DIALOG_BUTTON_CROP_BOXES = {
    _LoadScreenDeleteDialogButton.YES: config.delete_dialog_yes_box,
    _LoadScreenDeleteDialogButton.NO: config.delete_dialog_no_box,
}

_DELETE_DIALOG_BUTTON_LANG_KEYS = {
    _LoadScreenDeleteDialogButton.YES: LangKey("ui_yes"),
    _LoadScreenDeleteDialogButton.NO: LangKey("ui_no"),
}

_DELETE_DIALOG_BODY_LANG_KEY = LangKey("ui_confirm_delete_game")



