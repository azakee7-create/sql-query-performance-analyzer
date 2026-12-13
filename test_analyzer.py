import unittest
import tempfile
import json
import csv

from pathlib import Path
from collections import Counter

from database import TransactionDatabase
from benchmark import QueryBenchmark, QUERIES
from optimizer import DatabaseOptimizer
from report import PerformanceReport


class AnalyzerTestCase(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.path = Path(self.temp_dir.name)

        self.database = TransactionDatabase(
            self.path / "test.db"
        )

        self.database.initialize()
        self.database.generate_transactions(1000)

        self.optimizer = DatabaseOptimizer(
            self.database
        )

    def capture_results(self):
        return {
            query.name: Counter(
                tuple(row)
                for row in self.database.execute_query(
                    query.sql, query.parameters
                )
            )
            for query in QUERIES
        }


class TestDatabase(AnalyzerTestCase):

    def test_database_initialization(self):
        self.assertTrue(
            (self.path / "test.db").exists()
        )

    def test_transaction_count(self):
        self.assertEqual(
            self.database.count_transactions(), 1000
        )

    def test_regeneration_replaces_records(self):
        self.database.generate_transactions(500)

        self.assertEqual(
            self.database.count_transactions(), 500
        )

    def test_invalid_record_count(self):
        with self.assertRaises(ValueError):
            self.database.generate_transactions(0)

    def test_negative_record_count(self):
        with self.assertRaises(ValueError):
            self.database.generate_transactions(-100)

    def test_reproducible_dataset(self):
        first = self.database.execute_query(
            "SELECT * FROM transactions ORDER BY id"
        )

        self.database.generate_transactions(
            1000, seed=42
        )

        second = self.database.execute_query(
            "SELECT * FROM transactions ORDER BY id"
        )

        self.assertEqual(
            [tuple(row) for row in first],
            [tuple(row) for row in second]
        )

    def test_different_seed(self):
        first = self.database.execute_query(
            "SELECT * FROM transactions ORDER BY id"
        )

        self.database.generate_transactions(
            1000, seed=99
        )

        second = self.database.execute_query(
            "SELECT * FROM transactions ORDER BY id"
        )

        self.assertNotEqual(
            [tuple(row) for row in first],
            [tuple(row) for row in second]
        )

    def test_parameterized_query(self):
        rows = self.database.execute_query(
            "SELECT * FROM transactions "
            "WHERE customer_id = ?",
            (5000,)
        )

        self.assertTrue(
            all(row["customer_id"] == 5000 for row in rows)
        )

    def test_positive_transaction_amounts(self):
        rows = self.database.execute_query(
            "SELECT * FROM transactions WHERE amount <= 0"
        )

        self.assertEqual(len(rows), 0)

    def test_execution_plan(self):
        plan = self.database.explain_query(
            "SELECT * FROM transactions"
        )

        self.assertTrue(plan)

    def test_transaction_rollback(self):
        original_count = self.database.count_transactions()

        with self.assertRaises(RuntimeError):
            with self.database.connect() as conn:
                conn.execute("DELETE FROM transactions")
                raise RuntimeError("Simulated failure")

        self.assertEqual(
            self.database.count_transactions(),
            original_count
        )


class TestBenchmark(AnalyzerTestCase):

    def test_invalid_iterations(self):
        with self.assertRaises(ValueError):
            QueryBenchmark(self.database, iterations=0)

    def test_single_query_benchmark(self):
        benchmark = QueryBenchmark(
            self.database, iterations=3
        )

        result = benchmark.benchmark_query(QUERIES[0])

        self.assertEqual(result.iterations, 3)
        self.assertGreaterEqual(result.average_ms, 0)
        self.assertGreaterEqual(result.median_ms, 0)
        self.assertTrue(result.execution_plan)

    def test_all_queries(self):
        benchmark = QueryBenchmark(
            self.database, iterations=2
        )

        results = benchmark.run_all()

        self.assertEqual(len(results), 5)

    def test_timing_statistics(self):
        result = QueryBenchmark(
            self.database, iterations=3
        ).benchmark_query(QUERIES[0])

        self.assertLessEqual(
            result.minimum_ms, result.median_ms
        )

        self.assertLessEqual(
            result.median_ms, result.maximum_ms
        )

        self.assertGreaterEqual(result.std_dev_ms, 0)

    def test_single_iteration_standard_deviation(self):
        result = QueryBenchmark(
            self.database, iterations=1
        ).benchmark_query(QUERIES[0])

        self.assertEqual(result.std_dev_ms, 0)


class TestOptimizer(AnalyzerTestCase):

    def test_create_indexes(self):
        self.optimizer.create_indexes()

        self.assertEqual(
            len(self.optimizer.list_indexes()), 4
        )

    def test_remove_indexes(self):
        self.optimizer.create_indexes()
        self.optimizer.remove_indexes()

        self.assertEqual(
            len(self.optimizer.list_indexes()), 0
        )

    def test_repeated_index_creation(self):
        self.optimizer.create_indexes()
        self.optimizer.create_indexes()

        self.assertEqual(
            len(self.optimizer.list_indexes()), 4
        )

    def test_query_results_preserved(self):
        before = self.capture_results()

        self.optimizer.create_indexes()

        after = self.capture_results()

        self.assertEqual(before, after)

    def test_customer_lookup_uses_index(self):
        self.optimizer.create_indexes()

        query = QUERIES[0]

        plan = self.database.explain_query(
            query.sql, query.parameters
        )

        self.assertTrue(
            any("idx_customer_date" in item for item in plan)
        )

    def test_customer_history_ordering(self):
        with self.database.connect() as conn:
            conn.executemany("""
                INSERT INTO transactions (
                    customer_id,
                    category,
                    amount,
                    transaction_date,
                    status
                )
                VALUES (?, ?, ?, ?, ?)
            """, [
                (5000, "Books", 1000,
                 "2026-01-01", "Completed"),
                (5000, "Books", 2000,
                 "2026-03-01", "Completed"),
                (5000, "Books", 3000,
                 "2026-02-01", "Completed")
            ])

        query = QUERIES[3]

        for optimized in (False, True):
            if optimized:
                self.optimizer.create_indexes()

            rows = self.database.execute_query(
                query.sql, query.parameters
            )

            dates = [
                row["transaction_date"]
                for row in rows
            ]

            self.assertGreaterEqual(len(dates), 3)

            self.assertEqual(
                dates, sorted(dates, reverse=True)
            )

    def test_improvement_calculation(self):
        self.assertAlmostEqual(
            self.optimizer.calculate_improvement(100, 25),
            75.0
        )

    def test_speedup_calculation(self):
        self.assertAlmostEqual(
            self.optimizer.calculate_speedup(100, 25),
            4.0
        )

    def test_zero_baseline(self):
        self.assertEqual(
            self.optimizer.calculate_improvement(0, 25),
            0.0
        )

    def test_zero_optimized_time(self):
        self.assertEqual(
            self.optimizer.calculate_speedup(100, 0),
            0.0
        )

    def test_performance_regression(self):
        self.assertAlmostEqual(
            self.optimizer.calculate_improvement(100, 150),
            -50.0
        )


class TestReport(AnalyzerTestCase):

    def create_report(self):
        benchmark = QueryBenchmark(
            self.database, iterations=2
        )

        before = benchmark.run_all()

        self.optimizer.create_indexes()

        after = benchmark.run_all()

        return PerformanceReport(before, after)

    def test_report_comparisons(self):
        report = self.create_report()

        self.assertEqual(len(report.comparisons), 5)

    def test_matching_row_counts(self):
        report = self.create_report()

        self.assertTrue(
            all(
                result["row_counts_match"]
                for result in report.comparisons
            )
        )

    def test_json_export(self):
        report = self.create_report()

        output = report.export_json(
            self.path / "reports"
        )

        self.assertTrue(output.exists())

        with output.open(encoding="utf-8") as file:
            data = json.load(file)

        self.assertEqual(len(data["baseline"]), 5)
        self.assertEqual(len(data["optimized"]), 5)
        self.assertEqual(len(data["comparisons"]), 5)

    def test_csv_export(self):
        report = self.create_report()

        output = report.export_csv(
            self.path / "reports"
        )

        self.assertTrue(output.exists())

        with output.open(
            newline="", encoding="utf-8"
        ) as file:
            rows = list(csv.DictReader(file))

        self.assertEqual(len(rows), 5)

        self.assertIn(
            "improvement_percent", rows[0]
        )


if __name__ == "__main__":
    unittest.main()
