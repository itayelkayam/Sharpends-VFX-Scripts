import flvfx as vfx
from sharpends_vfx_scripts_library.v2_0_0.common.note_lengths import NoteLengths


R = NoteLengths()

PATTERN_TIME_MULTIPLIERS = [("x1/4", 1 / 4), ("x1/3", 1 / 3), ("x1/2", 1 / 2),
                            ("x1", 1), ("x1.5", 1.5), ("x2", 2), ("x3", 3), ("x4", 4)]
PATTERN_TIME_MULTIPLIERS_INTERFACE = [text for text, value in PATTERN_TIME_MULTIPLIERS]
PATTERN_TIME_MULTIPLIERS_VALUES = [value for text, value in PATTERN_TIME_MULTIPLIERS]

class Note:
    def __init__(self, index: int):
        self.index: int = index
        self.length: float | None = None
        self.length_ppq: int | None = None
        self.vfx_voice: vfx.Voice | None = None

    def release(self):
        if self.vfx_voice is not None:
            self.vfx_voice.release()
            self.vfx_voice = None

    def __str__(self):
        if self.length is None:
            return f"N{self.index + 1}"
        return f"N{self.index + 1}({R.find_name_by_value(self.length)})"

    def __repr__(self):
        if self.length is None:
            return f"N{self.index + 1}"
        return f"N{self.index + 1}({R.find_name_by_value(self.length)})"


def N(index: int):
    return Note(index=index - 1)


class Break:
    def __init__(self):
        self.length = None
        self.length_ppq = None

    def __str__(self):
        if self.length is None:
            return f"B"
        return f"B({R.find_name_by_value(self.length)})"

    def __repr__(self):
        if self.length is None:
            return f"B"
        return f"B({R.find_name_by_value(self.length)})"


def B():
    return Break()
