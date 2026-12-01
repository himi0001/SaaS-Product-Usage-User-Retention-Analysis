"""Run the whole pipeline: python run_all.py"""
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"

for script in ["generate_data.py", "run_sql.py", "retention_analysis.py", "export_powerbi.py"]:
    print(f"\n=== {script} ===", flush=True)
    subprocess.run([sys.executable, str(SRC / script)], check=True)
