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


# Latin characters that the eslav model sometimes outputs instead of their
# visually identical Cyrillic counterparts (homoglyphs).
# Applied to Russian OCR output before whitelist filtering.
_LATIN_TO_CYRILLIC = str.maketrans({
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
})

_engines: dict[LanguageCode, RapidOCR] = {}
_logger = logging.getLogger(__name__)

def _ensure_file(url: str, dest: Path) -> None:
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        _logger.info("Downloading %s to %s", url, dest)
        urllib.request.urlretrieve(url, dest)


def _get_engine(language_code: LanguageCode) -> RapidOCR:
    engine = _engines.get(language_code)
    if engine is None:
        _logger.debug("Creating RapidOCR engine for lang=%s", language_code)
        match language_code:
            case LanguageCode.EN:
                engine = RapidOCR(det_box_thresh=0.3)
            case LanguageCode.RU:
                model_path = _CACHE_DIR / "eslav_PP-OCRv5_rec_mobile.onnx"
                keys_path = _CACHE_DIR / "ppocrv5_eslav_dict.txt"
                _ensure_file(_RU_MODEL_URL, model_path)
                _ensure_file(_RU_KEYS_URL, keys_path)
                engine = RapidOCR(
                    rec_model_path=str(model_path),
                    rec_keys_path=str(keys_path),
                    det_box_thresh=0.3,
                )
            case _:
                raise ValueError(f"Unknown language code: {language_code}")
        _engines[language_code] = engine
    return engine


def _assemble_text(result) -> str:
    """Assemble RapidOCR bounding-box results into a newline-separated string.

    Groups boxes by vertical proximity using each box's center_y. A new line
    starts when the gap between consecutive center_ys exceeds half the average
    box height. Within each line boxes are sorted left-to-right by x.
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


def _process_two_lines_single_result(result: Any,
                                     language_code: LanguageCode,
                                     whitelist: set[str]) -> str:
    text = result[0][0] if result else ""
    if language_code is LanguageCode.RU:
        text = text.translate(_LATIN_TO_CYRILLIC)
    return "".join(c for c in text if c in whitelist).strip()


def rapid_ocr_two_lines(image: np.ndarray,
                        language_code: LanguageCode,
                        whitelist: str) -> tuple[str, str]:
    engine = _get_engine(language_code)
    middle = image.shape[0] // 2
    top_result, _ = engine(image[:middle], use_det=False, use_cls=False)
    bot_result, _ = engine(image[middle:], use_det=False, use_cls=False)
    whitelist_set = set(whitelist)
    return (_process_two_lines_single_result(top_result, language_code, whitelist_set),
            _process_two_lines_single_result(bot_result, language_code, whitelist_set))
