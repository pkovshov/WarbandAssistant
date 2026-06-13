import glob
from os import path

import cv2
import pytest

import path_conf
from wa_language import Language
from wa_screen_manager.utils.widget import UnstableImageError, UpdateStatus
from wa_types import LanguageCode
from wa_screen_manager.load_screen.load_screen_delete_dialog_widget import (
    LoadScreenDeleteDialogButton, LoadScreenDeleteDialogButtonWidget, LoadScreenDeleteDialogBodyWidget
)

dataset_dir = path.join(path_conf.datasets, "load_screen_delete_dialogs")

languages_by_lang_code = {
    langcode: Language.load(langcode)
    for langcode in LanguageCode
}

image_paths_by_lang_code = [
    (image_path, langcode)
    for langcode in LanguageCode
    for image_path in sorted(glob.glob(path.join(dataset_dir, str(langcode), "*.png")))
]

load_screen_delete_dialog_button_widget_params = [
    (image_path, langcode, button)
    for image_path, langcode in image_paths_by_lang_code
    for button in LoadScreenDeleteDialogButton
]


@pytest.mark.parametrize("image_path, language_code, button", load_screen_delete_dialog_button_widget_params)
def test_load_screen_delete_dialog_button_widget(image_path, language_code, button):
    image = cv2.imread(image_path)
    widget = LoadScreenDeleteDialogButtonWidget(button, languages_by_lang_code[language_code])
    assert widget.update(image) is UpdateStatus.UNSTABLE_IMAGE
    with pytest.raises(UnstableImageError):
        widget.recognize()  # Dry run to simulate two identical images in a row
    assert widget.update(image) is UpdateStatus.STABLE_IMAGE
    recognized = widget.recognize()
    assert recognized is True, f"{button} not recognized in {image_path}"


@pytest.mark.parametrize("image_path, language_code", image_paths_by_lang_code)
def test_load_screen_delete_dialog_body_widget(image_path, language_code):
    image = cv2.imread(image_path)
    widget = LoadScreenDeleteDialogBodyWidget(languages_by_lang_code[language_code])
    assert widget.update(image) is UpdateStatus.UNSTABLE_IMAGE
    with pytest.raises(UnstableImageError):
        widget.recognize()  # Dry run to simulate two identical images in a row
    assert widget.update(image) is UpdateStatus.STABLE_IMAGE
    recognized = widget.recognize()
    assert recognized is True, f"body not recognized in {image_path}"
