import csv
import json
from pathlib import Path
from datetime import datetime, timezone
from dataclasses import asdict

from optimizer import DatabaseOptimizer


class PerformanceReport:

    def __init__(self, before_results, after_results):
        self.before_results = before_results
        self.after_results = after_results
        self.comparisons = self.compare_results()

    def compare_results(self):
        comparisons = []

        after_lookup = {
            result.query_name: result
            for result in self.after_results
        }

        for before in self.before_results:
            after = after_lookup[before.query_name]

            comparisons.append({
                "query_name": before.query_name,
                "before_average_ms": before.average_ms,
                "after_average_ms": after.average_ms,
                "before_median_ms": before.median_ms,
                "after_median_ms": after.median_ms,
                "improvement_percent":
                    DatabaseOptimizer.calculate_improvement(
                        before.average_ms,
                        after.average_ms
                    ),
                "speedup":
                    DatabaseOptimizer.calculate_speedup(
                        before.average_ms,
                        after.average_ms
                    ),
                "before_row_count": before.row_count,
                "after_row_count": after.row_count,
                "row_counts_match":
                    before.row_count == after.row_count,
                "before_execution_plan":
                    before.execution_plan,
                "after_execution_plan":
                    after.execution_plan
            })

        return comparisons

    def print_summary(self):
        print("\n" + "=" * 85)
        print("SQL QUERY PERFORMANCE ANALYSIS")
        print("=" * 85)

        print(
            f"{'Query':<32}"
            f"{'Before':>12}"
            f"{'After':>12}"
            f"{'Reduction':>14}"
            f"{'Speedup':>12}"
        )

        print("-" * 85)

        for result in self.comparisons:
            print(
                f"{result['query_name']:<32}"
                f"{result['before_average_ms']:>9.3f} ms"
                f"{result['after_average_ms']:>9.3f} ms"
                f"{result['improvement_percent']:>13.2f}%"
                f"{result['speedup']:>11.2f}x"
            )

        total_before = sum(
            r["before_average_ms"]
            for r in self.comparisons
        )

        total_after = sum(
            r["after_average_ms"]
            for r in self.comparisons
        )

        improvement = DatabaseOptimizer.calculate_improvement(
            total_before, total_after
        )

        print("-" * 85)
        print(f"Combined baseline time: {total_before:.3f} ms")
        print(f"Combined optimized time: {total_after:.3f} ms")
        print(f"Combined time reduction: {improvement:.2f}%")

        print("\nEXECUTION PLAN COMPARISON")

        for result in self.comparisons:
            print(f"\n{result['query_name']}")
            print("Before:", result["before_execution_plan"])
            print("After: ", result["after_execution_plan"])
            print("Row counts match:", result["row_counts_match"])

    def export_json(self, directory="reports"):
        path = Path(directory)
        path.mkdir(parents=True, exist_ok=True)

        output = path / "performance_report.json"

        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "baseline": [
                asdict(result)
                for result in self.before_results
            ],
            "optimized": [
                asdict(result)
                for result in self.after_results
            ],
            "comparisons": self.comparisons
        }

        with output.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        return output

    def export_csv(self, directory="reports"):
        path = Path(directory)
        path.mkdir(parents=True, exist_ok=True)

        output = path / "performance_report.csv"

        fields = [
            "query_name",
            "before_average_ms",
            "after_average_ms",
            "before_median_ms",
            "after_median_ms",
            "improvement_percent",
            "speedup",
            "before_row_count",
            "after_row_count",
            "row_counts_match",
            "before_execution_plan",
            "after_execution_plan"
        ]

        with output.open(
            "w", newline="", encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(self.comparisons)

        return output
