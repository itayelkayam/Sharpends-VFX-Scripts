import flvfx as vfx
from dataclasses import dataclass
import copy

from sharpends_vfx_scripts_library.v2_0_0.Sequencer.pattern_presets import RHYTHM_PATTERNS, NOTE_PATTERNS
from sharpends_vfx_scripts_library.v2_0_0.Sequencer.note_rhythm_models import R, Note, Break, \
    PATTERN_TIME_MULTIPLIERS_INTERFACE, PATTERN_TIME_MULTIPLIERS_VALUES
from sharpends_vfx_scripts_library.v2_0_0.Sequencer.utilities import combine_notes_and_rhythm_into_pattern, \
    patterns_list_to_combobox
from sharpends_vfx_scripts_library.v2_0_0.Sequencer.validate_patterns_are_unique import detect_duplicate_patterns
from sharpends_vfx_scripts_library.v2_0_0.Sequencer.arp_directions import ArpDirections
from sharpends_vfx_scripts_library.v2_0_0.common.common_utils import get_group_controller


@dataclass(frozen=True)
class GeneralGroup:
    NAME: str = "General"
    INTERVAL: str = "Interval"
    ARP_DIRECTION: str = "Arp Direction"
    ENABLE_PATTERN: str = "Enable Pattern"


@dataclass(frozen=True)
class StepsGroup:
    NAME: str = "Steps Mode"
    STEPS: str = "Steps"
    RATE: str = "Rate"


@dataclass(frozen=True)
class PatternGroup:
    NAME: str = "Pattern Mode"
    NOTE_PATTERN: str = "Note Pattern"
    RHYTHM_PATTERN: str = "Rhythm Pattern"
    PATTERN_SPEED: str = "Pattern Speed"


@dataclass(frozen=True)
class Groups:
    GENERAL: GeneralGroup = GeneralGroup()
    STEPS: StepsGroup = StepsGroup()
    PATTERN: PatternGroup = PatternGroup()


@dataclass(frozen=True)
class Interface:
    GROUPS: Groups = Groups()


script_text = f"""Sharpend's Sequencer v2.0.0
A simple Sequence Generator for single notes.
-----------{GeneralGroup.NAME}-----------
{GeneralGroup.INTERVAL}: Interval between steps.
{GeneralGroup.ARP_DIRECTION}: Playing direction of the sequence.
{GeneralGroup.ENABLE_PATTERN}: ON/OFF - Pattern/Steps Mode.
-----------{StepsGroup.NAME}-----------
{StepsGroup.STEPS}: Amount of steps the sequencer will generate before repeating.
{StepsGroup.RATE}: Note Length for each step in the sequence.
-----------{PatternGroup.NAME}-----------
{PatternGroup.NOTE_PATTERN}: Select the note pattern, which is a sequence of notes played in loop.
{PatternGroup.RHYTHM_PATTERN}: Select the rhythm pattern, which is a sequence of rhythms played in loop.
{PatternGroup.PATTERN_SPEED}: Speed Multiplier of Pattern playing.

"""


class SequencedVoice(vfx.Voice):
    def __init__(self, incoming_voice: vfx.Voice):
        self.parent_voice = incoming_voice
        self.copyFrom(self.parent_voice)


