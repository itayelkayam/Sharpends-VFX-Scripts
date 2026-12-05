import flvfx as vfx
from dataclasses import dataclass, asdict, field
import copy
from collections import Counter
from abc import ABC, abstractmethod
import random


@dataclass
class Interface:
    STEPS = "Steps"
    INTERVAL = "Interval"
    RATE = "Rate"
    PATTERN = "Pattern"
    ENABLE_PATTERN = "Enable Pattern"
    PATTERN_SPEED = "Pattern Speed"
    ARP_DIRECTION = "Arp Direction"


script_text = f"""Sharpend's Arpeggiator
A simple Arpeggiator|Pattern Generator for single notes. Early version for use inside Sample Splicer.
----------------------------
{Interface.INTERVAL}: Interval between steps.
{Interface.ENABLE_PATTERN}: ON/OFF - Pattern/Arpeggiator Mode.
{Interface.PATTERN}: In Pattern Mode - Select the pattern, which is a sequence of notes/rhythm played in loop.
{Interface.PATTERN_SPEED}: In Pattern Mode - Speed Multiplier of Pattern playing.
{Interface.STEPS}: In Arpeggiator Mode - Amount of steps the arpeggiator will generate before repeating.
{Interface.RATE}: In Arpeggiator Mode - Note Length for each step in the arpeggiator.
"""


@dataclass
class NoteLength:
    name: str
    value: float


@dataclass(frozen=True)
class NoteLengths:
    WHOLE: NoteLength = field(default_factory=lambda: NoteLength("Bar", 1))
    HALF: NoteLength = field(default_factory=lambda: NoteLength("1/2", 1 / 2))
    QUARTER: NoteLength = field(default_factory=lambda: NoteLength("1/4", 1 / 4))
    EIGHTH: NoteLength = field(default_factory=lambda: NoteLength("1/8", 1 / 8))
    SIXTEENTH: NoteLength = field(default_factory=lambda: NoteLength("1/16", 1 / 16))
    THIRTY_SECOND: NoteLength = field(default_factory=lambda: NoteLength("1/32", 1 / 32))
    SIXTY_FOURTH: NoteLength = field(default_factory=lambda: NoteLength("1/64", 1 / 64))

    WHOLE_DOTTED: NoteLength = field(default_factory=lambda: NoteLength("1.5 Bar", 1.5))
    HALF_DOTTED: NoteLength = field(default_factory=lambda: NoteLength("1/2.", 1 / 2 * 1.5))
    QUARTER_DOTTED: NoteLength = field(default_factory=lambda: NoteLength("1/4.", 1 / 4 * 1.5))
    EIGHTH_DOTTED: NoteLength = field(default_factory=lambda: NoteLength("1/8.", 1 / 8 * 1.5))
    SIXTEENTH_DOTTED: NoteLength = field(default_factory=lambda: NoteLength("1/16.", 1 / 16 * 1.5))
    THIRTY_SECOND_DOTTED: NoteLength = field(default_factory=lambda: NoteLength("1/32.", 1 / 32 * 1.5))
    SIXTY_FOURTH_DOTTED: NoteLength = field(default_factory=lambda: NoteLength("1/64.", 1 / 64 * 1.5))

    WHOLE_TRIPLET: NoteLength = field(default_factory=lambda: NoteLength("Bar t", 2 / 3))
    HALF_TRIPLET: NoteLength = field(default_factory=lambda: NoteLength("1/2 t", 1 / 2 * 2 / 3))
    QUARTER_TRIPLET: NoteLength = field(default_factory=lambda: NoteLength("1/4 t", 1 / 4 * 2 / 3))
    EIGHTH_TRIPLET: NoteLength = field(default_factory=lambda: NoteLength("1/8 t", 1 / 8 * 2 / 3))
    SIXTEENTH_TRIPLET: NoteLength = field(default_factory=lambda: NoteLength("1/16 t", 1 / 16 * 2 / 3))
    THIRTY_SECOND_TRIPLET: NoteLength = field(default_factory=lambda: NoteLength("1/32 t", 1 / 32 * 2 / 3))
    SIXTY_FOURTH_TRIPLET: NoteLength = field(default_factory=lambda: NoteLength("1/64 t", 1 / 64 * 2 / 3))

    def _sort_by_note_length(self, longest_first: bool = True) -> list[tuple[float, str]]:
        return sorted([(value["value"], value["name"]) for value in asdict(self).values()], reverse=longest_first)

    @property
    def list_interface(self):
        return [name for value, name in self._sort_by_note_length()]

    @property
    def list_values(self):
        return [value for value, name in self._sort_by_note_length()]

    def find_name_by_value(self, value):
        for item in asdict(self).values():
            if item["value"] == value:
                return item["name"]
        raise ValueError(f"Undefined Length value when finding by name: {value}")


