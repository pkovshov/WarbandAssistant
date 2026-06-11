"""RapidOCR-based OCR engine for Warband Assistant.

WHY RapidOCR (replaced pytesseract):
  tesseract failed on several dataset items:
  - EN items 323, 324, 348: output contained double '\\n\\n'; the calendar
    parser splits on '\\n' and expected exactly 2 parts, getting 3 instead.
  - RU item 710: new graphics settings made the game font unreadable for
    tesseract.
  RapidOCR with the eslav_PP-OCRv5_rec_mobile model achieves 660/660 pass
  on the map_calendars dataset (vs ~655/659 for tesseract).

WHY two-line split with use_det=False (no bounding-box detection):
  The calendar crop is 380×64px — too small for reliable box detection.
  Observed failures in detection mode:
  - EN item 29 (day=1): single digit '1' not detected at all.
  - EN item 31 (day=9): digit '9' misread as '6'.
  - 2× upscaling (min_side_len=110) fixed item 29 but broke 'Dawn' → ['Da','ume'].
  The widget always has exactly 2 lines. Solution: split the crop at mid-height
  and call engine(strip, use_det=False, use_cls=False) for each half — the
  recognition model treats the whole strip as one text region with no detection
  step. Incidental UI text overlaid on the crop at smaller size is ignored
  because the recognition context is dominated by the large calendar characters.
  Items 166 and 167 (previously None in tesseract due to UI text overlap) now
  read correctly.

WHY preprocessing is disabled:
  GrayscaleThresholdPreprocessor(threshold=117) clips brightness to 117. This
  made RU 'Полночь' unreadable for RapidOCR (confidence 0.58, output '9hOHиOЦ')
  because it destroyed the contrast that RapidOCR's internal normaliser relies
  on. Without preprocessing, confidence is 0.97 and output is correct.
  RapidOCR applies its own normalisation; external preprocessing is not needed.

WHY det_box_thresh=0.3:
  Lower threshold lets the detector catch small characters. Relevant for
  detection-based callers; not used by rapid_ocr_two_lines (det is off there).

HOW the homoglyph problem is solved via rec_keys_path:
  The eslav model's training dictionary (ppocrv5_eslav_dict.txt) contains ~793
  characters including both Cyrillic А-Я/а-я and Latin A-Z/a-z. Because many
  pairs look identical on screen (Cyrillic 'р' and Latin 'p', etc.), the model
  sometimes fires the wrong neuron, producing Latin homoglyphs: 'PaccBet'
  instead of 'Рассвет'.

  CTC decoding maps output neuron index i → character on line i of the keys
  file. By shipping a remapped keys file where each Latin homoglyph is replaced
  by its Cyrillic counterpart *at the same line index*, the decoder emits
  Cyrillic directly — no post-processing needed. The line count must stay
  identical to the original so the index mapping remains valid.

  Old approach: str.translate(_LATIN_TO_CYRILLIC) applied after decoding.
  Current approach: _build_remapped_keys_file builds the remapped file once
  from the downloaded original and rec_keys_path points RapidOCR to it.
"""

import logging
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
from rapidocr_onnxruntime import RapidOCR

from wa_types import LanguageCode

_CACHE_DIR = Path.home() / ".cache" / "warband_assistant" / "rapidocr"

_RU_MODEL_URL = ("https://www.modelscope.cn/models/RapidAI/RapidOCR/resolve"
                 "/v3.8.0/onnx/PP-OCRv5/rec/eslav_PP-OCRv5_rec_mobile.onnx")
_RU_KEYS_URL = ("https://www.modelscope.cn/models/RapidAI/RapidOCR/resolve"
                "/v3.8.0/paddle/PP-OCRv5/rec/eslav_PP-OCRv5_rec_mobile"
                "/ppocrv5_eslav_dict.txt")

# Latin-to-Cyrillic homoglyph pairs found in the eslav model's output.
# Used by _build_remapped_keys_file to patch the CTC keys file at index level.
# Only visually identical pairs are included; Latin chars without a Cyrillic
# twin (e.g. 'f', 'g', 'j') are left in the dictionary unchanged.
_LATIN_TO_CYRILLIC: dict[str, str] = {
    'A': 'А', 'a': 'а',
    'B': 'В',
    'C': 'С', 'c': 'с',
    'E': 'Е', 'e': 'е',
    'H': 'Н',
    'K': 'К', 'k': 'к',
    'M': 'М',
    'n': 'н',
    'O': 'О', 'o': 'о',
    'P': 'Р', 'p': 'р',
    'T': 'Т',
    'X': 'Х', 'x': 'х',
    'y': 'у',
}

_engines: dict[LanguageCode, RapidOCR] = {}
_logger = logging.getLogger(__name__)


def _ensure_file(url: str, dest: Path) -> None:
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        _logger.info("Downloading %s to %s", url, dest)
        urllib.request.urlretrieve(url, dest)


