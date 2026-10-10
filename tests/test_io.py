import json
import os

from puzzle import solve
from puzzle.cli import format_solution, main
from puzzle.render import solution_grid
from puzzle.storage import load_results, puzzle_id, save_results


def test_solution_grid_marks_targets_with_zero():
    solution = solve(1, 1, 1, first_only=True)[0]
    grid = solution_grid(solution)
    assert sorted(int(c) for c in (grid.reshape(-1) == 0).nonzero()[0]) == [0, 12, 45]
    assert set(grid.reshape(-1)) == set(range(10))


def test_save_and_load_round_trip(tmp_path):
    solutions = solve(11, 28, 7)[:2]
    pid = puzzle_id(11, 28, 7)
    json_path = save_results(pid, solutions, str(tmp_path))

    data = json.loads(open(json_path).read())
    assert data["id"] == "11-28-7"
    assert data["count"] == 2
    assert data["png"] == ["./11-28-7-0.png", "./11-28-7-1.png"]
    for png in data["png"]:
        assert os.path.getsize(os.path.join(str(tmp_path), png)) > 0
    assert load_results(json_path) == solutions


def test_save_without_images(tmp_path):
    json_path = save_results("x", solve(1, 1, 1, first_only=True), str(tmp_path), images=False)
    assert os.listdir(str(tmp_path)) == [os.path.basename(json_path)]


def test_format_solution_shows_labels():
    text = format_solution(solve(9, 9, 2, first_only=True)[0])
    assert "[SEP]" in text and "[9]" in text and "[TUE]" in text
    assert len(text.splitlines()) == 9


def test_cli_end_to_end(tmp_path, capsys):
    assert main(["--date", "2026-10-10", "--output", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "OCT 10 SAT" in out
    assert sorted(os.listdir(str(tmp_path))) == ["10-10-6-0.png", "10-10-6.json"]


def test_cli_all_with_weekday_override(tmp_path):
    assert main(["--date", "2026-09-09", "--weekday", "2", "--all", "--no-images",
                 "--output", str(tmp_path)]) == 0
    assert len(load_results(os.path.join(str(tmp_path), "9-9-2.json"))) == 57
