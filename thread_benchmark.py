
import os
import sys
import time
import csv
import statistics
from concurrent.futures import ThreadPoolExecutor

# Experiment configuration
TASK_COUNT = 8
CPU_ITERATIONS = 2_000_000
IO_DELAY = 0.5
REPEATS = 5
WORKER_COUNTS = [1, 2, 4, 8]


def cpu_bound_task(task_id):
    """Perform a fixed computational workload."""
    total = 0

    for i in range(CPU_ITERATIONS):
        total += i * i

    return total


def io_bound_task(task_id):
    """Simulate waiting for an external I/O operation."""
    time.sleep(IO_DELAY)
    return task_id


def execute_tasks(task, workers):
    """Execute identical tasks sequentially or concurrently."""
    start = time.perf_counter()

    if workers == 1:
        results = [task(i) for i in range(TASK_COUNT)]
    else:
        with ThreadPoolExecutor(max_workers=workers) as executor:
            results = list(
                executor.map(task, range(TASK_COUNT))
            )

    elapsed = time.perf_counter() - start

    return elapsed, results


def run_experiment(name, task):
    print(f"\n{'=' * 65}")
    print(f"EXPERIMENT: {name}")
    print(f"{'=' * 65}")

    records = []
    summary = []

    # Untimed reference execution for correctness checking
    _, expected_results = execute_tasks(task, 1)

    baseline = None

    for workers in WORKER_COUNTS:
        timings = []

        mode = (
            "Sequential"
            if workers == 1
            else f"{workers} Threads"
        )

        print(f"\nMode: {mode}")

        for run in range(1, REPEATS + 1):
            elapsed, results = execute_tasks(task, workers)

            # Verify identical results across execution modes
            assert results == expected_results, "Result mismatch"

            timings.append(elapsed)

            records.append([
                name, mode, workers, run, elapsed
            ])

            print(f"Run {run}: {elapsed:.6f} seconds")

        average = statistics.mean(timings)
        deviation = statistics.stdev(timings)

        if workers == 1:
            baseline = average

        speedup = baseline / average

        summary.append([
            name,
            mode,
            workers,
            average,
            min(timings),
            max(timings),
            deviation,
            speedup
        ])

        print(f"Average: {average:.6f} seconds")
        print(f"Standard deviation: {deviation:.6f}")
        print(f"Speedup: {speedup:.3f}x")
        print("Correctness check: PASSED")

    return records, summary


def main():
    print("=" * 65)
    print("THREADBENCH")
    print("Python Multithreading Performance Investigator")
    print("=" * 65)

    print(f"Python version: {sys.version.split()[0]}")
    print(f"Implementation: {sys.implementation.name}")
    print(f"Logical processors: {os.cpu_count()}")
    print(f"Tasks per run: {TASK_COUNT}")
    print(f"CPU iterations per task: {CPU_ITERATIONS:,}")
    print(f"Simulated I/O delay: {IO_DELAY} seconds")
    print(f"Repeats per configuration: {REPEATS}")

    all_records = []
    all_summaries = []

    experiments = [
        ("CPU-bound", cpu_bound_task),
        ("Simulated I/O-bound", io_bound_task)
    ]

    for name, task in experiments:
        records, summary = run_experiment(name, task)

        all_records.extend(records)
        all_summaries.extend(summary)

    with open("raw_results.csv", "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Workload",
            "Mode",
            "Workers",
            "Run",
            "Time_seconds"
        ])

        writer.writerows(all_records)

    with open("summary_results.csv", "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Workload",
            "Mode",
            "Workers",
            "Average_seconds",
            "Minimum_seconds",
            "Maximum_seconds",
            "Standard_deviation",
            "Speedup"
        ])

        writer.writerows(all_summaries)

    print("\n" + "=" * 65)
    print("FINAL PERFORMANCE SUMMARY")
    print("=" * 65)

    print(
        f"{'Workload':<22}"
        f"{'Mode':<15}"
        f"{'Average (s)':>12}"
        f"{'Speedup':>12}"
    )

    for row in all_summaries:
        print(
            f"{row[0]:<22}"
            f"{row[1]:<15}"
            f"{row[3]:>12.6f}"
            f"{row[7]:>11.3f}x"
        )

    print("\nAll correctness checks passed.")
    print("Results saved to:")
    print("  raw_results.csv")
    print("  summary_results.csv")


if __name__ == "__main__":
    main()
