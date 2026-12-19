from .note_rhythm_models import Note, Break
from sharpends_vfx_scripts_library.v2_0_0.common.note_lengths import NoteLength
import copy


def combine_notes_and_rhythm_into_pattern(np: list[Note | Break], rp: list[NoteLength]):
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
        return [note for note in _np]

    len_rp = len(rp)
    len_np = len(np)
    if len_rp == len_np:
        return _add_pattern(_np=np, _rp=rp)
    elif len_rp > len_np:
        notes_deficit = len_rp - len_np
        filled_notes_pattern = _fill_pattern(pattern=np, deficit=notes_deficit)
        return _add_pattern(_np=filled_notes_pattern, _rp=rp)
    elif len_rp < len_np:
        rhythms_deficit = len_np - len_rp
        filled_rhythm_pattern = _fill_pattern(pattern=rp, deficit=rhythms_deficit)
        return _add_pattern(_np=np, _rp=filled_rhythm_pattern)
    else:
        raise ValueError("Unexpected scenario")


def patterns_list_to_combobox(p_list: list[list[Note | Break]] | list[list[NoteLength]]) -> list[str]:
    r_val = []
    i = 0
    for pattern in p_list:
        str_repr = str(i + 1) + ": "
        str_repr += ", ".join([str(item) for item in pattern])
        r_val.append(str_repr)
        i += 1
    return r_val
