"""
light-ecflow: a pure-Python, lightweight replacement for the ecflow Python API.

The package exposes the small subset of ``ecflow`` classes needed to build and
write ecFlow ``.def`` definition files, without requiring the C++ ``ecflow``
package.
"""

try:
    from ._version import version as __version__
except ImportError:  # pragma: no cover
    __version__ = "unknown"

from .attributes import (
    Clock,
    Complete,
    DState,
    DefStatus,
    Edit,
    Event,
    InLimit,
    Limit,
    Meter,
    PartTrigger,
    RepeatDate,
    RepeatDay,
    Time,
    Trigger,
)
from .defs import Defs
from .node import Family, Node, Suite, Task

__all__ = [
    "__version__",
    "Clock",
    "Complete",
    "DState",
    "DefStatus",
    "Defs",
    "Edit",
    "Event",
    "Family",
    "InLimit",
    "Limit",
    "Meter",
    "Node",
    "PartTrigger",
    "RepeatDate",
    "RepeatDay",
    "Suite",
    "Task",
    "Time",
    "Trigger",
]
