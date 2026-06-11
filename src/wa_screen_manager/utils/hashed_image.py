import zlib
from abc import ABC, abstractmethod
from typing import Hashable, TypeVar, Generic

import numpy as np


HashTypeT = TypeVar("HashTypeT", bound=Hashable)


class HashedImage(ABC, Generic[HashTypeT]):
    def __init__(self):
        self._image : np.ndarray | None = None
        self._hash : HashTypeT | None = None

    @classmethod
    @abstractmethod
    def _do_hash(cls, data: bytes) -> HashTypeT: ...

    def update(self, image: np.ndarray) -> bool:
        """
        Replaces the held image with the given one if it differs.

        :param image: Image to be hashed
        :return: True if the image differs from the held one and was updated, False otherwise
        """
        new_hash = self._do_hash(image.tobytes())
        if self._hash != new_hash or not np.array_equal(self._image, image):
            self._image = image
            self._hash = new_hash
            return True
        return False


class CRC32HashedImage(HashedImage):
    """
    Tests:
    >>> import numpy as np
    >>> img1 = np.zeros((2, 2), dtype=np.uint8)
    >>> img2 = np.ones((2, 2), dtype=np.uint8)
    >>> hashed_image = CRC32HashedImage()
    >>> hashed_image.update(img1)
    True
    >>> hashed_image.update(img1.copy())
    False
    >>> hashed_image.update(img2)
    True
    >>> hashed_image.update(img2.copy())
    False
    """

    @classmethod
    def _do_hash(cls, data: bytes) -> int:
        return zlib.crc32(data)
