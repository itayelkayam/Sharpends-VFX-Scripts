from dataclasses import dataclass, field, asdict


@dataclass
class NoteLength:
    name: str
    value: float

    def __str__(self):
        return self.name

    def __repr__(self):
        return self.name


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
