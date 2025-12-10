# Lock-Free Stack Performance Analysis

## Overview

This project implements and compares two concurrent stack data structures to demonstrate the performance advantages of lock-free algorithms in multi-threaded environments:

1. **LockStack**: A traditional thread-safe stack using OpenMP locks for mutual exclusion
2. **LockFreeStack**: A lock-free stack (Treiber Stack) using atomic Compare-And-Swap (CAS) operations

The project measures correctness and performance across varying thread counts to show how lock-free algorithms can achieve superior scalability and throughput under high contention.

### Project Objectives

- Demonstrate correct concurrent stack implementations
- Compare lock-based vs. lock-free synchronization approaches
- Measure performance metrics: throughput (operations/second) and speedup
- Generate publication-ready data for academic analysis

## Prerequisites

### Required Software

- **g++** with C++17 support (version 7.0 or higher)
- **OpenMP** support (typically included with g++)
- **make** build tool
- Linux environment (tested on Virginia Tech SSH)

## Compilation

### Build the Project

From the project root directory:
```bash
make
```

This will compile the source code with optimization flags (`-O3`) and create the `stack_benchmark` executable.

### Clean Build

To remove compiled files and start fresh:
```bash
make clean
```

## Usage

### Run All Tests (Default)

Run both correctness tests and performance benchmarks:
```bash
./stack_benchmark
```

### Run Correctness Tests Only

Verify thread-safety and data integrity:
```bash
./stack_benchmark --correctness
```

Or use the Makefile target:
```bash
make run-correctness
```

### Run Performance Benchmarks Only

Measure execution time, throughput, and speedup:
```bash
./stack_benchmark --performance
```

Or use the Makefile target:
```bash
make run-performance
```

### Run Everything

```bash
make run-all
```

### Command-Line Options

- `--correctness` - Run only correctness tests
- `--performance` - Run only performance benchmarks
- `--ops <number>` - Set total operations for benchmarks (default: 1,000,000)
- `--csv <filename>` - Specify output CSV filename (default: results.csv)

### Examples

Run benchmarks with 5 million operations:
```bash
./stack_benchmark --performance --ops 5000000
```

Run all tests and save results to custom file:
```bash
./stack_benchmark --csv my_results.csv
```

## Expected Output

### Correctness Test Output

```
=== CORRECTNESS TEST: LockStack ===
Threads: 4
Items per thread: 10000
Total items to push: 40000
Total popped: 40000
Stack empty: Yes
Result: PASSED ✓

=== CORRECTNESS TEST: LockFreeStack ===
Threads: 4
Items per thread: 10000
Total items to push: 40000
Total popped: 40000
Stack empty: Yes
Result: PASSED ✓
```

### Performance Benchmark Output

```
=== PERFORMANCE BENCHMARK RESULTS ===
=====================================================================================
Implementation         Threads        Time(s)  Throughput(Mops/s)             Speedup
-------------------------------------------------------------------------------------
LockStack                    1       0.025501              39.214                1.00x
LockFreeStack                1       0.050343              19.864                1.00x
LockStack                    2       0.138227               7.234                0.18x
LockFreeStack                2       0.133312               7.501                0.38x
...
=====================================================================================

Results saved to: results.csv
```

### CSV Output Format

The `results.csv` file contains:
```csv
Implementation,Threads,Time(s),Throughput(Mops/s),Speedup
LockStack,1,0.025501,39.214,1.00
LockFreeStack,1,0.050343,19.864,1.00
...
```

### Correctness

- **PASSED**: All pushed items were successfully popped, and the stack is empty afterward
- **FAILED**: Data corruption or lost items detected (race condition bug)

### Performance Metrics

1. **Time(s)**: Wall-clock execution time for the benchmark
2. **Throughput (Mops/s)**: Million operations per second (higher is better)
3. **Speedup**: Ratio of single-threaded time to multi-threaded time
   - `Speedup = T₁ / Tₙ`
   - Values > 1.0 indicate parallel speedup
   - Values < 1.0 indicate overhead/contention dominates

### Expected Behavior

- **Single-threaded (1 thread)**: LockStack often faster (less atomic overhead)
- **Low thread counts (2-4)**: Both implementations show contention effects
- **High thread counts (8+)**: LockFreeStack typically scales better
  - Lock-based version degrades due to lock contention
  - Lock-free version maintains throughput despite contention

## Implementation Details

### LockStack

- Uses `omp_lock_t` for mutual exclusion
- Guarantees sequential consistency
- Simple and predictable performance
- Lock contention increases with thread count

### LockFreeStack

- Uses `std::atomic<Node*>` with Compare-And-Swap
- `compare_exchange_weak` in retry loops for push/pop
- Deferred memory reclamation (nodes stored in vector, freed in destructor)
- No blocking - threads always make progress

### Memory Management

The lock-free implementation uses a simple deferred deletion strategy: popped nodes are added to a retired list and deleted in the destructor. This avoids use-after-free bugs while keeping the implementation straightforward for academic purposes. Production systems would use hazard pointers or epoch-based reclamation.

## Testing Strategy

1. **Correctness**: 4 threads each push 10,000 unique values, then 4 threads pop all items
2. **Performance**: Test thread counts [1, 2, 4, 8, 16] with 1M mixed operations (50% push, 50% pop)
3. **Metrics**: Measure wall-clock time, calculate throughput and speedup

## Generating Charts and Figures

The project includes two options for creating visualizations:

### Option 1: Automatic Chart Generation (Recommended if you have matplotlib)

If you have Python plotting libraries installed, use this script to automatically generate publication-ready PNG charts:

```bash
# Install dependencies (if needed)
pip install matplotlib pandas numpy

# Or on VT cluster
module load python
pip install --user matplotlib pandas numpy

# Generate charts
python3 plot_results.py
```
### Option 2: Format Data for Excel/Google Sheets (No dependencies)

If you don't have plotting libraries, use this script to format the data for easy copy-paste into Excel:

```bash
python3 format_results.py
```

### Available Charts (from plot_results.py)

1. **`throughput_comparison.png`**: Bar chart comparing throughput (Mops/s) across thread counts
   - Shows both implementations side-by-side
   - Perfect for demonstrating lock-free advantage at high thread counts

2. **`speedup_comparison.png`**: Line chart showing speedup vs thread count
   - Ideal speedup line (linear) for reference
   - Shows how each implementation scales
   - Highlights where lock contention dominates

3. **`performance_ratio.png`**: Lock-free speedup over lock-based
   - Shows relative performance (LockFree / LockStack ratio)
   - Values > 1.0 indicate lock-free is faster
   - Great for emphasizing the 3-4x advantage at high threads

## References

- Treiber, R.K. (1986). Systems Programming: Coping with Parallelism. IBM Technical Report
- Herlihy, M., & Shavit, N. (2012). The Art of Multiprocessor Programming
- C++17 Atomic Operations: https://en.cppreference.com/w/cpp/atomic/atomic

## Author

Arnav Pant  
Virginia Tech  
December 2025

## License

This project is for academic use.
