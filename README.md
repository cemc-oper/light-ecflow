# light-ecflow

![Maturity-Archived](https://img.shields.io/badge/Maturity-Archived-FE7D37)

> [!IMPORTANT]
> This project has been archived and is no longer maintained.
> It is kept available for historical reference.
> 
> Please use [cemc-oper/takflow](https://github.com/cemc-oper/takflow) instead.

A pure-Python, lightweight replacement for the ecflow Python API used to generate [ecFlow](https://confluence.ecmwf.int/display/ECFLOW/) workflow definition files (`.def`).

The official `ecflow` Python package is a C++ extension that can be difficult to install in some environments. 
`light-ecflow` provides the small subset of the API that is needed to build suites and write `.def` files, with no native dependencies.

## Features

- Pure Python, no C++ compiler or ecflow binary required.
- Familiar API: `Defs`, `Suite`, `Family`, `Task`, `Trigger`, `RepeatDate`, `Clock`, etc.
- Writes ecFlow-compatible `.def` text files.
- Easy to install and extend.

## Installation

Install from source in editable mode:

```bash
git clone <repository-url>
cd light-ecflow
pip install -e .
```

To install the development dependencies as well:

```bash
pip install -e ".[dev]"
```

## Quick Start

```python
from light_ecflow import Defs, Suite, Family, Task, Trigger

defs = Defs(
    Suite("my_suite",
        Family("my_family",
            Task("t1"),
            Task("t2", Trigger("t1 == complete")),
        )
    )
)

defs.save_as_defs("my_suite.def")
```

This produces:

```text
suite my_suite
  family my_family
    task t1
    task t2
      trigger t1 == complete
  endfamily
endsuite
```

## Usage

### Method-style API

```python
from light_ecflow import Suite, Family, Task, RepeatDate

suite = Suite("oper")
family = suite.add_family(Family("main"))
task = family.add_task(Task("forecast"))
task.add_repeat(RepeatDate("YMD", 20240101, 20240131))
task.add_trigger("obs == complete")
```

### Constructor-style API

```python
from light_ecflow import (
    Defs, Suite, Family, Task,
    Edit, Trigger, RepeatDate, Clock, DState,
)

defs = Defs(
    Suite("oper",
        Clock(True),
        DState.queued,
        Edit(ECF_HOME="/path/to/home"),
        Family("main",
            Task("forecast",
                RepeatDate("YMD", 20240101, 20240131),
                Trigger("obs == complete"),
            )
        )
    )
)
```

### Compound triggers

A node can only have one trigger. 
Use `add_part_trigger` to build a compound expression:

```python
task = Task("t2")
task.add_trigger("t1 == complete or t4 == complete")
task.add_part_trigger("t5 == active", True)   # AND
task.add_part_trigger("t7 == active", False)  # OR
```

The resulting trigger expression is:

```text
t1 == complete or t4 == complete and t5 == active or t7 == active
```

## Supported API

### Nodes

- `Defs`
- `Suite`
- `Family`
- `Task`

### Attributes

- `Edit`
- `Trigger`
- `PartTrigger`
- `Complete`
- `DefStatus`
- `Event`
- `Meter`
- `Limit`
- `InLimit`
- `Time`
- `RepeatDate`
- `RepeatDay`
- `Clock`
- `DState`

Only the features needed to generate `.def` files are implemented. 
Advanced ecFlow runtime features such as `cron`, `autocancel`, and `zombie` handling are out of scope.

## Development

Run the test suite with pytest:

```bash
python -m pytest
```

## License

`light-ecflow` is licensed under the Apache License 2.0. 
See [LICENSE](LICENSE) for details.

## Acknowledgments

This project is inspired by the ECMWF [ecFlow](https://confluence.ecmwf.int/display/ECFLOW/) software. 
It is not affiliated with or endorsed by ECMWF.
