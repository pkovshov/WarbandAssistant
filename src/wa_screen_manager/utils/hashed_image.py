import zlib
from abc import ABC, abstractmethod
from typing import Hashable, TypeVar, Generic

import numpy as np


HashTypeT = TypeVar("HashTypeT", bound=Hashable)


class HashedImage(ABC, Generic[HashTypeT]):
    def __init__(self, image: np.ndarray | None = None):
        self._image : np.ndarray | None = image
        self._hash : HashTypeT | None = (
            None
            if image is None
            else self._do_hash(image.tobytes())
        )

    def __hash__(self):
        return self._hash

    def __eq__(self, other):
        return (isinstance(other, HashedImage) and
                self._hash == other._hash and
                np.array_equal(self._image, other._image))

    @property
    def image(self) -> np.ndarray | None:
        return self._image

    @classmethod
    @abstractmethod
    def _do_hash(cls, data: bytes) -> HashTypeT: ...


class CRC32HashedImage(HashedImage[int]):
    """
    Tests:
    >>> import numpy as np
    >>> img1 = np.zeros((2, 2), dtype=np.uint8)
    >>> img2 = np.ones((2, 2), dtype=np.uint8)
    >>> hashed_image_0 = CRC32HashedImage()
    >>> hashed_image_1 = CRC32HashedImage(img1)
    >>> hashed_image_2 = CRC32HashedImage(img2)
    >>> hashed_image_0 == hashed_image_1
    False
    >>> hashed_image_1 == CRC32HashedImage(img1.copy())
    True
    >>> hashed_image_1 == hashed_image_2
    False
    >>> hashed_image_2 == CRC32HashedImage(img2.copy())
    True
    """

    @classmethod
    def _do_hash(cls, data: bytes) -> int:
        return zlib.crc32(data)
