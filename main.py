import argparse
import logging
from collections import Counter

from database import TransactionDatabase
from benchmark import QueryBenchmark, QUERIES
from optimizer import DatabaseOptimizer
from report import PerformanceReport


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


def capture_query_results(database):
    return {
        query.name: Counter(
            tuple(row)
            for row in database.execute_query(
                query.sql, query.parameters
            )
        )
        for query in QUERIES
    }


def run_analysis(records, iterations, seed):
    database = TransactionDatabase()
    optimizer = DatabaseOptimizer(database)

    logger.info("Initializing database")
    database.initialize()

    logger.info("Removing existing benchmark indexes")
    optimizer.remove_indexes()

    logger.info("Generating %s synthetic transactions", records)
    database.generate_transactions(records, seed)

    logger.info(
        "Database contains %s records",
        database.count_transactions()
    )

    benchmark = QueryBenchmark(database, iterations)

    logger.info("Running baseline benchmarks")
    before_results = benchmark.run_all()
    before_data = capture_query_results(database)

    logger.info("Applying database optimizations")
    optimizer.create_indexes()

    logger.info("Running optimized benchmarks")
    after_results = benchmark.run_all()
    after_data = capture_query_results(database)

    logger.info("Validating query result consistency")

    if before_data != after_data:
        raise RuntimeError(
            "Query results changed after optimization."
        )

    logger.info("All query results match")

    report = PerformanceReport(
        before_results,
        after_results
    )

    report.print_summary()

    json_path = report.export_json()
    csv_path = report.export_csv()

    logger.info("JSON report saved to %s", json_path)
    logger.info("CSV report saved to %s", csv_path)

    logger.info("Performance analysis completed")


def main():
    parser = argparse.ArgumentParser(
        description="SQL Query Performance Analyzer"
    )

    parser.add_argument(
        "--records",
        type=int,
        default=100000,
        help="Number of synthetic transactions"
    )

    parser.add_argument(
        "--iterations",
        type=int,
        default=10,
        help="Benchmark executions per query"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducible data"
    )

    args = parser.parse_args()

    if args.records < 1 or args.iterations < 1:
        parser.error(
            "Records and iterations must be positive."
        )

    try:
        run_analysis(
            args.records,
            args.iterations,
            args.seed
        )
    except Exception:
        logger.exception("Performance analysis failed")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
