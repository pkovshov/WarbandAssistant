from wa_types import Box, Resolution

button_bar_delete_box = Box(131, 990, 301, 1028)
button_bar_cancel_box = Box(1000, 978, 1218, 1028)
button_bar_load_box = Box(1385, 978, 1600, 1028)

delete_dialog_body_box = Box(558, 333, 1340, 372)
delete_dialog_yes_box = Box(750, 670, 831, 709)
delete_dialog_no_box = Box(1063, 670, 1145, 709)

_FIRST_GAME_SLOT_SAMPLE_LEFT = 62
_FIRST_GAME_SLOT_SAMPLE_TOP = 62
_GAME_SLOT_SAMPLE_BOX_RESOLUTION = Resolution(10, 10)
_GAME_SLOT_RESOLUTION = Resolution(614, 303)

game_slot_sample_boxes = tuple(
    Box(left:= _FIRST_GAME_SLOT_SAMPLE_LEFT + col * _GAME_SLOT_RESOLUTION.width,
        top:= _FIRST_GAME_SLOT_SAMPLE_TOP + row * _GAME_SLOT_RESOLUTION.height,
        left + _GAME_SLOT_SAMPLE_BOX_RESOLUTION.width,
        top + _GAME_SLOT_SAMPLE_BOX_RESOLUTION.height)
    for row in range(3)
    for col in range(3)
)