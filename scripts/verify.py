"""Запускает проверки на отдельной БД и сохраняет проверяемый протокол."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from datetime import datetime, timezone
import xml.etree.ElementTree as ET
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


def main():
    try:
        load_dotenv(ROOT / ".env")
        if not os.getenv("DATABASE_URL", "").endswith("_test"):
            raise SystemExit("Укажите DATABASE_URL отдельной базы с суффиксом _test")
        os.chdir(ROOT)
        Path("artifacts").mkdir(exist_ok=True)
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            os.environ["COVERAGE_FILE"] = str(folder / ".coverage")
            coverage_cmd = [sys.executable, "-m", "coverage"]
            result = subprocess.run(
                coverage_cmd + [
                    "run", "--source=app", "--concurrency=greenlet",
                    "-m", "pytest", "tests", "-q",
                    f"--junitxml={folder / 'junit.xml'}",
                    "--html=artifacts/tests.html", "--self-contained-html",
                ]
            )
            if result.returncode not in (0, 1):
                raise SystemExit(result.returncode)
            subprocess.run(coverage_cmd + ["json", "-o", str(folder / "coverage.json")], check=True)
            subprocess.run(coverage_cmd + ["html", "-d", "artifacts/coverage"], check=True)
            suites = ET.parse(folder / "junit.xml").getroot().findall("testsuite")
            coverage = json.loads((folder / "coverage.json").read_text(encoding="utf-8"))
        metrics = {}
        for prefix in ["app/", "app/controllers/", "app/api/v1/"]:
            rows = [
                v["summary"]
                for k, v in coverage["files"].items()
                if k.replace("\\", "/").startswith(prefix)
            ]
            metrics[prefix] = round(
                100
                * sum(v["covered_lines"] for v in rows)
                / sum(v["num_statements"] for v in rows),
                2,
            )
        digest = hashlib.sha256()
        for folder in ["app", "tests"]:
            for path in sorted(Path(folder).rglob("*.py")):
                digest.update(path.as_posix().encode())
                digest.update(path.read_bytes())
        summary = {
            "recorded_at": datetime.now(timezone.utc).isoformat(),
            "source_sha256": digest.hexdigest(),
            "tests": sum(int(s.get("tests", 0)) for s in suites),
            "failures": sum(
                int(s.get("failures", 0)) + int(s.get("errors", 0)) for s in suites
            ),
            "skipped": sum(int(s.get("skipped", 0)) for s in suites),
            "coverage_percent": metrics,
            "exit_code": result.returncode,
        }
        Path("artifacts/test_summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        raise SystemExit(result.returncode or (0 if min(metrics.values()) >= 80 else 1))
    except (OSError, ValueError, KeyError) as exc:
        raise SystemExit(f"Не удалось сформировать протокол: {exc}") from exc


if __name__ == "__main__":
    main()
