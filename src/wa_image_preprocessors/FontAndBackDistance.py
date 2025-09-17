import cv2
import numpy as np

from wa_image_preprocessors.Preprocessor import Preprocessor


class FontAndBackDistancePreprocessor(Preprocessor):
    def _preprocess(self, img: np.ndarray):
        yield img, f"origin, shape={img.shape}, dtype={img.dtype}"
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        yield gray, "grayscale"

        # Blur to suppress small artifacts
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)
        yield gray, "blurred"
        norm = cv2.normalize(blurred, None, 0, 255, cv2.NORM_MINMAX)
        # Contrast enhancement - helps with faint text
        yield norm, "norm"
        binary_threshold = cv2.adaptiveThreshold(
            norm,
            maxValue=255,
            adaptiveMethod=cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            thresholdType=cv2.THRESH_BINARY_INV,  # inversion
            blockSize=7,  # block size
            C=16  # offset constant
        )
        yield binary_threshold, "binary_threshold"
        # Additional erosion to remove edges and keep the center of letters
        font_mask = cv2.erode(binary_threshold, np.ones((3, 3), np.uint8), iterations=1)
        yield font_mask, "font_mask"

        # Adaptive binarization
        # adaptiveThreshold works better for uneven backgrounds
        back_mask = cv2.dilate(binary_threshold, np.ones((5, 5), np.uint8), iterations=3)
        back_mask = 255 - back_mask
        yield back_mask, "back_mask"

        # Average font color
        font_pixels = img[font_mask > 0]
        font_color = np.mean(font_pixels, axis=0) if len(font_pixels) > 0 else np.array([0, 0, 0])
        print("font_color:", font_color)

        # Average background color
        bg_pixels = img[back_mask > 0]
        bg_color = np.mean(bg_pixels, axis=0) if len(bg_pixels) > 0 else np.array([255, 255, 255])
        print("bg_color:", bg_color)

        # Grayscale based on proximity
        # Calculate Euclidean distance to font color and background color
        img_float = img.astype(np.float32)
        dist_font = np.linalg.norm(img_float - font_color, axis=2)
        dist_bg = np.linalg.norm(img_float - bg_color, axis=2)

        # The closer to the font color — the brighter (255), the closer to the background — the darker (0)
        closeness = dist_bg / (dist_font + dist_bg + 1e-6)  # normalization
        closeness_gray = (closeness * 255).astype(np.uint8)

        # Invert to get dark letters on a light background
        closeness_gray = 255 - closeness_gray

        return closeness_gray
