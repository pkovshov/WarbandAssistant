from os import path

import path_conf
from wa_types import Box

#TODO: Remove
dialog_screen_blank_img_path = path.join(path_conf.samples,
                                         "dialog_screen_blank.png")

title_box = Box(668, 72, 1819, 118)
fuzzy_title_score_cutoff = 75

relation_box = Box(98, 420, 516, 450)

body_box = Box(668, 152, 1819, 600)
