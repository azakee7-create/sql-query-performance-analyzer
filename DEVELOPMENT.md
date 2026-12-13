# Development Log

## 1. Problem Definition

Database queries can become inefficient as datasets grow.
This project investigates how database indexing affects
query execution time and execution plans while preserving
query correctness.

## 2. Engineering Requirements

- Generate reproducible synthetic datasets.
- Establish an unoptimized performance baseline.
- Benchmark multiple SQL query patterns.
- Implement targeted indexing strategies.
- Measure performance improvements.
- Validate query result correctness.
- Generate machine-readable reports.
- Provide automated tests and continuous integration.

## 3. Architecture Decisions

### Modular Architecture

Database operations, benchmarking, optimization, reporting,
and application orchestration are implemented in separate
modules to improve maintainability and testability.

### SQLite

SQLite was selected to provide a lightweight relational
database environment without requiring external database
infrastructure.

### Reproducible Dataset Generation

A fixed random seed allows equivalent datasets to be
generated across benchmark executions.

Generator-based record creation reduces unnecessary
memory consumption during dataset population.

### Monetary Representation

Transaction amounts are stored as integer cents to avoid
floating-point precision issues.

### Benchmarking Methodology

Python's perf_counter provides high-resolution elapsed
time measurements.

Multiple timed executions and warm-up queries reduce
dependence on individual execution measurements.

The benchmark captures average, median, minimum, maximum,
and standard deviation statistics.

### Index Selection

Four indexes were selected to optimize five query patterns.

A composite customer and transaction date index supports
both customer lookup and ordered transaction history,
avoiding a redundant customer-only index.

A covering index supports category aggregation without
requiring retrieval of the underlying table records.

### Result Validation

Matching row counts alone cannot guarantee query correctness.

The application compares query results using collections.Counter
to preserve duplicate counts while ignoring unspecified
result ordering.

Explicit transaction history ordering is validated separately
through automated tests.

## 4. Implementation Milestones

1. Initialize the local Git repository.
2. Implement SQLite database operations.
3. Generate and verify 100,000 synthetic transactions.
4. Implement the query benchmarking engine.
5. Capture baseline performance measurements.
6. Implement database indexing strategies.
7. Capture optimized performance measurements.
8. Implement CSV and JSON reporting.
9. Integrate the automated application workflow.
10. Implement and execute 31 automated tests.
11. Document benchmark results and limitations.
12. Configure continuous integration.

Incremental Git commits record completed implementation
milestones throughout development.

## 5. AI-Assisted Development

ChatGPT assisted with architecture planning, implementation,
test design, performance analysis, and documentation.

Generated code was implemented locally and validated through
incremental execution, observed benchmark results, and
automated testing.

Performance measurements were obtained from actual local
application execution rather than generated estimates.

## 6. Performance Analysis

The initial unoptimized benchmarks identified full table
scans across all five query patterns.

Execution plans also identified temporary B-tree operations
for transaction history sorting and category aggregation.

After indexing, the execution plans demonstrated indexed
searches and covering index usage.

The final documented benchmark demonstrated a combined
execution time reduction of 62.05%, with a maximum observed
query speedup of 83.78x.

All five query result sets remained consistent.

## 7. Engineering Observations

### Benchmark Variability

Separate benchmark executions produced different timing
measurements despite equivalent dataset configurations.

This demonstrates the influence of caching, hardware,
operating system scheduling, and background activity.

### Query Selectivity

Customer-specific queries demonstrated substantial
performance improvements because relatively few records
matched the filtering criteria.

Queries returning thousands of records demonstrated
smaller improvements because result retrieval remained
a significant component of execution time.

### Index Tradeoffs

Indexes can improve read performance but introduce
additional storage and write maintenance costs.

This implementation evaluates read performance only.

## 8. Automated Testing

The project contains 31 automated tests:

- Database operations: 11
- Benchmarking: 5
- Optimization: 11
- Reporting: 4

Tests use isolated temporary databases and smaller
synthetic datasets.

Performance calculations are tested without requiring
hardware-dependent execution time thresholds.

The local automated test suite completed successfully.

## 9. Continuous Integration

GitHub Actions provides automated validation using
an Ubuntu runner and Python 3.14.

The workflow performs:

- Repository checkout.
- Python environment configuration.
- Syntax validation.
- Automated unit testing.
- End-to-end application smoke testing.

## 10. Known Limitations

- Synthetic workload distribution.
- SQLite-specific optimization behavior.
- Single-machine performance measurements.
- No concurrent database workload testing.
- No index storage or write overhead measurements.
- Generated benchmark artifacts are overwritten on each run.

## 11. Potential Extensions

- Additional relational database engines.
- Configurable query workloads.
- Concurrent query benchmarking.
- Index maintenance cost analysis.
- Performance regression tracking.
- Interactive performance dashboards.
