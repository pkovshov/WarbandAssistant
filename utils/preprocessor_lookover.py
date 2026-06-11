#!/usr/bin/env python3
import argparse
import os
from os import path
from pathlib import Path
import sys
import traceback

import cv2

project_dir = Path(__file__).parent.parent.absolute()
src_dir = project_dir.joinpath('src')
sys.path.append(str(src_dir))

from wa_image_preprocessors.Preprocessor import Preprocessor

def main():
    parser = argparse.ArgumentParser(
        description="Apply a preprocessing to the image file."
    )
    parser.add_argument(
        "path",
        help="Path to the input image file"
    )
    parser.add_argument(
        "-p", "--preprocessor",
        metavar="NAME",
        default="IdentityPreprocessor",
        help="Name of the preprocessor to apply (default: IdentityPreprocessor)"
    )

    args = parser.parse_args()

    img_path = args.path
    preprocessor_name = args.preprocessor
    print(f"Input image file path: {img_path}")
    print(f"Preprocessor name: {preprocessor_name}")

    if not path.isfile(img_path):
        print(f"Input image file does not exists {img_path}")
    try:
        img = cv2.imread(img_path)
        if img is None:
            raise Exception("None on reading image file")
    except Exception as error:
        print(traceback.format_exc())
        print(f"Cannot load input image ({img_path}), error: {error}")
        sys.exit(1)

    try:
        preprocessor = Preprocessor.create(preprocessor_name)
    except Exception as error:
        print(traceback.format_exc())
        print(f"Cannot create {preprocessor_name} preprocessor, error: {error}")
        from wa_image_preprocessors.Identity import IdentityPreprocessor
        preprocessor = IdentityPreprocessor()
        print(f"Use IdentityPreprocessor")

    gen = preprocessor._preprocess(img)

    images_with_descriptions = []
    try:
        while True:
            images_with_descriptions.append(next(gen))
    except StopIteration as stop:
        images_with_descriptions.append((stop.value, "Final result"))

    for img, description in images_with_descriptions:
        print(description)
        cv2.imshow(description, img)

    # Wait until all windows are closed manually or Esc is pressed
    while True:
        if cv2.waitKey(100) == 27:  # Esc key
            break

        open_windows = [cv2.getWindowProperty(desc, cv2.WND_PROP_VISIBLE) >= 1
                        for _, desc in images_with_descriptions]
        if not any(open_windows):
            break

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
