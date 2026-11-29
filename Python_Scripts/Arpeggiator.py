import flvfx as vfx
from dataclasses import dataclass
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
    PATTERN_RATE = "Pattern Rate"


@dataclass
class TimeDiv:
    key: int
    value: float


class TimeDivisions:
    divisions_dict = {
        "1/32": TimeDiv(key=0, value=1 / 32),
        "1/16": TimeDiv(key=1, value=1 / 16),
        "1/8": TimeDiv(key=2, value=1 / 8),
        "1/4": TimeDiv(key=3, value=1 / 4),
        "1/2": TimeDiv(key=4, value=1 / 2),
        "1 Bar": TimeDiv(key=5, value=1),
        "2 Bars": TimeDiv(key=6, value=2),
        "4 Bars": TimeDiv(key=7, value=4),
    }
    divisions_list_interface = [div for div in divisions_dict.keys()]
    divisions_list = [div for div in divisions_dict.values()]


class Note:
    def __init__(self, index: int, length: float, interval: int = 0):
        self.index = index
        self.length = length
        self.interval = interval
        self.vfx_voice = None

    def release(self):
        if self.vfx_voice is not None:
            self.vfx_voice.release()
            self.vfx_voice = None
            print(f"Released")

    def __str__(self):
        return f"N{self.index + 1} ({self.length})"

    def __repr__(self):
        return f"N{self.index + 1} ({self.length})"


class Break:
    def __init__(self, length: float):
        self.length = length

    def __str__(self):
        return f"Break ({self.length})"

    def __repr__(self):
        return f"Break ({self.length})"


def N1(length: float):
    return Note(index=0, length=length)


def N2(length: float):
    return Note(index=1, length=length)


def N3(length: float):
    return Note(index=2, length=length)


def N4(length: float):
    return Note(index=3, length=length)


PATTERNS = [
    [N1(1 / 8), N2(1 / 8), Break(1 / 8), N2(1 / 8)],
    [N1(1 / 8), N1(1 / 8), Break(1 / 8), N2(1 / 8)],
    [N1(1 / 8), N1(1 / 8), N3(1 / 8), N2(1 / 8)],
    [N2(1 / 8), N2(1 / 8), Break(1 / 8), N3(1 / 8)],
]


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
        self.steps = vfx.context.form.getInputValue(Interface.STEPS)
        self.interval = vfx.context.form.getInputValue(Interface.INTERVAL)
        self.rate = TimeDivisions.divisions_list[int(vfx.context.form.getInputValue(Interface.RATE))].value
        self.pattern_enabled = vfx.context.form.getInputValue(Interface.ENABLE_PATTERN)
        self.pattern_index = vfx.context.form.getInputValue(Interface.PATTERN)
        # self.step_length = max(1, int(self.bar_length * self.rate))
        self.step_length = None
        self.pattern = self._generate_pattern()
        self.current_voice = None
        self.step_index = 0
        self.play_step()

    def _generate_pattern(self) -> list[Note | Break]:
        if self.pattern_enabled:
            pattern_rate = self.rate = TimeDivisions.divisions_list[int(vfx.context.form.getInputValue(Interface.PATTERN_RATE))].value
            pattern = copy.deepcopy(PATTERNS[self.pattern_index])
            self.steps = len(pattern)
            for item in pattern:
                if isinstance(item, Note):
                    item.interval = item.index * self.interval
                item.length = self._calc_note_length(multiplier=(item.length / pattern_rate))
            print(pattern)
            return pattern
        else:
            pattern = []
            for step in range(self.steps):
                pattern.append(Note(index=step + 1, length=self._calc_note_length(multiplier=self.rate),
                                    interval=step * self.interval))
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
            v.length = pattern_item.length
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
        self.step_length = self.pattern[self.step_index].length
        if self.time_count / self.step_length >= 1 and self.time_count % self.step_length >= 0:
            # print(f"{self.step_index=}, {self.step_length=}")
            if isinstance(self.current_voice, Note):
                self.current_voice.release()
            self.step_index = (self.step_index + 1) % self.steps
            self.play_step()
        # if self.parent_voice.
        self.time_count += 1


active_arps: list[ArpWorker] = []


def onTriggerVoice(incomingVoice):
    # Init the new voice immediately with incomingVoice ensures no race condition between incoming voices
    print(f"Note outside voice just played {incomingVoice=}")
    active_arps.append(ArpWorker(incoming_voice=incomingVoice))
    print(f"Appended arp voice to {active_arps=}")


def onTick():
    for arp in active_arps:
        arp.update()


def onReleaseVoice(incomingVoice):
    print(f"Note outside voice {incomingVoice=} was released")
    for v in vfx.context.voices:
        if isinstance(v, ArpVoice):
            if v.parent_voice == incomingVoice:
                v.release()
    for arp in active_arps[:]:
        print(f"at release voice {arp.parent_voice=}, {incomingVoice}")
        if arp.parent_voice == incomingVoice:
            print(f"removing {arp=}")
            active_arps.remove(arp)


def patterns_to_combobox():
    r_val = []
    for pattern in PATTERNS:
        str_repr = str(PATTERNS.index(pattern) + 1) + ": "
        str_repr += ", ".join([str(item) for item in pattern])
        r_val.append(str_repr)
    return r_val


def createDialog():
    form = vfx.ScriptDialog("Sharpend's Arpeggiator", script_text)
    form.addInputKnobInt(Interface.STEPS, 1, 1, 8, hint='Arp Steps')
    form.addInputKnobInt(Interface.INTERVAL, 1, 1, 12, hint='Arp Interval')
    form.addInputCombo(Interface.RATE, TimeDivisions.divisions_list_interface, 2, hint='Rate')
    form.addInputCombo(Interface.PATTERN, patterns_to_combobox(), 0, hint='Pattern')
    form.addInputCheckbox(Interface.ENABLE_PATTERN, 0,
                          hint='Enable Pattern Arpeggio')
    form.addInputCombo(Interface.PATTERN_RATE, TimeDivisions.divisions_list_interface, 2, hint='Pattern Rate')


    return form

