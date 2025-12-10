#include <iostream>
#include <omp.h>
#include <atomic>
#include <iomanip>
#include <fstream>
#include <vector>
#include <string>
#include <cstring>
#include "LockStack.h"
#include "LockFreeStack.h"

struct BenchmarkResult {
    std::string implementation;
    int threads;
    double time_seconds;
    double throughput_mops;
    double speedup;
};

template<typename StackType>
void runCorrectnessTest(const std::string& stack_name, int num_threads, int items_per_thread) {
    StackType stack;
    std::atomic<int> total_popped(0);
    int total_pushed = num_threads * items_per_thread;
    
    std::cout << "\n=== CORRECTNESS TEST: " << stack_name << " ===" << std::endl;
    std::cout << "Threads: " << num_threads << std::endl;
    std::cout << "Items per thread: " << items_per_thread << std::endl;
    std::cout << "Total items to push: " << total_pushed << std::endl;
    
    // Push phase
    #pragma omp parallel num_threads(num_threads)
    {
        int thread_id = omp_get_thread_num();
        int start_value = thread_id * items_per_thread;
        
        for (int i = 0; i < items_per_thread; i++) {
            stack.push(start_value + i);
        }
    }
    
    // Pop phase
    #pragma omp parallel num_threads(num_threads)
    {
        while (true) {
            auto value = stack.pop();
            if (!value.has_value()) {
                break;
            }
            total_popped.fetch_add(1);
        }
    }
    
    // Verify correctness
    bool is_empty = stack.isEmpty();
    bool correct = (total_popped == total_pushed) && is_empty;
    
    std::cout << "Total popped: " << total_popped << std::endl;
    std::cout << "Stack empty: " << (is_empty ? "Yes" : "No") << std::endl;
    std::cout << "Result: " << (correct ? "PASSED ✓" : "FAILED ✗") << std::endl;
}

template<typename StackType>
BenchmarkResult runPerformanceBenchmark(const std::string& stack_name, int num_threads, int total_operations) {
    StackType stack;
    
    // Pre-populate with some initial items to avoid empty stack issues
    int initial_items = 1000;
    for (int i = 0; i < initial_items; i++) {
        stack.push(i);
    }
    
    // Warm-up phase (10% of operations)
    int warmup_ops = total_operations / 10;
    #pragma omp parallel num_threads(num_threads)
    {
        int ops_per_thread = warmup_ops / num_threads;
        for (int i = 0; i < ops_per_thread; i++) {
            if (i % 2 == 0) {
                stack.push(i);
            } else {
                stack.pop();
            }
        }
    }
    
    // Ensure we have some items in stack before benchmark
    while (!stack.isEmpty() && stack.pop().has_value());
    for (int i = 0; i < initial_items; i++) {
        stack.push(i);
    }
    
    // Timed benchmark
    double start_time = omp_get_wtime();
    
    #pragma omp parallel num_threads(num_threads)
    {
        int ops_per_thread = total_operations / num_threads;
        
        for (int i = 0; i < ops_per_thread; i++) {
            // 50/50 push/pop using simple alternation
            if (i % 2 == 0) {
                stack.push(i);
            } else {
                stack.pop();
            }
        }
    }
    
    double end_time = omp_get_wtime();
    double elapsed = end_time - start_time;
    
    // Calculate metrics
    double throughput = (total_operations / elapsed) / 1000000.0; // Mops/s
    
    BenchmarkResult result;
    result.implementation = stack_name;
    result.threads = num_threads;
    result.time_seconds = elapsed;
    result.throughput_mops = throughput;
    result.speedup = 0.0; // Will be calculated later
    
    return result;
}

void writeCSVHeader(std::ofstream& file) {
    file << "Implementation,Threads,Time(s),Throughput(Mops/s),Speedup\n";
}

void writeCSVRow(std::ofstream& file, const BenchmarkResult& result) {
    file << result.implementation << ","
         << result.threads << ","
         << std::fixed << std::setprecision(6) << result.time_seconds << ","
         << std::fixed << std::setprecision(3) << result.throughput_mops << ","
         << std::fixed << std::setprecision(2) << result.speedup << "\n";
}