PATTERN_TIME_MULTIPLIERS = [("x1/4", 1 / 4), ("x1/3", 1 / 3), ("x1/2", 1 / 2),
                            ("x1", 1), ("x1.5", 1.5), ("x2", 2), ("x3", 3), ("x4", 4)]
PATTERN_TIME_MULTIPLIERS_INTERFACE = [text for text, value in PATTERN_TIME_MULTIPLIERS]
PATTERN_TIME_MULTIPLIERS_VALUES = [value for text, value in PATTERN_TIME_MULTIPLIERS]

R = NoteLengths()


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
        return f"N{self.index + 1}({R.find_name_by_value(self.length)})"

    def __repr__(self):
        return f"N{self.index + 1}({R.find_name_by_value(self.length)})"


def N(index: int):
    return Note(index=index - 1)


class Break:
    def __init__(self):
        self.length = None
        self.length_ppq = None

    def __str__(self):
        return f"B({R.find_name_by_value(self.length)})"

    def __repr__(self):
        return f"B({R.find_name_by_value(self.length)})"


def B():
    return Break()


RHYTHM_PATTERNS: list[list[NoteLength]] = [
    [R.EIGHTH],
    [R.EIGHTH, R.EIGHTH, R.QUARTER, R.SIXTEENTH, R.SIXTEENTH, R.QUARTER, R.EIGHTH],
    [R.EIGHTH, R.SIXTEENTH, R.SIXTEENTH, R.EIGHTH, R.QUARTER, R.EIGHTH],
    [R.EIGHTH, R.EIGHTH, R.EIGHTH, R.EIGHTH, R.EIGHTH, R.EIGHTH, R.SIXTEENTH, R.SIXTEENTH, R.EIGHTH],
    [R.EIGHTH, R.QUARTER_DOTTED, R.SIXTEENTH, R.SIXTEENTH, R.EIGHTH],
    [R.EIGHTH_TRIPLET],
    [R.QUARTER, R.EIGHTH, R.QUARTER_DOTTED, R.EIGHTH, R.EIGHTH],
    [R.SIXTEENTH],
    [R.SIXTEENTH, R.SIXTEENTH, R.SIXTEENTH, R.SIXTEENTH, R.EIGHTH, R.QUARTER_DOTTED, R.QUARTER],
    [R.QUARTER_DOTTED, R.EIGHTH],
    [R.QUARTER_DOTTED, R.QUARTER_DOTTED, R.EIGHTH, R.EIGHTH],
    [R.EIGHTH, R.QUARTER, R.EIGHTH, R.QUARTER_TRIPLET, R.QUARTER_TRIPLET, R.QUARTER_TRIPLET]
]

NOTE_PATTERNS: list[list[Note | Break]] = [
    [N(1), N(2), Break(), N(2)],
    [N(1), N(1), Break(), N(2)],
    [N(1), N(1), N(3), N(2)],
    [N(2), N(2), Break(), N(3)],
    [B(), N(1), B(), N(1)],
    [B(), N(1), B(), N(2), B(), N(1), N(2), N(1), N(2)],
    [N(4), N(2), B(), N(5), N(2), N(3)],
    [N(2), N(1), N(1), N(1), N(1), N(4), N(3), N(3), N(3)],
    [N(6), N(3), N(3), N(3), N(3), B(), B(), N(4), N(3)],
    [N(5), B(), N(4), B(), N(3), B(), N(4)]
]