def _build_remapped_keys_file(original: Path, remapped: Path) -> None:
    """Write a copy of the CTC keys file with Latin homoglyphs swapped to Cyrillic.

    A PaddleOCR/RapidOCR keys file has one character per line; line N is the
    character that CTC neuron N decodes to. We replace single-character lines
    that are known homoglyphs while leaving everything else — including line
    count — unchanged, so the neuron→character mapping stays valid.
    """
    if remapped.exists():
        return
    lines = original.read_text(encoding="utf-8").split("\n")
    patched = [
        _LATIN_TO_CYRILLIC[line] if len(line) == 1 and line in _LATIN_TO_CYRILLIC else line
        for line in lines
    ]
    remapped.write_text("\n".join(patched), encoding="utf-8")
    _logger.info("Wrote remapped keys file: %s", remapped)


def _get_engine(language_code: LanguageCode) -> RapidOCR:
    engine = _engines.get(language_code)
    if engine is None:
        _logger.debug("Creating RapidOCR engine for lang=%s", language_code)
        match language_code:
            case LanguageCode.EN:
                engine = RapidOCR(det_box_thresh=0.3)
            case LanguageCode.RU:
                model_path = _CACHE_DIR / "eslav_PP-OCRv5_rec_mobile.onnx"
                orig_keys = _CACHE_DIR / "ppocrv5_eslav_dict.txt"
                remapped_keys = _CACHE_DIR / "ppocrv5_eslav_dict_remapped.txt"
                _ensure_file(_RU_MODEL_URL, model_path)
                _ensure_file(_RU_KEYS_URL, orig_keys)
                _build_remapped_keys_file(orig_keys, remapped_keys)
                engine = RapidOCR(
                    rec_model_path=str(model_path),
                    rec_keys_path=str(remapped_keys),
                    det_box_thresh=0.3,
                )
            case _:
                raise ValueError(f"Unknown language code: {language_code}")
        _engines[language_code] = engine
    return engine


def _assemble_text(result: Any) -> str:
    """Assemble RapidOCR detection results into a newline-separated string.

    Groups bounding boxes by vertical proximity using center_y. A new line
    starts when the gap between consecutive center_ys exceeds 0.5 × average
    box height. Within each line boxes are sorted left-to-right by x.

    Not used by rapid_ocr_two_lines (which runs with use_det=False). Kept here
    for detection-based callers that receive raw box results.

    Why center_y and not y_top vs current_bottom:
      On the 380×64px calendar crop, 'M' in "May" has y_bottom=37 and the next
      line "Dawn" starts at y_top=35. Comparing bottom edges merged both lines
      into one. Grouping by center_y with a 0.5×avg_h threshold separates them
      correctly.
    """
    if not result:
        return ""
    items = []
    for item in result:
        box = item[0]
        text = item[1]
        y_top = int(box[0][1])
        y_bottom = int(max(box[2][1], box[3][1]))
        center_y = (y_top + y_bottom) / 2
        x_left = int(box[0][0])
        box_h = max(y_bottom - y_top, 1)
        items.append((center_y, x_left, text, box_h))
    items.sort()
    avg_h = sum(h for _, _, _, h in items) / len(items)
    gap_threshold = avg_h * 0.5
    lines: list[list[tuple[int, str]]] = []
    current_line: list[tuple[int, str]] = []
    prev_center_y: float = items[0][0]
    for center_y, x_left, text, _ in items:
        if center_y - prev_center_y > gap_threshold:
            lines.append(current_line)
            current_line = []
        current_line.append((x_left, text))
        prev_center_y = center_y
    if current_line:
        lines.append(current_line)
    return "\n".join(" ".join(t for _, t in sorted(line)) for line in lines)


def _process_single_strip(result: Any, whitelist: set[str]) -> str:
    text = result[0][0] if result else ""
    # Homoglyph correction happens at CTC decode time via the remapped keys
    # file — no str.translate needed here.
    return "".join(c for c in text if c in whitelist).strip()


def rapid_ocr_two_lines(image: np.ndarray,
                        language_code: LanguageCode,
                        whitelist: str) -> tuple[str, str]:
    """Run recognition on a two-line image crop split at mid-height.

    Passes each half-strip to the engine with use_det=False, use_cls=False so
    the recognition model treats the strip as a single text region. See module
    docstring for the reasoning behind this approach.
    """
    engine = _get_engine(language_code)
    middle = image.shape[0] // 2
    top_result, _ = engine(image[:middle], use_det=False, use_cls=False)
    bot_result, _ = engine(image[middle:], use_det=False, use_cls=False)
    whitelist_set = set(whitelist)
    return (_process_single_strip(top_result, whitelist_set),
            _process_single_strip(bot_result, whitelist_set))
