"""
test_game.py
    Tests for the state and rules of a game.
    Author: Bryan-Sowanna Ing
"""

import pytest

import high_score
from game import Game

FULL_BOARD = [[2, 4, 2, 4], [4, 2, 4, 2], [2, 4, 2, 4], [4, 2, 4, 2]]


@pytest.fixture(name="game")
def fixture_game():
    """A new game."""
    return Game()


@pytest.fixture(name="only_twos")
def fixture_only_twos(monkeypatch):
    """Make every new tile a 2."""
    monkeypatch.setattr("random.random", lambda: 0.5)


def count_tiles(game):
    """Return the number of tiles on the board."""
    return sum(value != 0 for row in game.board for value in row)


def test_new_game(game):
    """A game starts with two tiles and no points."""
    assert count_tiles(game) == 2
    assert game.score == 0
    assert game.move_count == 0
    assert not game.is_won()
    assert not game.is_lost()


@pytest.mark.parametrize("number, value", [(0, 4), (0.099, 4), (0.1, 2), (0.999, 2)])
def test_new_tile_value(game, monkeypatch, number, value):
    """One new tile out of ten is a 4, the others are a 2."""
    monkeypatch.setattr("random.random", lambda: number)
    row, col = game.add_tile()
    assert game.board[row][col] == value


@pytest.mark.usefixtures("only_twos")
def test_play_adds_a_tile(game):
    """A move that changes the board adds a tile and is counted."""
    game.board = [[0, 0, 0, 2]] + [[0] * 4 for _ in range(3)]
    move = game.play("left")
    assert move.moved
    assert not move.merged_cells
    assert game.board[move.new_cell[0]][move.new_cell[1]] == 2
    assert count_tiles(game) == 2
    assert game.move_count == 1


def test_play_without_change(game):
    """A move that changes nothing adds no tile and is not counted."""
    game.board = [[2, 0, 0, 0]] + [[0] * 4 for _ in range(3)]
    move = game.play("left")
    assert not move.moved
    assert move.new_cell is None
    assert count_tiles(game) == 1
    assert game.move_count == 0


def test_score(game):
    """Each merge scores the value of the tile it creates."""
    game.board = [[2, 2, 4, 4], [8, 0, 0, 8]] + [[0] * 4 for _ in range(2)]
    game.play("left")
    assert game.score == 4 + 8 + 16

    game.board = [[0, 0, 0, 2]] + [[0] * 4 for _ in range(3)]
    game.play("left")  # Without a merge, the score stays the same
    assert game.score == 28

    game.board = [[2, 2, 0, 0]] + [[0] * 4 for _ in range(3)]
    game.play("left")
    assert game.score == 32
    game.restart()
    assert game.score == 0


@pytest.mark.usefixtures("only_twos")
def test_merge_on_full_board(game):
    """A merge on a full board also adds a tile and is counted."""
    game.board = [[2, 2, 4, 8]] + [list(row) for row in FULL_BOARD[1:]]
    move = game.play("left")
    assert move.merged_cells == [(0, 0)]
    assert move.new_cell == (0, 3)
    assert game.board[0] == [4, 4, 8, 2]
    assert game.move_count == 1


def test_loss(game):
    """The game is lost when the board is full and no tiles can merge."""
    game.board = [list(row) for row in FULL_BOARD]
    assert game.is_lost()
    game.board[3][3] = 4
    assert not game.is_lost()
    assert game.board[3] == [4, 2, 4, 4]


@pytest.mark.usefixtures("only_twos")
def test_undo(game):
    """Only the last move can be taken back."""
    assert not game.undo()
    game.board = [[2, 2, 0, 0]] + [[0] * 4 for _ in range(3)]
    game.play("right")
    before = [list(row) for row in game.board]
    game.play("left")
    assert (game.score, game.move_count) == (4, 2)

    assert game.undo()
    assert game.board == before
    assert (game.score, game.move_count) == (4, 1)
    assert not game.undo()