def build_patterns():
    """Builder function for PATTERNS.
    Iterate over Note & Rhythm Pattern lists and combine each entry in each one into a new pattern.
    In case Note/Rhythm Pattern don't have the same length, loop the shorter list until it reaches longer list's length."""

    def _fill_pattern(pattern: list, deficit: int):
        filled_pattern = copy.deepcopy(pattern)
        for i in range(deficit):
            filled_pattern.append(copy.deepcopy(filled_pattern[i % len(pattern)]))
        return filled_pattern

    def _add_pattern(_np: list[Note | Break], _rp: list[NoteLength]):
        _np = copy.deepcopy(_np)
        _rp = copy.deepcopy(_rp)
        for note, rhythm in zip(_np, _rp):
            note.length = rhythm.value
        patterns.append([note for note in _np])

    patterns = []
    for rp in RHYTHM_PATTERNS:
        for np in NOTE_PATTERNS:
            len_rp = len(rp)
            len_np = len(np)
            if len_rp == len_np:
                _add_pattern(_np=np, _rp=rp)
            elif len_rp > len_np:
                notes_deficit = len_rp - len_np
                filled_notes_pattern = _fill_pattern(pattern=np, deficit=notes_deficit)
                _add_pattern(_np=filled_notes_pattern, _rp=rp)
            elif len_rp < len_np:
                rhythms_deficit = len_np - len_rp
                filled_rhythm_pattern = _fill_pattern(pattern=rp, deficit=rhythms_deficit)
                _add_pattern(_np=np, _rp=filled_rhythm_pattern)
            else:
                raise ValueError("Unexpected scenario")
    return patterns


PATTERNS = build_patterns()


def detect_duplicate_patterns():
    """Detect duplicate patterns to ensure PATTERNS list has no duplicates.
    Fail if duplicate patterns are detected"""

    def pattern_to_value(pattern):
        ret = ""
        for item in pattern:
            if isinstance(item, Note):
                ret += (str(item))
            elif isinstance(item, Break):
                ret += (str(item))
            else:
                raise ValueError(f"Unexpected value: {item}")
        return ret

    patterns_as_values = [pattern_to_value(pattern) for pattern in PATTERNS]
    duplicates = [item for item, count in Counter(patterns_as_values).items() if count > 1]
    duplicate_indexes = []
    for d_value in duplicates:
        duplicate_indexes.append([i for i, val in enumerate(patterns_as_values) if val == d_value])
    if len(duplicates) > 0:
        raise ValueError(f"Found duplicates:\n{duplicates}\n"
                         f"{duplicate_indexes=}")


class ArpDirection(ABC):
    def __init__(self, name: str):
        self.name: str = name

    @abstractmethod
    def transform_pattern(self, pattern: list[Note | Break]):
        pass


class DirUp(ArpDirection):
    def __init__(self):
        super().__init__(name='Up')

    def transform_pattern(self, pattern: list[Note | Break]):
        return pattern


class DirDown(ArpDirection):
    def __init__(self):
        super().__init__(name='Down')

    def transform_pattern(self, pattern: list[Note | Break]):
        return list(reversed(pattern))


class DirUpPlusDown(ArpDirection):
    def __init__(self):
        super().__init__(name='Up+Down')

    def transform_pattern(self, pattern: list[Note | Break]):
        down_part = list(reversed(copy.deepcopy(pattern)))
        return pattern + down_part


class DirUpDown(ArpDirection):
    def __init__(self):
        super().__init__(name='Up|Down')

    def transform_pattern(self, pattern: list[Note | Break]):
        down_part = list(reversed(copy.deepcopy(pattern)))
        down_part.pop(0)
        down_part.pop(-1)
        return pattern + down_part


class DirDownPlusUp(ArpDirection):
    def __init__(self):
        super().__init__(name='Down+Up')

    def transform_pattern(self, pattern: list[Note | Break]):
        down_part = list(reversed(copy.deepcopy(pattern)))
        return down_part + pattern


class DirDownUp(ArpDirection):
    def __init__(self):
        super().__init__(name='Down|Up')

    def transform_pattern(self, pattern: list[Note | Break]):
        down_part = list(reversed(copy.deepcopy(pattern)))
        up_part = copy.deepcopy(pattern)
        up_part.pop(0)
        up_part.pop(-1)
        return down_part + up_part


