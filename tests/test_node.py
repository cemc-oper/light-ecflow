"""Tests for light_ecflow node classes."""
import pytest

from light_ecflow import (
    Clock,
    DState,
    DefStatus,
    Edit,
    Event,
    Family,
    InLimit,
    Limit,
    Meter,
    PartTrigger,
    RepeatDate,
    RepeatDay,
    Suite,
    Task,
    Time,
    Trigger,
)


def test_suite_family_task_hierarchy():
    suite = Suite("s1")
    family = suite.add_family(Family("f1"))
    task = family.add_task(Task("t1"))

    assert suite.name() == "s1"
    assert family.name() == "f1"
    assert task.name() == "t1"

    assert suite.nodes == [family]
    assert family.nodes == [task]
    assert task.parent is family
    assert family.parent is suite


def test_paths():
    suite = Suite("s1")
    family = suite.add_family(Family("f1"))
    task = family.add_task(Task("t1"))

    assert suite.get_abs_node_path() == "/s1"
    assert family.get_abs_node_path() == "/s1/f1"
    assert task.get_abs_node_path() == "/s1/f1/t1"


def test_task_cannot_contain_children():
    task = Task("t1")
    with pytest.raises(TypeError):
        task.add_family(Family("f2"))
    with pytest.raises(TypeError):
        task.add_task(Task("t2"))


def test_suite_cannot_contain_suite():
    suite = Suite("s1")
    with pytest.raises(TypeError):
        suite.add_family(Suite("s2"))


def test_method_api():
    task = (
        Task("t1")
        .add_variable("VAR", "value")
        .add_trigger("t0 == complete")
        .add_complete("t0:b")
        .add_event("ready")
        .add_meter("progress", 0, 100)
        .add_limit("lim", 5)
        .add_inlimit("lim", 2)
        .add_repeat(RepeatDate("YMD", 20240101, 20240105))
        .add_time("06:00")
        .add_defstatus(DState.complete)
    )

    assert task._variables == {"VAR": "value"}
    assert task._trigger == "t0 == complete"
    assert [c.expression for c in task._completes] == ["t0:b"]
    assert [e.name for e in task._events] == ["ready"]
    assert [(m.name, m.min_value, m.max_value) for m in task._meters] == [("progress", 0, 100)]
    assert [(l.name, l.value) for l in task._limits] == [("lim", 5)]
    assert [(i.name, i.tokens) for i in task._inlimits] == [("lim", 2)]
    assert len(task._repeats) == 1
    assert [t.time_str for t in task._times] == ["06:00"]
    assert task._defstatus == DState.complete


def test_only_one_trigger_allowed():
    task = Task("t1")
    task.add_trigger("t0 == complete")
    with pytest.raises(ValueError):
        task.add_trigger("t1 == complete")


def test_add_part_trigger():
    task = Task("t2")
    task.add_trigger("t1 == complete or t4 == complete")
    task.add_part_trigger("t5 == active", True)
    task.add_part_trigger("t7 == active", False)
    assert task._trigger == "t1 == complete or t4 == complete and t5 == active or t7 == active"


def test_variable_dict_overload():
    task = Task("t1")
    task.add_variable({"A": "1", "B": 2, "C": True})
    assert task._variables == {"A": "1", "B": "2", "C": "1"}


def test_constructor_style_children():
    suite = Suite(
        "s1",
        Clock(True),
        RepeatDay(1),
        DState.queued,
        Edit(ECF_HOME="/home"),
        Family(
            "f1",
            Edit(SLEEP=20),
            Task("t1"),
            Task("t2", Trigger("t1 == complete")),
            Task("t3", Event("e1"), Meter("m1", 0, 10)),
            Task("t4", Limit("l1", 3), InLimit("l1", 2), Time("12:00")),
            Task("t5", RepeatDate("YMD", 20240101, 20240105), DefStatus(DState.complete)),
        ),
    )

    assert suite._clock is not None
    assert suite._defstatus == DState.queued
    assert len(suite.nodes) == 1
    family = suite.nodes[0]
    assert family.name() == "f1"
    assert len(family.nodes) == 5


def test_iadd_api():
    task = Task("t1")
    task += Edit(VAR="value")
    task += [Trigger("t0 == complete"), Event("ready")]
    assert task._variables == {"VAR": "value"}
    assert task._trigger == "t0 == complete"
    assert [e.name for e in task._events] == ["ready"]


def test_part_trigger_constructor_style():
    task = Task("t1", Trigger("t0 == complete"), PartTrigger("t2 == active"))
    assert task._trigger == "t0 == complete and t2 == active"
