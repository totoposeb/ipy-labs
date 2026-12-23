# ipy-labs

Labs for 732A70 Introduction to Python (Linköping University).

## Contents

- `lab1/`: Lab 1 notebook, data and self-check tests
- `lab2/`: Lab 2 instructions and data
- `lectures/`: lecture notebooks and slides

## Setup

Requires Python 3.12. With Poetry:

```
poetry install
```

Or with pip:

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Tests

```
cd lab1
poetry run pytest
```

Without Poetry, run `pytest` with the virtual environment active.
