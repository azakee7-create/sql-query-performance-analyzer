from dataclasses import dataclass


@dataclass(frozen=True)
class IndexDefinition:
    name: str
    columns: str
    description: str


INDEXES = (
    IndexDefinition(
        name="idx_customer_date",
        columns="customer_id, transaction_date DESC",
        description="Optimize customer lookup and transaction history."
    ),

    IndexDefinition(
        name="idx_transaction_date",
        columns="transaction_date",
        description="Optimize date range searches."
    ),

    IndexDefinition(
        name="idx_category_status",
        columns="category, status",
        description="Optimize category and status filtering."
    ),

    IndexDefinition(
        name="idx_category_amount",
        columns="category, amount",
        description="Provide a covering index for category aggregation."
    )
)


class DatabaseOptimizer:

    def __init__(self, database):
        self.database = database

    def create_indexes(self):
        with self.database.connect() as conn:
            for index in INDEXES:
                conn.execute(
                    f"CREATE INDEX IF NOT EXISTS {index.name} "
                    f"ON transactions ({index.columns})"
                )

            conn.execute("ANALYZE")

        return len(INDEXES)

    def remove_indexes(self):
        with self.database.connect() as conn:
            for index in INDEXES:
                conn.execute(
                    f"DROP INDEX IF EXISTS {index.name}"
                )

    def list_indexes(self):
        with self.database.connect() as conn:
            rows = conn.execute(
                "PRAGMA index_list('transactions')"
            ).fetchall()

            return [row["name"] for row in rows]

    @staticmethod
    def calculate_improvement(before_ms, after_ms):
        if before_ms <= 0:
            return 0.0

        return ((before_ms - after_ms) / before_ms) * 100

    @staticmethod
    def calculate_speedup(before_ms, after_ms):
        if after_ms <= 0:
            return 0.0

        return before_ms / after_ms
