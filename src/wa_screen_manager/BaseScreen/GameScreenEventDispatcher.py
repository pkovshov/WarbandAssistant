from typing import Callable

from wa_typechecker import typechecked

from ..GameScreenEvent import GameScreenEvent


class GameScreenEventDispatcher:
    def __init__(self):
        self.__handlers = []
        self.__prev_event = None

    @typechecked
    def append_handler(self, handler: Callable[[GameScreenEvent], None]):
        if handler not in self.__handlers:
            self.__handlers.append(handler)

    @typechecked
    def _dispatch(self, event: GameScreenEvent):
        if event != self.__prev_event:
            self.__prev_event = event
            for handler in self.__handlers:
                handler(event)
