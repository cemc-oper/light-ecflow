"""Tests for light_ecflow Defs serialization."""
import tempfile
from pathlib import Path

from light_ecflow import (
    Clock,
    DState,
    Defs,
    Edit,
    Family,
    RepeatDate,
    RepeatDay,
    Suite,
    Task,
    Trigger,
)


def _lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip() != ""]


def test_simple_suite_text():
    defs = Defs(
        Suite("test",
            Edit(ECF_HOME="/home"),
            Family("f1",
                Edit(SLEEP=20),
                Task("t1"),
                Task("t2", Trigger("t1 == complete")),
            ),
        )
    )

    text = str(defs)
    assert "suite test" in text
    assert "endsuite" in text
    assert "family f1" in text
    assert "endfamily" in text
    assert "task t1" in text
    assert "task t2" in text
    assert "endtask" not in text
    assert "trigger t1 == complete" in text
    assert "edit ECF_HOME '/home'" in text


def test_empty_task_no_endtask():
    """Native ecflow omits ``endtask``; tasks are closed implicitly."""
    defs = Defs(Suite("s1", Task("t1")))
    lines = _lines(str(defs))
    assert "task t1" in lines
    assert "endtask" not in lines
    assert "endsuite" in lines


def test_save_as_defs_writes_file():
    defs = Defs(Suite("s1", Task("t1")))
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "nested" / "s1.def"
        defs.save_as_defs(path)
        assert path.exists()
        content = path.read_text(encoding="utf-8")
        assert "suite s1" in content


def test_complex_suite_text():
    defs = Defs(
        Suite("oper",
            Clock(True),
            RepeatDay(1),
            DState.queued,
            Edit(ECF_HOME="/path with spaces/ecflow", SLEEP=20),
            Family("main",
                Task("forecast",
                    RepeatDate("YMD", 20240101, 20240131),
                    Trigger("obs == complete"),
                ),
                Task("upload",
                    Trigger("forecast == complete"),
                ),
            ),
        )
    )

    text = str(defs)
    assert "clock hybrid" in text
    assert "repeat day 1" in text
    assert "defstatus queued" in text
    assert "edit ECF_HOME '/path with spaces/ecflow'" in text
    assert "edit SLEEP '20'" in text
    assert "repeat date YMD 20240101 20240131 1" in text
    assert "trigger obs == complete" in text
    assert "trigger forecast == complete" in text


def test_variable_quoting():
    defs = Defs(
        Suite("s1",
            Edit(NUM=42, FLAG=True, EMPTY="", WITH_SPACES="hello world", WITH_QUOTE="it's ok"),
            Task("t1"),
        )
    )
    text = str(defs)
    assert "edit NUM '42'" in text
    assert "edit FLAG '1'" in text
    assert "edit EMPTY ''" in text
    assert "edit WITH_SPACES 'hello world'" in text
    assert 'edit WITH_QUOTE "it\'s ok"' in text


def test_indentation_is_two_spaces():
    defs = Defs(Suite("s1", Family("f1", Task("t1"))))
    lines = str(defs).splitlines()
    assert lines[1] == "  family f1"
    assert lines[2] == "    task t1"
