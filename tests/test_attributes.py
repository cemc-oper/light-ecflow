"""Tests for light_ecflow attribute classes."""
import pytest

from light_ecflow.attributes import Clock, DState, RepeatDate, RepeatDay


def test_dstate_values():
    assert DState.complete.value == "complete"
    assert DState.queued.value == "queued"


def test_repeat_date_to_def():
    repeat = RepeatDate("YMD", 20240101, 20240105)
    assert repeat.to_def() == "repeat date YMD 20240101 20240105 1"


def test_repeat_date_with_step():
    repeat = RepeatDate("YMD", 20240101, 20240105, 2)
    assert repeat.to_def() == "repeat date YMD 20240101 20240105 2"


def test_repeat_day_to_def():
    repeat = RepeatDay(1)
    assert repeat.to_def() == "repeat day 1"


def test_clock_hybrid_bool():
    clock = Clock(True)
    assert clock.to_def() == "clock hybrid"


def test_clock_real_bool():
    clock = Clock(False)
    assert clock.to_def() == "clock real"


def test_clock_with_date_time():
    clock = Clock("hybrid", "1.1.2020", "00:00")
    assert clock.to_def() == "clock hybrid 1.1.2020 00:00"


def test_clock_invalid_args():
    with pytest.raises(TypeError):
        Clock(123)
