import numpy as np
import pytesseract

from wa_types import LanguageCode


def _lang_code(language_code: LanguageCode) -> str:
    match language_code:
        case LanguageCode.EN:
            return "eng"
        case LanguageCode.RU:
            return "rus"
        case _:
            raise ValueError(f"Unknown language code: {language_code}")

def tesseract_ocr(image: np.ndarray,
                  language_code: LanguageCode,
                  whitelist: str) -> str:
    oem = 1
    pcm = 6
    config = f'--oem {oem} --psm {pcm} -c tessedit_char_whitelist="{whitelist}"'
    result = pytesseract.image_to_string(image,
                                         lang=_lang_code(language_code),
                                         config=config)
    result = result.strip()
    return result
