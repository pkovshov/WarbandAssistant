from abc import ABC, abstractmethod
from enum import Enum
from typing import Generic, TypeVar

import numpy as np

from wa_types import Box
from .hashed_image import CRC32HashedImage, HashedImage


class UpdateStatus(Enum):
    # The image is equal with current one.
    STABLE_IMAGE = "STABLE_IMAGE"
    # Image is differ with the current one.
    # We need two equal images in a row in order to prevent screen tearing.
    UNSTABLE_IMAGE = "UNSTABLE_IMAGE"


class UnstableImageError(Exception):
    """
    Raises when two subsequent are not equal.

    Prevents screen tearing.
    """

class _UndefinedRecognitionValueType:
    __slots__ = ()
    def __repr__(self): return "_UndefinedRecognitionValue"


_UndefinedRecognitionValue = _UndefinedRecognitionValueType()


_RecognitionValueT = TypeVar("_RecognitionValueT")


class AbstractWidget(Generic[_RecognitionValueT], ABC):
    @abstractmethod
    def update(self, screen: np.ndarray) -> UpdateStatus: ...

    @abstractmethod
    def recognize(self) -> _RecognitionValueT: ...


class WidgetContainer(AbstractWidget[_RecognitionValueT], ABC):
    def __init__(self, *widgets):
        self._widgets = widgets

    def update(self, screen: np.ndarray) -> UpdateStatus:
        update_statuses = tuple(widget.update(screen=screen)
                                for widget in self._widgets)
        return (UpdateStatus.UNSTABLE_IMAGE
                if any(update_status is UpdateStatus.UNSTABLE_IMAGE
                       for update_status in update_statuses)
                else UpdateStatus.STABLE_IMAGE)


class BaseWidget(AbstractWidget[_RecognitionValueT]):
    def __init__(self, crop_box: Box):
        self._cached_image : CRC32HashedImage = CRC32HashedImage()
        self._crop_box = crop_box
        self._recognition_value : _RecognitionValueT | _UndefinedRecognitionValueType = _UndefinedRecognitionValue
        self._stable_image : bool = False

    def update(self, screen: np.ndarray) -> UpdateStatus:
        cached_image = CRC32HashedImage(screen[self._crop_box.slice])
        update = self._cached_image != cached_image
        self._on_cached_image_update(update, self._cached_image, cached_image)
        self._cached_image = cached_image
        return UpdateStatus.UNSTABLE_IMAGE if update else UpdateStatus.STABLE_IMAGE

    def recognize(self) -> _RecognitionValueT:
        """
        Recognize current image

        Caution: Do not call recognize if update returned UNSTABLE_IMAGE update status.
        """
        if not self._stable_image:
            raise UnstableImageError
        if self._recognition_value is _UndefinedRecognitionValue:
            self._recognition_value = self._do_recognize(self._cached_image.image)
        return self._recognition_value

    def _on_cached_image_update(self, update: bool, prev: HashedImage, curr: HashedImage):
        if update:
            self._recognition_value = _UndefinedRecognitionValue
            self._stable_image = False
        else:
            self._stable_image = True

    @abstractmethod
    def _do_recognize(self, image: np.array) -> _RecognitionValueT: ...