def test_undo_ignores_blocked_moves(game):
    """A move that changes nothing does not replace the one to take back."""
    game.board = [[0, 0, 2, 2]] + [[0] * 4 for _ in range(3)]
    game.play("left")
    game.board = [[4, 2, 0, 0]] + [[0] * 4 for _ in range(3)]
    assert not game.play("left").moved
    assert game.undo()
    assert game.board[0] == [0, 0, 2, 2]
    assert (game.score, game.move_count) == (0, 0)


def test_restart_forgets_the_last_move(game):
    """A move of the previous game cannot be taken back."""
    game.board = [[0, 0, 2, 2]] + [[0] * 4 for _ in range(3)]
    game.play("left")
    game.restart()
    assert not game.undo()


def test_undo_the_win(game):
    """A win that was taken back can be announced again."""
    game.board = [[1024, 1024, 0, 0]] + [[0] * 4 for _ in range(3)]
    game.play("left")
    game.win_announced = True
    game.undo()
    assert not game.is_won() and not game.win_announced

    game.play("left")
    game.win_announced = True
    game.play("right")
    game.undo()
    assert game.is_won() and game.win_announced


def test_larger_tiles_are_new_wins(game):
    """After 2048, each tile that is larger than the others can be announced."""
    for value, new_win in [(512, False), (1024, True), (2048, True)]:
        game.board = [[value, value, 0, 0]] + [[0] * 4 for _ in range(3)]
        game.win_announced = game.is_won()
        game.play("left")
        assert (game.is_won() and not game.win_announced) is new_win

    game.win_announced = True
    game.board = [[4096, 1024, 1024, 0]] + [[0] * 4 for _ in range(3)]
    game.play("left")  # A second 2048 is not
    assert game.win_announced


def test_pause(game, monkeypatch):
    """The pauses do not count in the time of the game."""
    start = game.start_time
    for time, action, expected in [
        (start + 10, game.pause, 10),
        (start + 50, game.pause, 10),  # Already paused
        (start + 60, game.resume, 10),
        (start + 65, game.resume, 15),  # Already resumed
    ]:
        monkeypatch.setattr("time.time", lambda now=time: now)
        action()
        assert game.elapsed_seconds == expected
    game.pause()
    game.restart()
    assert game.paused_at is None and game.elapsed_seconds == 0


def test_elapsed_time(game, monkeypatch):
    """The time is never negative, even if the clock is set back."""
    monkeypatch.setattr("time.time", lambda: game.start_time + 65)
    assert game.elapsed_seconds == 65
    monkeypatch.setattr("time.time", lambda: game.start_time - 65)
    assert game.elapsed_seconds == 0


def test_restart_resets_the_win(game):
    """A win can be announced again after a restart."""
    game.board[0][0] = 2048
    assert game.is_won()
    game.win_announced = True
    game.restart()
    assert not game.win_announced
    assert not game.is_won()


@pytest.mark.parametrize(
    "content, expected",
    [
        (None, 0),
        ("", 0),
        ("abc", 0),
        ("128", 0),
        ("{}", 0),
        ('{"high_score": null}', 0),
        ('{"high_score": 128}', 128),
    ],
)
def test_load_high_score(tmp_path, monkeypatch, content, expected):
    """A missing or invalid file counts as no high score."""
    file = tmp_path / "high_score.json"
    if content is not None:
        file.write_text(content, encoding="utf-8")
    monkeypatch.setattr(high_score, "HIGH_SCORE_FILE", file)
    assert high_score.load() == expected


def test_save_high_score(tmp_path, monkeypatch):
    """A saved high score can be loaded again, even if its folder did not exist."""
    file = tmp_path / "Python-2048" / "high_score.json"
    monkeypatch.setattr(high_score, "HIGH_SCORE_FILE", file)
    high_score.save(256)
    assert high_score.load() == 256
