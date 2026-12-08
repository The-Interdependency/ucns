"""Harness for the spec-derived construction checks.

Each ``checks/check_<module>.py`` defines:

* ``MODULE``: the ``ucns`` module under check;
* ``SPEC``: where the declared function comes from (file, lines, author);
* ``check(m)``: raises ``AssertionError`` unless module ``m`` performs the
  declared function through its declared construction;
* ``SUBSTITUTIONS``: named functions that each patch a *fresh copy* of the
  module so that standard technology replaces the declared construction.

A check counts only if it passes on the real module AND fails on every
substitution. Expected values in checks are written as literals derived by hand
from the spec, never recomputed with the module's own formula.

Old archived tests are not used here. Run everything with
``python checks/run_all.py`` from the repository root.
"""
from __future__ import annotations

import importlib.util
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
_counter = 0


def fresh(module: str):
    """Execute ``src/ucns/<module>.py`` as a new, independent module object.

    Sibling imports resolve to other fresh copies through the ``ucns``
    namespace package rooted at ``src/`` (no package ``__init__`` is executed
    unless it has been restored).
    """
    global _counter
    _counter += 1
    if str(SRC) not in sys.path:
        sys.path.insert(0, str(SRC))
    path = SRC / "ucns" / f"{module}.py"
    if not path.is_file():
        raise FileNotFoundError(f"{path} is not restored")
    name = f"ucns.{module}"
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    previous = sys.modules.get(name)
    sys.modules[name] = mod  # dataclasses resolve their module during exec
    try:
        spec.loader.exec_module(mod)
    finally:
        if previous is not None:
            sys.modules[name] = previous
        else:
            sys.modules.pop(name, None)
    return mod


def run(check_module) -> bool:
    """Return True when the real module passes and every substitution fails."""
    name = check_module.MODULE
    ok = True
    try:
        check_module.check(fresh(name))
        print(f"PASS  {name}: declared construction performs declared function")
    except Exception:  # noqa: BLE001 - report every failure mode
        ok = False
        print(f"FAIL  {name}: real module does not satisfy its spec check")
        traceback.print_exc()
    for label, patch in check_module.SUBSTITUTIONS.items():
        substituted = fresh(name)
        patch(substituted)
        try:
            check_module.check(substituted)
        except Exception as exc:  # noqa: BLE001
            print(f"CAUGHT {name} <- {label}: {type(exc).__name__}: {exc}")
        else:
            ok = False
            print(f"MISSED {name} <- {label}: substitution was accepted")
    return ok
