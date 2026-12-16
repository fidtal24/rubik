import pytest

from rubik.core.notation import QUARTER_TURNS, Face, Move, format_moves, parse_moves


@pytest.mark.parametrize("text, face, turns, whole", [
	("F", Face.F, 1, False), ("R'", Face.R, 3, False), ("U2", Face.U, 2, False),
	("L_", Face.L, 1, True), ("D'_", Face.D, 3, True), ("B2_", Face.B, 2, True),
])
def test_parse_and_format_round_trip(text, face, turns, whole):
	move = Move.parse(text)
	assert (move.face, move.turns, move.whole_cube) == (face, turns, whole)
	assert str(move) == text


@pytest.mark.parametrize("bad", ["", "X", "f", "F3", "F''", "F2'", "_", "F'_'", "FF", 7])
def test_invalid_moves_are_rejected(bad):
	with pytest.raises(ValueError):
		Move.parse(bad)


@pytest.mark.parametrize("text, inverse", [("F", "F'"), ("F'", "F"), ("F2", "F2"), ("R_", "R'_")])
def test_inverse(text, inverse):
	assert str(Move.parse(text).inverse()) == inverse


def test_parse_moves_accepts_text_lists_and_moves():
	expected = [Move(Face.R), Move(Face.U, 3), Move(Face.F, 2)]
	assert parse_moves("R U' F2") == expected
	assert parse_moves(["R", "U'", "F2"]) == expected
	assert parse_moves(expected) == expected
	assert format_moves(expected) == "R U' F2"


def test_quarter_turns_are_the_12_basic_moves():
	assert sorted(map(str, QUARTER_TURNS)) == sorted(f + s for f in "FBUDLR" for s in ("", "'"))
