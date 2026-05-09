from os import path

import cv2
import numpy as np
import pytest

import path_conf
from wa_screen_manager.DialogScreen.dialog_relation_widget import NonStableRegionError, DialogRelationWidget
from wa_types import Box, LanguageCode
from wa_language import Language
from wa_datasets.DialogRelationsDataset import DialogRelationsDataset
from wa_screen_manager.DialogScreen.DialogScreenOCRs import DialogScreenRelationOCR
from wa_screen_manager.DialogScreen.DialogScreenRelationParser import DialogScreenRelationParser
from .base_dataset_staff import lazy_image_value, load_idxes_and_metas_by_langcode

blank_image = cv2.imread(path.join(path_conf.samples, "dialog_screen_blank.png"))

lang = Language.load(LanguageCode.EN)

dataset = DialogRelationsDataset(lazy_load=True)

idxes_and_metas_by_langcode = load_idxes_and_metas_by_langcode(dataset)

widgets_by_lang_code = {
    langcode : DialogRelationWidget(Language.load(langcode))
    for langcode in idxes_and_metas_by_langcode
}

params = [
    (dataset.idx_to_stem(idx),
     langcode,
     meta.relation,
     lazy_image_value(dataset, idx, meta, blank_image),
     widgets_by_lang_code[langcode])
    for langcode, idxes_and_metas in idxes_and_metas_by_langcode.items()
    for idx, meta in idxes_and_metas
]


@pytest.mark.parametrize("idx, language_code, relation_exp, image, widget", params)
def test_dialog_title_dataset(idx, language_code, relation_exp, image, widget):
    with pytest.raises(NonStableRegionError):
        widget.recognize(image)  # Dry run to simulate two identical images in a row
    relation = widget.recognize(image)
    assert relation == relation_exp, f"relation: {relation!r}, expected: {relation_exp!r}"
    assert relation is not None, f"relation: {relation!r}"
