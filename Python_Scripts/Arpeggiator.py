import flvfx as vfx
from dataclasses import dataclass, asdict, field
import copy

script_text = """
PLACEHOLDER
"""


@dataclass
class Interface:
    STEPS = "Steps"
    INTERVAL = "Interval"
    RATE = "Rate"
    PATTERN = "Pattern"
    ENABLE_PATTERN = "Enable Pattern"
    PATTERN_SPEED = "Pattern Speed"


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

    @property
    def list_interface(self):
        return [value["name"] for value in asdict(self).values()]

    @property
    def list_values(self):
        return [value["value"] for value in asdict(self).values()]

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
    def __init__(self, index: int, interval: int = 0):
        self.index = index
        self.interval = interval
        self.length = None
        self.length_ppq = None
        self.vfx_voice = None

    def release(self):
        if self.vfx_voice is not None:
            self.vfx_voice.release()
            self.vfx_voice = None
            print(f"Released")

    def __str__(self):
        return f"N{self.index + 1}({R.find_name_by_value(self.length)})"

    def __repr__(self):
        return f"N{self.index + 1}({R.find_name_by_value(self.length)})"


def N(index: int):
    return Note(index=index - 1)


class Break:
    def __init__(self):
        self.length = None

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
    [R.EIGHTH_TRIPLET]
]

NOTE_PATTERNS: list[list[Note | Break]] = [
    [N(1), N(2), Break(), N(2)],
    [N(1), N(1), Break(), N(2)],
    [N(1), N(1), N(3), N(2)],
    [N(2), N(2), Break(), N(3)],
    [B(), N(1), B(), N(1)],
    [B(), N(1), B(), N(2), B(), N(1), N(2), N(1), N(2)],
    [N(4), N(2), B(), N(1), N(2), N(3)]
]


def build_patterns():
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



def detect_repeat_patterns():
    from collections import Counter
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
    print(patterns_as_values)
    duplicates = [item for item, count in Counter(patterns_as_values).items() if count > 1]
    duplicate_indexes = []
    for d_value in duplicates:
        duplicate_indexes.append([i for i, val in enumerate(patterns_as_values) if val == d_value])
    if len(duplicates) > 0:
        raise ValueError(f"Found duplicates:\n{duplicates}\n"
                         f"{duplicate_indexes=}")

detect_repeat_patterns()


class ArpVoice(vfx.Voice):
    def __init__(self, incoming_voice: vfx.Voice):
        self.parent_voice = incoming_voice
        self.copyFrom(self.parent_voice)


class ArpWorker:
    def __init__(self, incoming_voice: vfx.Voice):
        self.parent_voice = incoming_voice
        print(f"at ArpVoice Init: {self.parent_voice=}")
        self.time_count = 0
        self.bar_length = vfx.context.PPQ * 4
        self.interval = vfx.context.form.getInputValue(Interface.INTERVAL)
        self.steps = None
        self.rate = None
        self.step_length = None
        self.current_voice = None
        self.step_index = 0
        self.pattern = self._generate_pattern()
        self.play_step()

    def _generate_pattern(self) -> list[Note | Break]:
        is_pattern_enabled = vfx.context.form.getInputValue(Interface.ENABLE_PATTERN)
        if is_pattern_enabled:
            self.rate = PATTERN_TIME_MULTIPLIERS_VALUES[int(vfx.context.form.getInputValue(Interface.PATTERN_SPEED))]
            pattern_index = vfx.context.form.getInputValue(Interface.PATTERN)
            pattern = copy.deepcopy(PATTERNS[pattern_index])
            self.steps = len(pattern)
            for item in pattern:
                if isinstance(item, Note):
                    item.interval = item.index * self.interval
                item.length_ppq = self._calc_note_length(multiplier=(item.length / self.rate))
            print(pattern)
            return pattern
        else:
            self.rate = R.list_values[int(vfx.context.form.getInputValue(Interface.RATE))]
            self.steps = vfx.context.form.getInputValue(Interface.STEPS)
            pattern = []
            for step in range(self.steps):
                n = Note(index=step + 1, interval=step * self.interval)
                n.length = self.rate
                n.length_ppq = self._calc_note_length(multiplier=self.rate)
                pattern.append(n)
            print(pattern)
            return pattern

    def _calc_note_length(self, multiplier: float):
        return max(1, int(self.bar_length * multiplier))

    def play_step(self):
        pattern_item = self.pattern[self.step_index]
        if isinstance(pattern_item, Note):
            interval = pattern_item.interval
            v = ArpVoice(self.parent_voice)
            v.note += interval
            v.length = pattern_item.length_ppq
            pattern_item.vfx_voice = v
            self.current_voice = pattern_item
            v.trigger()
            print(f"{self.time_count=}, \n{v.length=}")
            print(f"play_step active arps: {active_arps}")
        elif isinstance(pattern_item, Break):
            self.current_voice = pattern_item
        else:
            raise ValueError(f"Unknown note type: {pattern_item}")
        self.time_count = 0

    def update(self):
        self.step_length = self.pattern[self.step_index].length_ppq
        if self.time_count / self.step_length >= 1 and self.time_count % self.step_length >= 0:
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
    form = vfx.ScriptDialog("Sharpend's Arpeggiator", script_text)
    form.addInputKnobInt(Interface.STEPS, 1, 1, 9, hint='Arp Steps')
    form.addInputKnobInt(Interface.INTERVAL, 1, 1, 12, hint='Arp Interval')
    form.addInputCombo(Interface.RATE, R.list_interface, 3, hint='Rate')
    form.addInputCombo(Interface.PATTERN, patterns_to_combobox(), 0, hint='Pattern')
    form.addInputCheckbox(Interface.ENABLE_PATTERN, 0,hint='Enable Pattern Arpeggio')
    form.addInputCombo(Interface.PATTERN_SPEED, PATTERN_TIME_MULTIPLIERS_INTERFACE, 3, hint='Pattern Speed')
    return form
