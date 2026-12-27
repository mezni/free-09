import json
import sqlite3
from pathlib import Path

from agent_platform.modules.audit.domain.models import ExecutionRecord


class SqliteAuditRepository:
    def __init__(self, database_path: Path) -> None:
        self._database_path = database_path

    def initialize(self) -> None:
        self._database_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self._database_path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS executions (
                    id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    agent TEXT NOT NULL,
                    status TEXT NOT NULL,
                    rules_version TEXT NOT NULL,
                    result TEXT NOT NULL
                )
                """
            )

    def save(self, record: ExecutionRecord) -> None:
        self.initialize()
        with sqlite3.connect(self._database_path) as connection:
            connection.execute(
                """
                INSERT INTO executions
                    (id, created_at, agent, status, rules_version, result)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    record.execution_id,
                    record.created_at,
                    record.agent,
                    record.status,
                    record.standards_version,
                    json.dumps(record.result),
                ),
            )

    def get(self, execution_id: str) -> ExecutionRecord:
        self.initialize()
        with sqlite3.connect(self._database_path) as connection:
            row = connection.execute(
                """
                SELECT id, created_at, agent, status, rules_version, result
                FROM executions WHERE id = ?
                """,
                (execution_id,),
            ).fetchone()

        if row is None:
            raise ValueError(f"Execution not found: {execution_id}")

        return ExecutionRecord(
            execution_id=row[0],
            created_at=row[1],
            agent=row[2],
            status=row[3],
            standards_version=row[4],
            result=json.loads(row[5]),
        )
