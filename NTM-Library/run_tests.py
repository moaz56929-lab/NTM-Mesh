"""Dependency-free test runner (pytest also works): python run_tests.py"""
import importlib, sys, traceback, pathlib
here = pathlib.Path(__file__).parent
sys.path[:0] = [str(here / "tests"), str(here / "src")]
ok = bad = 0
for f in sorted((here / "tests").glob("test_*.py")):
    try:
        mod = importlib.import_module(f.stem)
    except ModuleNotFoundError as e:
        print('SKIP', f.stem, '(needs', e.name + ')'); continue
    for name in dir(mod):
        if name.startswith("test_") and callable(getattr(mod, name)):
            try:
                getattr(mod, name)(); ok += 1; print("PASS", f.stem, name)
            except Exception:
                bad += 1; print("FAIL", f.stem, name); traceback.print_exc()
print(f"\n{ok} passed, {bad} failed"); sys.exit(1 if bad else 0)
