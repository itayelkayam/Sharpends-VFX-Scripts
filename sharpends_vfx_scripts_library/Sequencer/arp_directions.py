from dataclasses import dataclass, asdict, field
import copy
from abc import ABC, abstractmethod
import random

from .note_rhythm_models import Note, Break

class ArpDirection(ABC):
    """Arp Direction abstract base class, defining the interface required for creating additional arp directions"""
    def __init__(self, name: str):
        self.name: str = name

    @abstractmethod
    def transform_pattern(self, pattern: list[Note | Break]):
        pass


class DirUp(ArpDirection):
    """Arp Direction Up: Iterate pattern from start to finish"""
    def __init__(self):
        super().__init__(name='Up')

    def transform_pattern(self, pattern: list[Note | Break]):
        return pattern


class DirDown(ArpDirection):
    """Arp Direction Down: Iterate pattern from finish to start"""
    def __init__(self):
        super().__init__(name='Down')

    def transform_pattern(self, pattern: list[Note | Break]):
        return list(reversed(pattern))


class DirUpPlusDown(ArpDirection):
    """Arp Direction Up+Down: Iterate pattern from start to finish, then from finish to start (inclusive)"""
    def __init__(self):
        super().__init__(name='Up+Down')

    def transform_pattern(self, pattern: list[Note | Break]):
        down_part = list(reversed(copy.deepcopy(pattern)))
        return pattern + down_part


class DirUpDown(ArpDirection):
    """Arp Direction Up|Down: Iterate pattern from start to finish, then from finish to start (exclusive)"""
    def __init__(self):
        super().__init__(name='Up|Down')

    def transform_pattern(self, pattern: list[Note | Break]):
        down_part = list(reversed(copy.deepcopy(pattern)))
        down_part.pop(0)
        if len(down_part) > 1:
            down_part.pop(-1)
        return pattern + down_part

class DirDownPlusUp(ArpDirection):
    """Arp Direction Down+Up: Iterate pattern from finish to start, then from start to finish (inclusive)"""
    def __init__(self):
        super().__init__(name='Down+Up')

    def transform_pattern(self, pattern: list[Note | Break]):
        down_part = list(reversed(copy.deepcopy(pattern)))
        return down_part + pattern


class DirDownUp(ArpDirection):
    """Arp Direction Down|Up: Iterate pattern from finish to start, then from start to finish (exclusive)"""
    def __init__(self):
        super().__init__(name='Down|Up')

    def transform_pattern(self, pattern: list[Note | Break]):
        down_part = list(reversed(copy.deepcopy(pattern)))
        up_part = copy.deepcopy(pattern)
        up_part.pop(0)
        if len(up_part) > 1:
            up_part.pop(-1)
        return down_part + up_part


class DirRandom(ArpDirection):
    """Arp Direction Random: Iterate pattern randomly"""
    def __init__(self):
        super().__init__(name='Random')

    def transform_pattern(self, pattern: list[Note | Break]):
        shuffled_pattern = copy.deepcopy(pattern)
        random.shuffle(shuffled_pattern)
        return shuffled_pattern


@dataclass
class ArpDirections:
    UP: str = field(default_factory=lambda: DirUp())
    DOWN: str = field(default_factory=lambda: DirDown())
    UP_DOWN: str = field(default_factory=lambda: DirUpDown())
    UP_PLUS_DOWN: str = field(default_factory=lambda: DirUpPlusDown())
    DOWN_UP: str = field(default_factory=lambda: DirDownUp())
    DOWN_PLUS_UP: str = field(default_factory=lambda: DirDownPlusUp())
    RANDOM: str = field(default_factory=lambda: DirRandom())

    @property
    def list_interface(self):
        return [value.name for value in asdict(self).values()]

    def transform_pattern_by_direction(self, direction_index: int, pattern: list[Note | Break]):
        direction_list: list[ArpDirection] = [value for value in asdict(self).values()]
        direction_obj = direction_list[direction_index]
        ret_pattern = direction_obj.transform_pattern(pattern=pattern)
        return ret_pattern
