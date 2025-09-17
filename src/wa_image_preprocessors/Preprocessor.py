from abc import ABC, abstractmethod
import importlib
import logging
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from wa_typechecker import typechecked

def load_all_names():
    current_file = Path(__file__).resolve()
    parent_dir = current_file.parent

    names = SimpleNamespace()

    for file in parent_dir.rglob("*.py"):
        if file == current_file:
            continue
        if file.name.startswith("_"):
            continue

        module_name = file.stem
        module_path = str(file)

        spec = importlib.util.spec_from_file_location(module_name, module_path)
        try:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        except Exception as error:
            logging.getLogger(__name__).warning(f"Cannot load module {module_name}: {error}")
            continue

        for name in dir(module):
            if name.startswith("_"):
                continue
            try:
                setattr(names, name, getattr(module, name))
            except Exception as e:
                logging.getLogger(__name__).warning(f"Cannot add {name} from module {module_name}: {error}")

    return names


class Preprocessor(ABC):
    __names = None
    @classmethod
    def create(cls, name:str, /, *args, **kwargs):
        if cls.__names is None:
            cls.__names = load_all_names()
        instance_cls = getattr(cls.__names, name)
        return instance_cls(*args, **kwargs)

    @typechecked
    def preprocess(self, img: np.ndarray) -> np.ndarray:
        assert (img.dtype == np.uint8 and
                img.ndim == 3 and
                img.shape[2] == 3)
        gen = self._preprocess(img)
        try:
            while True:
                next(gen)
        except StopIteration as stop:
            res = stop.value
            assert (res.dtype == np.uint8 and
                    res.ndim >= 2)
            return res

    @abstractmethod
    def _preprocess(self, img: np.ndarray):
        """
        Generator that yields tuples (images, description) and return the conversion result.
        Implements as generator in order to have an opportunity to inspect interim results.
        """
        ...
