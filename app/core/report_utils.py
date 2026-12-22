"""Технический отчёт, который API создаёт при запуске."""

import logging
import json
from uuid import uuid4
import platform
from datetime import datetime
from pathlib import Path
from importlib.metadata import version
from docx import Document
from app.core.config import ROOT, REPORT_DIR
from sqlmodel import SQLModel


def generate_word_report() -> Path:
    """Формирует Word при старте, не выдавая старые тесты за новые."""
    try:
        REPORT_DIR.mkdir(parents=True, exist_ok=True)
        doc = Document()
        doc.add_heading("Книга вкуса — отчёт API v1", 0)
        doc.add_paragraph("Барболин Максим Олегович · ИП-41 · Грибова А. В.")
        doc.add_paragraph(
            "Сформировано: " + datetime.now().astimezone().isoformat(timespec="seconds")
        )
        doc.add_heading("Конфигурация", 1)
        doc.add_paragraph(
            "Асинхронный API: FastAPI → контроллер → AsyncSession → asyncpg → PostgreSQL. Действует одна версия /api/v1."
        )
        doc.add_paragraph("Python " + platform.python_version())
        for name in ["fastapi", "sqlmodel", "asyncpg", "pydantic", "alembic"]:
            doc.add_paragraph(name + " " + version(name))
        doc.add_heading("Модель данных", 1)
        doc.add_paragraph("При запуске API применяет миграции Alembic до последней версии схемы.")
        for table in SQLModel.metadata.sorted_tables:
            doc.add_paragraph(
                table.name + ": " + ", ".join((c.name for c in table.columns))
            )
        doc.add_heading("Результаты тестирования", 1)
        result = ROOT / "artifacts/test_summary.json"
        if result.exists():
            data = json.loads(result.read_text(encoding="utf-8"))
            doc.add_paragraph(f"Дата сохранённого прогона: {data['recorded_at']}")
            doc.add_paragraph(
                f"Тестов: {data['tests']}. Ошибок: {data['failures']}. Пропущено: {data['skipped']}."
            )
            doc.add_paragraph(f"Покрытие API: {data['coverage_percent']['app/']}%.")
        else:
            doc.add_paragraph(
                "Результаты текущей сборки ещё не сформированы. Тестирование не заявляется пройденным."
            )
        doc.add_heading("Документы", 1)
        doc.add_paragraph(
            "docs/Курсовая_Барболин.docx — итоговая записка. README.md — запуск проекта."
        )
        target = REPORT_DIR / "word_report.docx"
        temporary = REPORT_DIR / (uuid4().hex + ".tmp.docx")
        doc.save(temporary)
        temporary.replace(target)
        return target
    except Exception:
        logging.getLogger(__name__).debug(
            "Операция generate_word_report завершилась ошибкой"
        )
        raise
