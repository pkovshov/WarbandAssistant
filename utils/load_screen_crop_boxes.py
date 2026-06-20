#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

project_dir = Path(__file__).parent.parent.absolute()
src_dir = project_dir.joinpath('src')
sys.path.append(str(src_dir))

from wa_types import Box
from wa_screen_manager.load_screen import load_screen_config


def main():
    parser = argparse.ArgumentParser(
        description="Crop the load screen boxes from an image onto a black background."
    )
    parser.add_argument("input", help="Path to the input PNG image")
    parser.add_argument("output", help="Path to the output PNG image")
    args = parser.parse_args()

    image = np.array(Image.open(args.input))
    result = np.zeros_like(image)

    boxes = load_screen_config.game_slot_sample_boxes
    for box in boxes:
        result[box.slice] = image[box.slice]

    Image.fromarray(result).save(args.output)


if __name__ == "__main__":
    main()
