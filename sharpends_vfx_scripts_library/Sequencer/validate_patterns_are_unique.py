from .pattern_presets import NOTE_PATTERNS, RHYTHM_PATTERNS
from .utilities import combine_notes_and_rhythm_into_pattern
from .note_rhythm_models import Note, Break
from collections import Counter



def build_patterns():
    """Builder function for PATTERNS.
    Iterate over Note & Rhythm Pattern lists and combine each entry in each one into a new pattern.
    In case Note/Rhythm Pattern don't have the same length, loop the shorter list until it reaches longer list's length."""
    patterns = []
    for rp in RHYTHM_PATTERNS:
        for np in NOTE_PATTERNS:
            patterns.append(combine_notes_and_rhythm_into_pattern(np=np, rp=rp))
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
    else:
        print("Duplicate Patterns detection passed! No duplicate patterns found in factory presets")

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