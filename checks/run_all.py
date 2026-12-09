"""Run every spec-derived construction check and every substitution."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import _harness  # noqa: E402


def main(argv: list[str]) -> int:
    files = sorted(HERE.glob("check_*.py"))
    if argv:
        files = [f for f in files if f.stem.removeprefix("check_") in argv]
    ok = True
    for path in files:
        spec = importlib.util.spec_from_file_location(path.stem, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        print(f"== {path.name}  (spec: {mod.SPEC})")
        ok = _harness.run(mod) and ok
    print("ALL CHECKS HOLD" if ok else "CHECK FAILURE")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
