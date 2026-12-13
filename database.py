import sqlite3
import random
from datetime import date, timedelta
from contextlib import contextmanager


CATEGORIES = (
    "Electronics",
    "Clothing",
    "Groceries",
    "Furniture",
    "Books",
    "Sports",
    "Beauty",
    "Automotive"
)

STATUSES = (
    "Completed",
    "Pending",
    "Cancelled",
    "Refunded"
)


class TransactionDatabase:

    def __init__(self, db_path="transactions.db"):
        self.db_path = db_path

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row

        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self):
        with self.connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY,
                    customer_id INTEGER NOT NULL,
                    category TEXT NOT NULL,
                    amount INTEGER NOT NULL,
                    transaction_date TEXT NOT NULL,
                    status TEXT NOT NULL
                )
            """)

    def generate_transactions(self, count=100000, seed=42):
        if count <= 0:
            raise ValueError("Record count must be positive.")

        rng = random.Random(seed)
        start_date = date(2024, 1, 1)

        def generate_records():
            for _ in range(count):
                yield (
                    rng.randint(1, 10000),
                    rng.choice(CATEGORIES),
                    rng.randint(100, 500000),
                    (
                        start_date
                        + timedelta(days=rng.randint(0, 1095))
                    ).isoformat(),
                    rng.choice(STATUSES)
                )

        with self.connect() as conn:
            conn.execute("DELETE FROM transactions")

            conn.executemany("""
                INSERT INTO transactions (
                    customer_id,
                    category,
                    amount,
                    transaction_date,
                    status
                )
                VALUES (?, ?, ?, ?, ?)
            """, generate_records())

        return count

    def count_transactions(self):
        with self.connect() as conn:
            return conn.execute(
                "SELECT COUNT(*) FROM transactions"
            ).fetchone()[0]

    def execute_query(self, query, parameters=()):
        with self.connect() as conn:
            return conn.execute(
                query, parameters
            ).fetchall()

    def explain_query(self, query, parameters=()):
        with self.connect() as conn:
            rows = conn.execute(
                "EXPLAIN QUERY PLAN " + query,
                parameters
            ).fetchall()

            return [row["detail"] for row in rows]
