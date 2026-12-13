from dataclasses import dataclass
from time import perf_counter
from statistics import mean, median, stdev


@dataclass(frozen=True)
class QueryDefinition:
    name: str
    description: str
    sql: str
    parameters: tuple = ()


@dataclass
class BenchmarkResult:
    query_name: str
    average_ms: float
    median_ms: float
    minimum_ms: float
    maximum_ms: float
    std_dev_ms: float
    row_count: int
    iterations: int
    execution_plan: list[str]


QUERIES = (
    QueryDefinition(
        name="Customer Lookup",
        description="Retrieve transactions for a specific customer.",
        sql="""
            SELECT * FROM transactions
            WHERE customer_id = ?
        """,
        parameters=(5000,)
    ),

    QueryDefinition(
        name="Date Range Search",
        description="Retrieve transactions within a date range.",
        sql="""
            SELECT * FROM transactions
            WHERE transaction_date BETWEEN ? AND ?
        """,
        parameters=("2026-06-01", "2026-06-30")
    ),

    QueryDefinition(
        name="Category and Status Filter",
        description="Find completed transactions in a category.",
        sql="""
            SELECT * FROM transactions
            WHERE category = ? AND status = ?
        """,
        parameters=("Electronics", "Completed")
    ),

    QueryDefinition(
        name="Customer Transaction History",
        description="Retrieve customer transactions ordered by date.",
        sql="""
            SELECT * FROM transactions
            WHERE customer_id = ?
            ORDER BY transaction_date DESC
        """,
        parameters=(5000,)
    ),

    QueryDefinition(
        name="Category Aggregation",
        description="Calculate transaction totals by category.",
        sql="""
            SELECT
                category,
                COUNT(*) AS transaction_count,
                SUM(amount) AS total_amount
            FROM transactions
            GROUP BY category
        """
    )
)


class QueryBenchmark:

    def __init__(self, database, iterations=10):
        if iterations < 1:
            raise ValueError("Iterations must be positive.")

        self.database = database
        self.iterations = iterations

    def benchmark_query(self, query):
        timings = []

        with self.database.connect() as conn:

            # Warm-up execution
            conn.execute(
                query.sql, query.parameters
            ).fetchall()

            for _ in range(self.iterations):
                start = perf_counter()

                rows = conn.execute(
                    query.sql, query.parameters
                ).fetchall()

                elapsed = (perf_counter() - start) * 1000
                timings.append(elapsed)

        return BenchmarkResult(
            query_name=query.name,
            average_ms=mean(timings),
            median_ms=median(timings),
            minimum_ms=min(timings),
            maximum_ms=max(timings),
            std_dev_ms=stdev(timings)
            if len(timings) > 1 else 0.0,
            row_count=len(rows),
            iterations=self.iterations,
            execution_plan=self.database.explain_query(
                query.sql, query.parameters
            )
        )

    def run_all(self, queries=QUERIES):
        return [
            self.benchmark_query(query)
            for query in queries
        ]