class SequencerWorker:
    def __init__(self, incoming_voice: vfx.Voice):
        self.parent_voice: vfx.Voice = incoming_voice
        self.time_count: int = 0
        self.is_pattern_enabled: bool = get_group_controller(GeneralGroup, GeneralGroup.ENABLE_PATTERN)
        self.note_pattern_index = get_group_controller(PatternGroup, PatternGroup.NOTE_PATTERN)
        self.rhythm_pattern_index = get_group_controller(PatternGroup, PatternGroup.RHYTHM_PATTERN)
        self.arp_direction = get_group_controller(GeneralGroup, GeneralGroup.ARP_DIRECTION)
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
        return get_group_controller(GeneralGroup, GeneralGroup.INTERVAL)

    def _generate_pattern(self) -> list[Note | Break]:
        self.is_pattern_enabled = get_group_controller(GeneralGroup, GeneralGroup.ENABLE_PATTERN)
        if self.is_pattern_enabled:
            pattern = self._generate_in_pattern_mode()
        else:
            pattern = self._generate_in_steps_mode()

        self.arp_direction = get_group_controller(GeneralGroup, GeneralGroup.ARP_DIRECTION)
        direction_modified_pattern = ArpDirections().transform_pattern_by_direction(direction_index=self.arp_direction,
                                                                                    pattern=pattern)
        self.steps = len(direction_modified_pattern)
        return direction_modified_pattern

    def _calc_note_length(self, multiplier: float):
        return max(1, int(self.bar_length * multiplier))

    def _generate_in_pattern_mode(self) -> list[Note | Break]:
        """Built-in Pattern Generation"""
        self.rate = PATTERN_TIME_MULTIPLIERS_VALUES[
            int(get_group_controller(PatternGroup, PatternGroup.PATTERN_SPEED))]
        self.note_pattern_index = get_group_controller(PatternGroup, PatternGroup.NOTE_PATTERN)
        self.rhythm_pattern_index = get_group_controller(PatternGroup, PatternGroup.RHYTHM_PATTERN)
        pattern = copy.deepcopy(combine_notes_and_rhythm_into_pattern(
            np=NOTE_PATTERNS[self.note_pattern_index],
            rp=RHYTHM_PATTERNS[self.rhythm_pattern_index]
        ))
        for item in pattern:
            item.length_ppq = self._calc_note_length(multiplier=(item.length / self.rate))
        return pattern

    def _generate_in_steps_mode(self) -> list[Note | Break]:
        """Steps Pattern Generation"""
        self.rate = R.list_values[int(get_group_controller(StepsGroup, StepsGroup.RATE))]
        self.interface_steps = get_group_controller(StepsGroup, StepsGroup.STEPS)
        pattern = []
        for step in range(self.interface_steps):
            n = Note(index=step)
            n.length = self.rate
            n.length_ppq = self._calc_note_length(multiplier=self.rate)
            pattern.append(n)
        return pattern

    def _is_pattern_switch(self) -> bool:
        """Detect whether VFX Script params switched mid-note to allow smooth updating of pattern.
        Returns:
            bool: Whether pattern switch was detected
        """
        new_is_pattern_enabled = get_group_controller(GeneralGroup, GeneralGroup.ENABLE_PATTERN)
        new_arp_direction = get_group_controller(GeneralGroup, GeneralGroup.ARP_DIRECTION)
        if self.arp_direction != new_arp_direction:
            return True
        if self.is_pattern_enabled != new_is_pattern_enabled:
            # Pattern checkbox switched state
            return True
        else:
            if self.is_pattern_enabled:
                # In case pattern is enabled, check pattern speed and pattern index for changes.
                new_pattern_speed = PATTERN_TIME_MULTIPLIERS_VALUES[
                    int(get_group_controller(PatternGroup, PatternGroup.PATTERN_SPEED))]
                new_note_pattern_index = get_group_controller(PatternGroup, PatternGroup.NOTE_PATTERN)
                new_rhythm_pattern_index = get_group_controller(PatternGroup, PatternGroup.RHYTHM_PATTERN)
                if any([
                    new_pattern_speed != self.rate,
                    new_note_pattern_index != self.note_pattern_index,
                    new_rhythm_pattern_index != self.rhythm_pattern_index
                ]):
                    # Pattern speed or index switched state in Pattern Mode
                    return True
            else:
                # In case pattern is disabled, check Steps mode Rate & Steps
                new_rate = R.list_values[int(get_group_controller(StepsGroup, StepsGroup.RATE))]
                new_steps = get_group_controller(StepsGroup, StepsGroup.STEPS)
                if new_rate != self.rate or new_steps != self.interface_steps:
                    # Rate or Steps switched state in Steps Mode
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
            v = SequencedVoice(self.parent_voice)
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
        self.step_length = self.current_voice.length_ppq
        if self.time_count / self.step_length >= 1 and self.time_count % self.step_length >= 0:
            self._on_pattern_switch()
            if isinstance(self.current_voice, Note):
                self.current_voice.release()
            self.step_index = (self.step_index + 1) % self.steps
            self.play_step()
        self.time_count += 1


active_sequencer: list[SequencerWorker] = []


def onTriggerVoice(incomingVoice):
    # Init the new voice immediately with incomingVoice ensures no race condition between incoming voices
    active_sequencer.append(SequencerWorker(incoming_voice=incomingVoice))


def onTick():
    for seq in active_sequencer:
        seq.update()


def onReleaseVoice(incomingVoice):
    for v in vfx.context.voices:
        if isinstance(v, SequencedVoice):
            if v.parent_voice == incomingVoice:
                v.release()
    for seq in active_sequencer[:]:
        if seq.parent_voice == incomingVoice:
            active_sequencer.remove(seq)


def createDialog():
    detect_duplicate_patterns()
    form = vfx.ScriptDialog("Sharpend's Sequencer", script_text)
    form.addGroup(Interface.GROUPS.GENERAL.NAME)
    form.addInputKnobInt(Interface.GROUPS.GENERAL.INTERVAL, 1, -12, 12, hint='Step Interval')
    form.addInputCombo(Interface.GROUPS.GENERAL.ARP_DIRECTION, ArpDirections().list_interface, 0, hint='Arp Direction')
    form.addInputCheckbox(Interface.GROUPS.GENERAL.ENABLE_PATTERN, 0, hint='Enable Built-in Patterns (Pattern Mode)')
    form.endGroup()

    form.addGroup(Interface.GROUPS.STEPS.NAME)
    form.addInputKnobInt(Interface.GROUPS.STEPS.STEPS, 1, 1, 9, hint='Sequence Steps in Steps Mode')
    form.addInputCombo(Interface.GROUPS.STEPS.RATE, R.list_interface, 7, hint='Sequence Rate in Steps Mode')
    form.endGroup()

    form.addGroup(Interface.GROUPS.PATTERN.NAME)
    form.addInputCombo(Interface.GROUPS.PATTERN.NOTE_PATTERN, patterns_list_to_combobox(NOTE_PATTERNS), 0,
                       hint='Note Pattern')
    form.addInputCombo(Interface.GROUPS.PATTERN.RHYTHM_PATTERN, patterns_list_to_combobox(RHYTHM_PATTERNS), 0,
                       hint='Rhythm Pattern')
    form.addInputCombo(Interface.GROUPS.PATTERN.PATTERN_SPEED, PATTERN_TIME_MULTIPLIERS_INTERFACE, 3,
                       hint='Pattern Speed')
    form.endGroup()
    return form
