from dataclasses import dataclass


class GameScreenEvent:
    pass


@dataclass(frozen=True)
class UnknownScreenEvent(GameScreenEvent):
    pass
