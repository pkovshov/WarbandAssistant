import glob
from os import path

import cv2
import pytest

import path_conf
from wa_language import Language
from wa_screen_manager.utils.widget import UnstableImageError, UpdateStatus
from wa_types import LanguageCode
from wa_screen_manager.load_screen.load_screen_buttons import LoadScreenButton
from wa_screen_manager.load_screen.load_screen_button_widget import LoadScreenButtonWidget

dataset_dir = path.join(path_conf.datasets, "load_screens")

languages_by_lang_code = {
    langcode: Language.load(langcode)
    for langcode in LanguageCode
}

load_screen_button_widget_params = [
    (image_path, langcode, button)
    for langcode in LanguageCode
    for image_path in sorted(glob.glob(path.join(dataset_dir, str(langcode), "*.png")))
    for button in LoadScreenButton
]


@pytest.mark.parametrize("image_path, language_code, button", load_screen_button_widget_params)
def test_load_screen_button_widget(image_path, language_code, button):
    image = cv2.imread(image_path)
    widget = LoadScreenButtonWidget(button, languages_by_lang_code[language_code])
    assert widget.update(image) is UpdateStatus.UNSTABLE_IMAGE
    with pytest.raises(UnstableImageError):
        widget.recognize()  # Dry run to simulate two identical images in a row
    assert widget.update(image) is UpdateStatus.STABLE_IMAGE
    recognized = widget.recognize()
    assert recognized is True, f"{button} not recognized in {image_path}"


test_load_screen_event_params = [
    (image_path, langcode)
    for langcode in LanguageCode
    for image_path in sorted(glob.glob(path.join(dataset_dir, str(langcode), "*.png")))
]