class DirRandom(ArpDirection):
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
    def list_values(self):
        return [value.name for value in asdict(self).values()]

    def transform_pattern_by_direction(self, direction_index: int, pattern: list[Note | Break]):
        direction_list: list[ArpDirection] = [value for value in asdict(self).values()]
        direction_obj = direction_list[direction_index]
        print(f"{direction_obj=}")
        ret_pattern = direction_obj.transform_pattern(pattern=pattern)
        print(f"returning:\n{pattern=}\n{ret_pattern=}")
        return ret_pattern


class ArpVoice(vfx.Voice):
    def __init__(self, incoming_voice: vfx.Voice):
        self.parent_voice = incoming_voice
        self.copyFrom(self.parent_voice)


class ArpWorker:
    def __init__(self, incoming_voice: vfx.Voice):
        self.parent_voice: vfx.Voice = incoming_voice
        self.time_count: int = 0
        self.is_pattern_enabled: bool = vfx.context.form.getInputValue(Interface.ENABLE_PATTERN)
        self.pattern_index = vfx.context.form.getInputValue(Interface.PATTERN)
        self.arp_direction = vfx.context.form.getInputValue(Interface.ARP_DIRECTION)
        self.interface_steps: int | None = None
        self.steps: int | None = None
        self.rate: float | None = None
        self.step_length: int | None = None
        self.current_voice: Note | Break | None = None
        self.step_index: int = 0
        self.pattern: list[Note | Break] = self._generate_pattern()
        self.play_step()

    @property
    def bar_length(self):
        return vfx.context.PPQ * 4

    @property
    def interval(self):
        return vfx.context.form.getInputValue(Interface.INTERVAL)

    def _generate_pattern(self) -> list[Note | Break]:
        print(f"Inside _generate_pattern with class {self}")
        """Generate Arp pattern, for both Pattern mode & Arpeggiator mode."""
        self.is_pattern_enabled = vfx.context.form.getInputValue(Interface.ENABLE_PATTERN)
        if self.is_pattern_enabled:
            # Built-in Pattern Generation
            self.rate = PATTERN_TIME_MULTIPLIERS_VALUES[int(vfx.context.form.getInputValue(Interface.PATTERN_SPEED))]
            self.pattern_index = vfx.context.form.getInputValue(Interface.PATTERN)
            pattern = copy.deepcopy(PATTERNS[self.pattern_index])
            for item in pattern:
                item.length_ppq = self._calc_note_length(multiplier=(item.length / self.rate))
        else:
            # Arpeggiator Pattern Generation
            self.rate = R.list_values[int(vfx.context.form.getInputValue(Interface.RATE))]
            self.interface_steps = vfx.context.form.getInputValue(Interface.STEPS)
            pattern = []
            for step in range(self.interface_steps):
                n = Note(index=step)
                n.length = self.rate
                n.length_ppq = self._calc_note_length(multiplier=self.rate)
                pattern.append(n)

        self.arp_direction = vfx.context.form.getInputValue(Interface.ARP_DIRECTION)
        direction_modified_pattern = ArpDirections().transform_pattern_by_direction(direction_index=self.arp_direction,
                                                                                    pattern=pattern)
        self.steps = len(direction_modified_pattern)
        return direction_modified_pattern

    def _calc_note_length(self, multiplier: float):
        return max(1, int(self.bar_length * multiplier))

    def _is_pattern_switch(self) -> bool:
        """Detect whether VFX Script params switched mid-note to allow smooth updating of Arp.
        Returns:
            bool: Whether pattern switch was detected
        """
        new_is_pattern_enabled = vfx.context.form.getInputValue(Interface.ENABLE_PATTERN)
        new_arp_direction = vfx.context.form.getInputValue(Interface.ARP_DIRECTION)
        if self.arp_direction != new_arp_direction:
            return True
        if self.is_pattern_enabled != new_is_pattern_enabled:
            # Pattern checkbox switched state
            return True
        else:
            if self.is_pattern_enabled:
                # In case pattern is enabled, check pattern speed and pattern index for changes.
                new_pattern_speed = PATTERN_TIME_MULTIPLIERS_VALUES[
                    int(vfx.context.form.getInputValue(Interface.PATTERN_SPEED))]
                new_pattern_index = vfx.context.form.getInputValue(Interface.PATTERN)
                if new_pattern_speed != self.rate or new_pattern_index != self.pattern_index:
                    # Pattern speed or index switched state
                    return True
            else:
                # Only check Arpeggiator mode rate & steps if Pattern is disabled
                new_rate = R.list_values[int(vfx.context.form.getInputValue(Interface.RATE))]
                new_steps = vfx.context.form.getInputValue(Interface.STEPS)
                if new_rate != self.rate or new_steps != self.interface_steps:
                    # Arepggiator Rate or Steps switched state
                    return True
        return False

    def _on_pattern_switch(self):
        """Checks whether pattern switch was detected.
        when pattern switch detected, regenerate pattern again and resolve step_index based on new pattern.
        """
        if self._is_pattern_switch():
            self.pattern = self._generate_pattern()
            self.step_index = self.step_index % self.steps

    def play_step(self):
        """Update current step with new step & play that step.
        Reset count for next step sequencing."""
        pattern_item = self.pattern[self.step_index]
        if isinstance(pattern_item, Note):
            v = ArpVoice(self.parent_voice)
            v.note += pattern_item.index * self.interval
            v.length = pattern_item.length_ppq
            pattern_item.vfx_voice = v
            self.current_voice = pattern_item
            v.trigger()
        elif isinstance(pattern_item, Break):
            self.current_voice = pattern_item
        else:
            raise ValueError(f"Unknown note type: {pattern_item}")
        self.time_count = 0

    def update(self):
        """Call this function inside onTick to check whether time to play next note in pattern has arrived.
        Increment time_count for next step sequencing."""
        # self.step_length = self.pattern[self.step_index].length_ppq
        self.step_length = self.current_voice.length_ppq
        if self.time_count / self.step_length >= 1 and self.time_count % self.step_length >= 0:
            self._on_pattern_switch()
            if isinstance(self.current_voice, Note):
                self.current_voice.release()
            self.step_index = (self.step_index + 1) % self.steps
            self.play_step()
        self.time_count += 1


