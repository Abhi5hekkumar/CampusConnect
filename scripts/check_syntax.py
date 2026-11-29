from pathlib import Path
import py_compile

app = Path(__file__).resolve().parents[1] / "app.py"
py_compile.compile(str(app), doraise=True)
print(f"Syntax OK: {app}")
