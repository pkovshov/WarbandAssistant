import cv2
import numpy as np

from wa_image_preprocessors.Preprocessor import Preprocessor


class FontAndBackDistancePreprocessor(Preprocessor):
    def _preprocess(self, img: np.ndarray):
        yield img, f"origin, shape={img.shape}, dtype={img.dtype}"
        # --- 2. Конвертация в оттенки серого ---
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        yield gray, "grayscale"

        # --- 3. Шумоподавление ---
        # GaussianBlur — сглаживает шум, но сохраняет контуры
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)
        yield gray, "blurred"

        # --- 4. Адаптивная бинаризация ---
        # adaptiveThreshold лучше для неравномерного фона
        binary = cv2.adaptiveThreshold(
            blurred, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV,  # инверсия сразу
            31,  # размер блока
            15  # константа смещения
        )
        yield binary, "binary"

        # --- 5. Морфология ---
        # Убираем шум и соединяем буквы
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
        morph = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=1)

        return morph
