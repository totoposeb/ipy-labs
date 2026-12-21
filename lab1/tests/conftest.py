from __future__ import annotations

import contextlib
import json
import os
import sys
import warnings
from pathlib import Path

import pytest

LAB_DIR = Path(__file__).resolve().parent.parent


def find_notebook() -> Path:
    """The student's Lab 1 notebook, whatever they happened to name it."""
    candidates = sorted(
        path for path in LAB_DIR.glob("*.ipynb") if ".ipynb_checkpoints" not in path.parts
    )
    if not candidates:
        pytest.exit(f"No .ipynb found in {LAB_DIR}. Run pytest from your Lab 1 folder.")
    if len(candidates) > 1:
        preferred = [p for p in candidates if "lab1" in p.name.lower()]
        if len(preferred) == 1:
            return preferred[0]
        pytest.exit(
            "More than one notebook here, so I do not know which is your lab:\n  "
            + "\n  ".join(p.name for p in candidates)
        )
    return candidates[0]


class ScriptedInput:
    """Stands in for input() so section 7's pi_simulation can be tested."""

    def __init__(self):
        self.queue: list[str] = []
        self.prompts: list[str] = []

    def __call__(self, prompt: str = "") -> str:
        self.prompts.append(prompt)
        return self.queue.pop(0) if self.queue else "q"

    def script(self, *answers: str) -> None:
        self.queue = list(answers)
        self.prompts = []


@pytest.fixture(scope="session")
def notebook_input() -> ScriptedInput:
    return _run_notebook()[1]


@pytest.fixture(scope="session")
def lab(notebook_input) -> dict:
    """The namespace the notebook produced: every name it managed to define."""
    return _run_notebook()[0]


_cache: tuple[dict, ScriptedInput] | None = None


def _run_notebook() -> tuple[dict, ScriptedInput]:
    global _cache
    if _cache is not None:
        return _cache

    path = find_notebook()
    notebook = json.loads(path.read_text(encoding="utf-8"))

    fake_input = ScriptedInput()
    namespace: dict = {
        "__name__": "__lab1__",
        "__file__": str(path),
        # Shadows the builtin for any code the notebook runs, so nothing blocks.
        "input": fake_input,
    }

    previous = Path.cwd()
    os.chdir(LAB_DIR)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            for index, cell in enumerate(notebook["cells"]):
                if cell.get("cell_type") != "code":
                    continue
                source = cell["source"]
                source = source if isinstance(source, str) else "".join(source)
                if not source.strip():
                    continue
                # An unfinished stub raising is normal; see the module docstring.
                with contextlib.suppress(Exception):
                    exec(compile(source, f"<cell {index}>", "exec"), namespace)
    finally:
        os.chdir(previous)

    _cache = (namespace, fake_input)
    return _cache


def need(namespace: dict, name: str):
    """Return namespace[name], or skip the test with a message that helps."""
    value = namespace.get(name)
    if value is None:
        pytest.skip(f"`{name}` is not defined yet -- nothing to check")
    return value


def pytest_report_header(config):
    return f"Lab 1 notebook: {find_notebook().name}"


sys.modules[__name__].need = need
