import json
import os
import subprocess
import sys

import pytest

from a_puzzle_a_day import __version__, solve
from a_puzzle_a_day.cli import format_solution, main
from a_puzzle_a_day.render import solution_grid
from a_puzzle_a_day.storage import load_results, puzzle_id, save_results


def test_solution_grid_marks_targets_with_zero():
    solution = solve(1, 1, 1, first_only=True)[0]
    grid = solution_grid(solution)
    assert sorted(int(c) for c in (grid.reshape(-1) == 0).nonzero()[0]) == [0, 12, 45]
    assert set(grid.reshape(-1)) == set(range(10))


def test_save_and_load_round_trip(tmp_path):
    solutions = solve(11, 28, 7)[:2]
    pid = puzzle_id(11, 28, 7)
    json_path = save_results(pid, solutions, str(tmp_path))

    with open(json_path, encoding="utf-8") as fp:
        data = json.load(fp)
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
    argv = ["--date", "2026-09-09", "--weekday", "2", "--all", "--no-images"]
    assert main([*argv, "--output", str(tmp_path)]) == 0
    assert len(load_results(os.path.join(str(tmp_path), "9-9-2.json"))) == 57


def test_cli_default_output_is_relative_to_cwd(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert main(["--date", "2026-10-10", "--no-images"]) == 0
    assert os.listdir(tmp_path / "result") == ["10-10-6.json"]


def test_cli_version(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--version"], prog="a-puzzle-a-day")
    assert exc.value.code == 0
    assert capsys.readouterr().out.strip() == f"a-puzzle-a-day {__version__}"


def test_cli_rejects_invalid_date(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--date", "2026-02-30"])
    assert exc.value.code == 2
    assert "invalid date" in capsys.readouterr().err


@pytest.mark.skipif(sys.platform == "win32", reason="relies on POSIX pipe semantics")
@pytest.mark.parametrize("unbuffered", [False, True])
def test_cli_exits_quietly_when_stdout_is_closed(unbuffered):
    env = {k: v for k, v in os.environ.items() if k != "PYTHONUNBUFFERED"}
    if unbuffered:
        env["PYTHONUNBUFFERED"] = "1"
    command = [sys.executable, "-m", "a_puzzle_a_day", "--date", "2026-10-10", "--no-save"]
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    process.stdout.close()  # like ``| head`` exiting before the solver prints anything
    _, stderr = process.communicate(timeout=60)
    assert (process.returncode, stderr) == (1, b"")
