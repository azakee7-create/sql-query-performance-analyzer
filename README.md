# SQL Query Performance Analyzer

[![Continuous Integration](https://github.com/azakee7-create/sql-query-performance-analyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/azakee7-create/sql-query-performance-analyzer/actions/workflows/ci.yml)

A Python-based database performance analysis tool that benchmarks
SQL queries, applies indexing strategies, validates query correctness,
and generates comparative performance reports.

## Overview

This project demonstrates database engineering, query optimization,
performance benchmarking, automated testing, and reproducible
experimentation using Python and SQLite.

The application generates a configurable synthetic transaction
dataset and evaluates five SQL query patterns before and after
database optimization.

## Features

- Reproducible generation of 100,000 synthetic transactions.
- Configurable dataset size, benchmark iterations, and random seed.
- Automated baseline and optimized benchmarking.
- Single-column and composite database indexes.
- SQL execution plan analysis.
- Average, median, minimum, maximum, and standard deviation metrics.
- Percentage improvement and speedup calculations.
- Query result consistency validation.
- CSV and JSON performance reports.
- Structured application logging.
- 31 automated unit tests.
- GitHub Actions continuous integration.

## Technologies

- Python 3.14
- SQLite
- SQL
- unittest
- Git
- GitHub Actions

No external Python dependencies are required.

## Architecture

    main.py
        |
        +-- database.py
        |   Database operations and synthetic data generation
        |
        +-- benchmark.py
        |   Query execution and statistical measurements
        |
        +-- optimizer.py
        |   Index management and performance calculations
        |
        +-- report.py
            Console, CSV, and JSON reporting

    test_analyzer.py
        Automated component and integration validation

## Installation

    git clone https://github.com/azakee7-create/sql-query-performance-analyzer.git
    cd sql-query-performance-analyzer

Python 3.14 is the development and CI environment.

## Usage

Run the default performance analysis:

    python main.py

Customize the workload:

    python main.py --records 10000 --iterations 5 --seed 42

Run a larger benchmark:

    python main.py --records 500000 --iterations 20

View available command-line arguments:

    python main.py --help

Each execution regenerates the synthetic database and replaces
the previous generated performance reports.

## Benchmark Methodology

1. Initialize the SQLite database.
2. Remove existing benchmark indexes.
3. Generate a reproducible synthetic dataset.
4. Execute baseline query benchmarks.
5. Capture baseline query results.
6. Create database indexes and update planner statistics.
7. Execute optimized query benchmarks.
8. Validate query result consistency.
9. Generate comparative performance reports.

Each query receives a warm-up execution before timed iterations.

Measurements include query execution and result retrieval.
Database connection initialization is excluded from timed iterations.

## Measured Performance Results

The following results were recorded during a local benchmark
on December 13, 2026.

Benchmark configuration:

- Dataset: 100,000 transactions
- Iterations per query: 10
- Random seed: 42
- Environment: Windows, Python 3.14, SQLite

| Query | Before (ms) | After (ms) | Reduction | Speedup |
|---|---:|---:|---:|---:|
| Customer Lookup | 7.012 | 0.084 | 98.81% | 83.78x |
| Date Range Search | 12.531 | 11.603 | 7.40% | 1.08x |
| Category and Status Filter | 12.907 | 9.225 | 28.53% | 1.40x |
| Customer Transaction History | 6.521 | 0.081 | 98.76% | 80.85x |
| Category Aggregation | 49.690 | 12.656 | 74.53% | 3.93x |

Combined benchmark results:

- Baseline execution time: 88.661 ms
- Optimized execution time: 33.648 ms
- Combined execution time reduction: 62.05%
- Maximum observed speedup: 83.78x
- Query result consistency: 5 of 5 queries passed

Displayed execution times are rounded. Speedup and reduction
calculations use the original unrounded measurements.

Results represent one local benchmark run and may vary
depending on hardware, caching, and system activity.

## Database Optimization Strategies

| Index | Columns | Purpose |
|---|---|---|
| idx_customer_date | customer_id, transaction_date DESC | Customer lookup and ordered transaction history |
| idx_transaction_date | transaction_date | Date range filtering |
| idx_category_status | category, status | Multi-column filtering |
| idx_category_amount | category, amount | Covering index for aggregation |

## Execution Plan Analysis

Before optimization, all five queries performed full table scans.

Customer transaction history additionally required a temporary
B-tree for sorting, while category aggregation required a
temporary B-tree for grouping.

After optimization:

- Customer lookup uses an indexed search.
- Date range filtering uses an indexed range search.
- Category and status filtering uses a composite index.
- Customer history uses a composite index without temporary sorting.
- Category aggregation uses a covering index without a temporary
  grouping B-tree.

Queries returning thousands of records demonstrated smaller
performance improvements because result retrieval remained
a significant portion of execution time.

## Generated Reports

    reports/
        performance_report.csv
        performance_report.json

Reports contain benchmark statistics, performance comparisons,
execution plans, and row count validation.

Generated databases and reports are excluded from version control.

## Testing

Run the automated test suite:

    python -m unittest discover -v

The project includes 31 automated tests covering:

- Database initialization and transaction management.
- Reproducible dataset generation.
- Input validation.
- Transaction rollback.
- Benchmark statistics.
- Index creation and removal.
- Query result consistency.
- Query ordering.
- Performance calculations.
- CSV and JSON report generation.

Tests use isolated temporary databases.

## Continuous Integration

GitHub Actions automatically performs syntax validation
and executes the automated test suite on pushes and pull
requests targeting the main branch.

## Limitations

- Synthetic rather than production transaction data.
- SQLite-specific query planner behavior.
- Single-machine benchmarking.
- Warmed-up rather than cold-cache measurements.
- Index storage and write overhead are not benchmarked.
- Performance measurements vary between environments.

## Future Improvements

- PostgreSQL and MySQL support.
- Concurrent workload benchmarking.
- Index storage and write performance analysis.
- Automated performance regression detection.
- Interactive benchmark visualization.

## Development Documentation

See DEVELOPMENT.md for architecture decisions, implementation
details, AI-assisted development, and validation methodology.
