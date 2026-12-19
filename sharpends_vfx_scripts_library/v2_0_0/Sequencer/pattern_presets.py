from .note_rhythm_models import R, N, B, Break, Note
from sharpends_vfx_scripts_library.v2_0_0.common.note_lengths import NoteLength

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
