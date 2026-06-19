from abc import ABC, abstractmethod
from enum import Enum
from typing import Generic, TypeVar, Literal

import numpy as np

from wa_types import Box
from .hashed_image import CRC32HashedImage, HashedImage


class UpdateStatus(Enum):
    # The image is equal with current one.
    STABLE_IMAGE = "STABLE_IMAGE"
    # Image is differ with the current one.
    # We need two equal images in a row in order to prevent screen tearing.
    UNSTABLE_IMAGE = "UNSTABLE_IMAGE"


class AbstractWidget(ABC):
    def __init__(self):
        self.reset()

    def update(self, screen: np.ndarray) -> UpdateStatus:
        update_status = self._do_update(screen)
        self._on_update(update_status)
        return update_status

    @property
    @abstractmethod
    def crop_box(self) -> Box: ...

    def reset(self):
        pass

    @abstractmethod
    def _do_update(self, screen: np.ndarray) -> UpdateStatus: ...

    def _on_update(self, update_staus: UpdateStatus):
        """Hook that is called on image update"""


class ImageDataWidgetError(Exception):
    """
    Common error for ImageDataWidget
    """


class NoUpdateError(ImageDataWidgetError):
    """
    Raises when data is fetched from None image.

    Prevents screen tearing.
    """

class UnstableImageError(ImageDataWidgetError):
    """
    Raises when data is fetched from unstable image.

    Prevents screen tearing.
    """

_DataT = TypeVar("_DataT")


class _NoUpdateType(Enum):
    NO_UPDATE = "NO_UPDATE"


class AbstractDataWidget(AbstractWidget, Generic[_DataT]):
    _data: _DataT | UpdateStatus | Literal[_NoUpdateType.NO_UPDATE]

    def _on_update(self, update_staus: UpdateStatus):
        match update_staus:
            case UpdateStatus.UNSTABLE_IMAGE:
                self._data = UpdateStatus.UNSTABLE_IMAGE
            case UpdateStatus.STABLE_IMAGE:
                # do not rewrite existent _DataT instance
                if self._data in (_NoUpdateType.NO_UPDATE, UpdateStatus.UNSTABLE_IMAGE):
                    self._data = UpdateStatus.STABLE_IMAGE
            case _:
                raise ValueError(f"Unprocessed {update_staus}")

    def reset(self):
        super().reset()
        self._data = _NoUpdateType

    def data(self) -> _DataT:
        """
        Caution: Do not call data() without calling update.
        Caution: Do not call data() after update returns UNSTABLE_IMAGE status.
        """
        if self._data is UpdateStatus.UNSTABLE_IMAGE:
            raise UnstableImageError
        elif self._data is _NoUpdateType.NO_UPDATE:
            raise NoUpdateError
        elif self._data is UpdateStatus.STABLE_IMAGE:
            self._data = self._build_data()
        return self._data


    @abstractmethod
    def _build_data(self) -> _DataT: ...


class ImageWidget(AbstractWidget):
    _image: HashedImage

    def __init__(self, crop_box: Box):
        super().__init__()
        self._crop_box = crop_box

    def reset(self):
        self._image = CRC32HashedImage()

    @property
    def crop_box(self) -> Box:
        return self._crop_box

    @property
    def hashed_image(self) -> HashedImage:
        return self._image

    def _do_update(self, screen: np.ndarray) -> UpdateStatus:
        image = CRC32HashedImage(screen[self._crop_box.slice])
        changed = self._image != image
        self._image = image
        return UpdateStatus.UNSTABLE_IMAGE if changed else UpdateStatus.STABLE_IMAGE


class ImageDataWidget(ImageWidget, AbstractDataWidget[_DataT], ABC):
    def __init__(self, crop_box: Box):
        super().__init__(crop_box=crop_box)

    def _build_data(self) -> _DataT:
        assert self._image.image is not None
        return self._build_image_data(self._image.image)

    @abstractmethod
    def _build_image_data(self, image: np.array) -> _DataT: ...


class ContainerDataWidget(AbstractDataWidget[_DataT], ABC):
    def __init__(self, *widgets: AbstractWidget, use_background_widget: bool = False):
        self._widgets = widgets
        self._background_widget = ImageWidget(self.crop_box) if use_background_widget else None
        super().__init__()

    def reset(self):
        super().reset()
        for widget in self._widgets:
            widget.reset()
        if self._background_widget is not None:
            self._background_widget.reset()

    @property
    def crop_box(self) -> Box:
        return Box.union(*(widget.crop_box for widget in self._widgets))

    def _do_update(self, screen: np.ndarray) -> UpdateStatus:
        update_statuses = tuple(widget.update(screen=screen)
                                for widget in self._widgets)
        if self._background_widget is not None:
            background_update_status = self._background_widget.update(screen)
            if background_update_status is UpdateStatus.STABLE_IMAGE:
                if any(update_status is not UpdateStatus.STABLE_IMAGE
                       for update_status in update_statuses):
                    raise Exception("Some widget images are not stable while bound background image is stable")
            return background_update_status
        return (UpdateStatus.STABLE_IMAGE
                if all(update_status is UpdateStatus.STABLE_IMAGE
                       for update_status in update_statuses)
                else UpdateStatus.UNSTABLE_IMAGE)
