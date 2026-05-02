"""
PostgreSQL Memory Tools for the SDR Agent
Provides read/write access to agent memory, prospect conversations, performance data
"""

import os
import json
import logging
from typing import Any

import psycopg2
import psycopg2.extras

logger = logging.getLogger(__name__)


class PostgresTools:
    """PostgreSQL memory interface for the SDR agent."""

    def __init__(self):
        self.dsn = os.environ["DATABASE_URL"]
        self._conn = None

    def _get_conn(self):
        if self._conn is None or self._conn.closed:
            self._conn = psycopg2.connect(self.dsn)
        return self._conn

    def query(self, query: str) -> list[dict]:
        """Execute a read-only SQL query and return results as list of dicts."""
        # Safety: only allow SELECT statements
        stripped = query.strip().upper()
        if not stripped.startswith("SELECT") and not stripped.startswith("WITH"):
            raise ValueError("Only SELECT queries are allowed via postgres_query tool")

        conn = self._get_conn()
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(query)
            results = cur.fetchall()
            logger.debug(f"[POSTGRES] Query returned {len(results)} rows")
            return [dict(row) for row in results]

    def insert(
        self,
        table: str,
        data: dict[str, Any],
        on_conflict: str = "",
    ) -> dict:
        """Insert or upsert data into a PostgreSQL table."""
        # Whitelist of allowed tables
        allowed_tables = {
            "prospect_conversations",
            "message_performance",
            "agent_memory",
            "weekly_performance_summaries",
        }
        if table not in allowed_tables:
            raise ValueError(f"Table '{table}' not in allowed list: {allowed_tables}")

        columns = list(data.keys())
        values = [data[col] for col in columns]

        col_str = ", ".join(f'"{c}"' for c in columns)
        val_str = ", ".join(["%s"] * len(values))
        sql = f'INSERT INTO {table} ({col_str}) VALUES ({val_str})'

        if on_conflict:
            # Build UPDATE clause for all columns except the conflict key
            update_cols = [c for c in columns if c != on_conflict]
            if update_cols:
                update_str = ", ".join(
                    f'"{c}" = EXCLUDED."{c}"' for c in update_cols
                )
                sql += f' ON CONFLICT ("{on_conflict}") DO UPDATE SET {update_str}'
            else:
                sql += f' ON CONFLICT ("{on_conflict}") DO NOTHING'

        sql += " RETURNING id"

        conn = self._get_conn()
        try:
            with conn.cursor() as cur:
                cur.execute(sql, values)
                result = cur.fetchone()
                conn.commit()
                logger.debug(f"[POSTGRES] Inserted into {table}, id={result[0] if result else 'N/A'}")
                return {"ok": True, "id": result[0] if result else None}
        except Exception as e:
            conn.rollback()
            logger.error(f"[POSTGRES] Insert failed: {e}")
            raise

    def get_prospect(self, linkedin_url: str) -> dict | None:
        """Get a prospect by LinkedIn URL."""
        conn = self._get_conn()
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                "SELECT * FROM prospect_conversations WHERE linkedin_url = %s LIMIT 1",
                (linkedin_url,),
            )
            result = cur.fetchone()
            return dict(result) if result else None

    def update_prospect_status(
        self, linkedin_url: str, status: str, extra: dict | None = None
    ) -> None:
        """Update prospect status in prospect_conversations."""
        conn = self._get_conn()
        try:
            with conn.cursor() as cur:
                if extra:
                    extra_cols = ", ".join(f'"{k}" = %s' for k in extra)
                    extra_vals = list(extra.values())
                    cur.execute(
                        f"""UPDATE prospect_conversations
                            SET status = %s, {extra_cols}, updated_at = NOW()
                            WHERE linkedin_url = %s""",
                        [status] + extra_vals + [linkedin_url],
                    )
                else:
                    cur.execute(
                        """UPDATE prospect_conversations
                           SET status = %s, updated_at = NOW()
                           WHERE linkedin_url = %s""",
                        [status, linkedin_url],
                    )
                conn.commit()
        except Exception as e:
            conn.rollback()
            raise

    def append_conversation(self, linkedin_url: str, role: str, content: str) -> None:
        """Append a message to prospect conversation_history."""
        entry = {"role": role, "content": content, "timestamp": __import__("datetime").datetime.utcnow().isoformat()}
        conn = self._get_conn()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """UPDATE prospect_conversations
                       SET conversation_history = conversation_history || %s::jsonb,
                           updated_at = NOW()
                       WHERE linkedin_url = %s""",
                    [json.dumps([entry]), linkedin_url],
                )
                conn.commit()
        except Exception as e:
            conn.rollback()
            raise
