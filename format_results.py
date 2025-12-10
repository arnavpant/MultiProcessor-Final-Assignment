#!/usr/bin/env python3
import sys
import csv

def print_separator(char='=', length=70):
    print(char * length)

def format_for_excel(csv_file='results.csv'):
    print("\n" + "="*70)
    print("FORMATTED DATA FOR EXCEL/GOOGLE SHEETS")
    print("="*70)
    
    try:
        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            data = list(reader)
        
        # Separate by implementation
        lock_data = [row for row in data if row['Implementation'] == 'LockStack']
        lockfree_data = [row for row in data if row['Implementation'] == 'LockFreeStack']
        
        # Table 1: Throughput Comparison
        print("\n📊 TABLE 1: THROUGHPUT COMPARISON (Copy to Excel)")
        print("-" * 70)
        print("Threads\tLockStack (Mops/s)\tLockFreeStack (Mops/s)\tRatio")
        print("-" * 70)
        
        for lock, lockfree in zip(lock_data, lockfree_data):
            threads = lock['Threads']
            lock_tp = float(lock['Throughput(Mops/s)'])
            lockfree_tp = float(lockfree['Throughput(Mops/s)'])
            ratio = lockfree_tp / lock_tp
            print(f"{threads}\t{lock_tp:.3f}\t\t\t{lockfree_tp:.3f}\t\t\t{ratio:.2f}")
        
        # Table 2: Speedup Comparison
        print("\n📈 TABLE 2: SPEEDUP COMPARISON (Copy to Excel)")
        print("-" * 70)
        print("Threads\tLockStack Speedup\tLockFreeStack Speedup\tIdeal Speedup")
        print("-" * 70)
        
        base_threads = int(lock_data[0]['Threads'])
        for i, (lock, lockfree) in enumerate(zip(lock_data, lockfree_data)):
            threads = int(lock['Threads'])
            lock_speedup = float(lock['Speedup'])
            lockfree_speedup = float(lockfree['Speedup'])
            ideal = threads / base_threads
            print(f"{threads}\t{lock_speedup:.2f}\t\t\t{lockfree_speedup:.2f}\t\t\t{ideal:.2f}")
        
        # Table 3: Performance Summary
        print("\n💡 TABLE 3: KEY STATISTICS")
        print("-" * 70)
        
        max_threads = int(lock_data[-1]['Threads'])
        lock_max_tp = float(lock_data[-1]['Throughput(Mops/s)'])
        lockfree_max_tp = float(lockfree_data[-1]['Throughput(Mops/s)'])
        improvement = (lockfree_max_tp / lock_max_tp - 1) * 100
        
        print(f"Maximum Thread Count: {max_threads}")
        print(f"LockStack Throughput @ {max_threads} threads: {lock_max_tp:.3f} Mops/s")
        print(f"LockFreeStack Throughput @ {max_threads} threads: {lockfree_max_tp:.3f} Mops/s")
        print(f"Performance Ratio: {lockfree_max_tp/lock_max_tp:.2f}x")
        print(f"Improvement: {improvement:.1f}%")
        
        # Find crossover point
        print("\n🎯 CROSSOVER ANALYSIS")
        print("-" * 70)
        for lock, lockfree in zip(lock_data, lockfree_data):
            threads = lock['Threads']
            lock_tp = float(lock['Throughput(Mops/s)'])
            lockfree_tp = float(lockfree['Throughput(Mops/s)'])
            if lockfree_tp > lock_tp:
                print(f"Lock-Free becomes faster at: {threads} threads")
                print(f"  LockStack: {lock_tp:.3f} Mops/s")
                print(f"  LockFreeStack: {lockfree_tp:.3f} Mops/s")
                break
        else:
            if float(lock_data[0]['Throughput(Mops/s)']) > float(lockfree_data[0]['Throughput(Mops/s)']):
                print("Lock-Free is slower than Lock-Based across all thread counts tested")
            else:
                print("Lock-Free is faster than Lock-Based across all thread counts tested")
        
        print("\n" + "="*70)
        print("INSTRUCTIONS FOR CREATING CHARTS")
        print("="*70)
        print("""
1. COPY TABLE 1 or TABLE 2 above (select and copy with Ctrl+C)

2. OPEN Excel or Google Sheets

3. PASTE the data (Ctrl+V)

4. SELECT the pasted data

5. INSERT CHART:
   - For Throughput: Select "Clustered Column Chart" or "Bar Chart"
   - For Speedup: Select "Line Chart" or "Line with Markers"
   
6. FORMAT THE CHART:
   - Add axis labels: "Number of Threads" (X), "Throughput (Mops/s)" or "Speedup" (Y)
   - Add chart title: "Lock-Free vs Lock-Based Stack Performance"
   - Add legend
   - Enable gridlines
   - Use distinct colors (Blue for LockStack, Red for LockFreeStack)

7. For speedup chart: Add ideal speedup line
   - Manually add the "Ideal Speedup" column values
   - Format as dashed line
""")
        
        print("="*70 + "\n")
        
        return 0
        
    except FileNotFoundError:
        print(f"❌ Error: Could not find '{csv_file}'")
        print("   Run the benchmark first: ./stack_benchmark")
        return 1
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1

def main():
    csv_file = sys.argv[1] if len(sys.argv) > 1 else 'results.csv'
    return format_for_excel(csv_file)

if __name__ == '__main__':
    sys.exit(main())
