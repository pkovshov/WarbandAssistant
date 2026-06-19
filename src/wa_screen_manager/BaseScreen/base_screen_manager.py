from abc import ABC, abstractmethod
from enum import Enum

import numpy as np

from wa_screen_manager.GameScreenEvent import GameScreenEvent


class ScreenResult(Enum):
    UNSTABLE_IMAGE = "UNSTABLE_IMAGE"
    UNRECOGNIZED_SCREEN = "UNRECOGNIZED_SCREEN"


class BaseScreenManager(ABC):
    @abstractmethod
    def process_screenshot(self, img: np.ndarray) -> GameScreenEvent | ScreenResult:
        ...

    def on_exit(self):
        """Call when find another appropriate screen"""