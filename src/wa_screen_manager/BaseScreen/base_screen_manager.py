from abc import ABC, abstractmethod

import numpy as np

from wa_screen_manager.GameScreenEvent import GameScreenEvent


class BaseScreenManager(ABC):
    @abstractmethod
    def process_screenshot(self, img: np.ndarray) -> GameScreenEvent | None:
        ...