void printBenchmarkTable(const std::vector<BenchmarkResult>& results) {
    std::cout << "\n=== PERFORMANCE BENCHMARK RESULTS ===" << std::endl;
    std::cout << std::string(85, '=') << std::endl;
    std::cout << std::left << std::setw(20) << "Implementation"
              << std::right << std::setw(10) << "Threads"
              << std::setw(15) << "Time(s)"
              << std::setw(20) << "Throughput(Mops/s)"
              << std::setw(20) << "Speedup" << std::endl;
    std::cout << std::string(85, '-') << std::endl;
    
    for (const auto& result : results) {
        std::cout << std::left << std::setw(20) << result.implementation
                  << std::right << std::setw(10) << result.threads
                  << std::setw(15) << std::fixed << std::setprecision(6) << result.time_seconds
                  << std::setw(20) << std::fixed << std::setprecision(3) << result.throughput_mops
                  << std::setw(20) << std::fixed << std::setprecision(2) << result.speedup << "x"
                  << std::endl;
    }
    std::cout << std::string(85, '=') << std::endl;
}

int main(int argc, char* argv[]) {
    // Parse command-line arguments
    bool run_correctness = true;
    bool run_performance = true;
    int total_operations = 1000000;
    std::string csv_filename = "results.csv";
    
    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--correctness") == 0) {
            run_performance = false;
        } else if (strcmp(argv[i], "--performance") == 0) {
            run_correctness = false;
        } else if (strcmp(argv[i], "--ops") == 0 && i + 1 < argc) {
            total_operations = std::stoi(argv[++i]);
        } else if (strcmp(argv[i], "--csv") == 0 && i + 1 < argc) {
            csv_filename = argv[++i];
        }
    }
    
    std::cout << "========================================" << std::endl;
    std::cout << "Lock-Free Stack Performance Analysis" << std::endl;
    std::cout << "========================================" << std::endl;
    std::cout << "OpenMP Version: " << _OPENMP << std::endl;
    std::cout << "Max threads available: " << omp_get_max_threads() << std::endl;
    
    // Run correctness tests
    if (run_correctness) {
        runCorrectnessTest<LockStack>("LockStack", 4, 10000);
        runCorrectnessTest<LockFreeStack>("LockFreeStack", 4, 10000);
    }
    
    // Run performance benchmarks
    if (run_performance) {
        std::vector<int> thread_counts = {1, 2, 4, 8, 16};
        std::vector<BenchmarkResult> all_results;
        
        std::cout << "\n=== RUNNING PERFORMANCE BENCHMARKS ===" << std::endl;
        std::cout << "Total operations per test: " << total_operations << std::endl;
        std::cout << "Operation mix: 50% push, 50% pop" << std::endl;
        
        // Baseline times for speedup calculation
        double lock_baseline = 0.0;
        double lockfree_baseline = 0.0;
        
        for (int threads : thread_counts) {
            std::cout << "\nBenchmarking with " << threads << " thread(s)..." << std::endl;
            
            // Test LockStack
            auto lock_result = runPerformanceBenchmark<LockStack>("LockStack", threads, total_operations);
            if (threads == 1) lock_baseline = lock_result.time_seconds;
            lock_result.speedup = lock_baseline / lock_result.time_seconds;
            all_results.push_back(lock_result);
            
            // Test LockFreeStack
            auto lockfree_result = runPerformanceBenchmark<LockFreeStack>("LockFreeStack", threads, total_operations);
            if (threads == 1) lockfree_baseline = lockfree_result.time_seconds;
            lockfree_result.speedup = lockfree_baseline / lockfree_result.time_seconds;
            all_results.push_back(lockfree_result);
        }
        
        // Print results table
        printBenchmarkTable(all_results);
        
        // Write CSV file
        std::ofstream csv_file(csv_filename);
        if (csv_file.is_open()) {
            writeCSVHeader(csv_file);
            for (const auto& result : all_results) {
                writeCSVRow(csv_file, result);
            }
            csv_file.close();
            std::cout << "\nResults saved to: " << csv_filename << std::endl;
        } else {
            std::cerr << "Error: Could not open CSV file for writing." << std::endl;
        }
    }
    
    return 0;
}