active_arps: list[ArpWorker] = []


def onTriggerVoice(incomingVoice):
    # Init the new voice immediately with incomingVoice ensures no race condition between incoming voices
    active_arps.append(ArpWorker(incoming_voice=incomingVoice))


def onTick():
    for arp in active_arps:
        arp.update()


def onReleaseVoice(incomingVoice):
    for v in vfx.context.voices:
        if isinstance(v, ArpVoice):
            if v.parent_voice == incomingVoice:
                v.release()
    for arp in active_arps[:]:
        if arp.parent_voice == incomingVoice:
            active_arps.remove(arp)


def patterns_to_combobox():
    r_val = []
    note_patterns_length = len(NOTE_PATTERNS)
    i = 0
    for pattern in PATTERNS:
        str_repr = "R" + str(int(i / note_patterns_length) + 1) + "."
        str_repr += str(PATTERNS.index(pattern) % note_patterns_length + 1) + ": "
        str_repr += ", ".join([str(item) for item in pattern])
        r_val.append(str_repr)
        i += 1
    return r_val


def createDialog():
    detect_duplicate_patterns()
    form = vfx.ScriptDialog("Sharpend's Arpeggiator", script_text)
    form.addInputKnobInt(Interface.STEPS, 1, 1, 9, hint='Arp Steps')
    form.addInputKnobInt(Interface.INTERVAL, 1, -12, 12, hint='Arp Interval')
    form.addInputCombo(Interface.RATE, R.list_interface, 7, hint='Rate')
    form.addInputCombo(Interface.PATTERN, patterns_to_combobox(), 0, hint='Pattern')
    form.addInputCheckbox(Interface.ENABLE_PATTERN, 0, hint='Enable Pattern Arpeggio')
    form.addInputCombo(Interface.PATTERN_SPEED, PATTERN_TIME_MULTIPLIERS_INTERFACE, 3, hint='Pattern Speed')
    form.addInputCombo(Interface.ARP_DIRECTION, ArpDirections().list_values, 0, hint='Arp Direction')
    return form
