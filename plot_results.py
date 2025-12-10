#!/usr/bin/env python3
"""
Reads results.csv and creates three comparison charts.
"""

import sys
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

def set_publication_style():
    plt.style.use('seaborn-v0_8-darkgrid')
    plt.rcParams['figure.figsize'] = (10, 6)
    plt.rcParams['font.size'] = 12
    plt.rcParams['axes.labelsize'] = 14
    plt.rcParams['axes.titlesize'] = 16
    plt.rcParams['legend.fontsize'] = 12
    plt.rcParams['xtick.labelsize'] = 11
    plt.rcParams['ytick.labelsize'] = 11

def plot_throughput_comparison(df):
    fig, ax = plt.subplots(figsize=(12, 7))
    
    # Prepare data
    lock_data = df[df['Implementation'] == 'LockStack']
    lockfree_data = df[df['Implementation'] == 'LockFreeStack']
    
    threads = lock_data['Threads'].values
    x = np.arange(len(threads))
    width = 0.35
    
    # Create bars
    bars1 = ax.bar(x - width/2, lock_data['Throughput(Mops/s)'].values, 
                   width, label='LockStack', color='#3498db', alpha=0.8)
    bars2 = ax.bar(x + width/2, lockfree_data['Throughput(Mops/s)'].values, 
                   width, label='LockFreeStack', color='#e74c3c', alpha=0.8)
    
    # Labels and formatting
    ax.set_xlabel('Number of Threads', fontweight='bold')
    ax.set_ylabel('Throughput (Million ops/sec)', fontweight='bold')
    ax.set_title('Performance Comparison: Lock-Based vs Lock-Free Stack', 
                 fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(threads)
    ax.legend(loc='upper right')
    ax.grid(True, alpha=0.3, axis='y')
    
    # Add value labels on bars
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.2f}',
                   ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    plt.savefig('throughput_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Generated: throughput_comparison.png")
    plt.close()

def plot_speedup_comparison(df):
    fig, ax = plt.subplots(figsize=(12, 7))
    
    # Prepare data
    lock_data = df[df['Implementation'] == 'LockStack']
    lockfree_data = df[df['Implementation'] == 'LockFreeStack']
    
    threads = lock_data['Threads'].values
    
    # Plot lines
    ax.plot(threads, lock_data['Speedup'].values, 'o-', 
            linewidth=2.5, markersize=8, label='LockStack', color='#3498db')
    ax.plot(threads, lockfree_data['Speedup'].values, 's-', 
            linewidth=2.5, markersize=8, label='LockFreeStack', color='#e74c3c')
    
    # Ideal speedup (linear)
    ideal_speedup = threads / threads[0]
    ax.plot(threads, ideal_speedup, '--', 
            linewidth=2, label='Ideal Speedup', color='#2ecc71', alpha=0.7)
    
    # Labels and formatting
    ax.set_xlabel('Number of Threads', fontweight='bold')
    ax.set_ylabel('Speedup (relative to 1 thread)', fontweight='bold')
    ax.set_title('Scalability Analysis: Speedup vs Thread Count', 
                 fontweight='bold', pad=20)
    ax.legend(loc='upper left')
    ax.grid(True, alpha=0.3)
    ax.set_xticks(threads)
    
    # Add horizontal line at speedup=1
    ax.axhline(y=1.0, color='gray', linestyle=':', linewidth=1, alpha=0.5)
    
    plt.tight_layout()
    plt.savefig('speedup_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Generated: speedup_comparison.png")
    plt.close()

def plot_performance_ratio(df):
    fig, ax = plt.subplots(figsize=(12, 7))
    
    # Calculate ratio
    lock_data = df[df['Implementation'] == 'LockStack']
    lockfree_data = df[df['Implementation'] == 'LockFreeStack']
    
    threads = lock_data['Threads'].values
    ratio = lockfree_data['Throughput(Mops/s)'].values / lock_data['Throughput(Mops/s)'].values
    
    # Create bar chart
    colors = ['#e74c3c' if r > 1.0 else '#3498db' for r in ratio]
    bars = ax.bar(threads, ratio, color=colors, alpha=0.7, edgecolor='black', linewidth=1.5)
    
    # Add value labels
    for i, (thread, r) in enumerate(zip(threads, ratio)):
        ax.text(thread, r + 0.1, f'{r:.2f}x', 
               ha='center', va='bottom', fontweight='bold', fontsize=11)
    
    # Reference line at ratio=1
    ax.axhline(y=1.0, color='gray', linestyle='--', linewidth=2, 
               label='Equal Performance', alpha=0.7)
    
    # Labels and formatting
    ax.set_xlabel('Number of Threads', fontweight='bold')
    ax.set_ylabel('Performance Ratio (LockFree / LockStack)', fontweight='bold')
    ax.set_title('Lock-Free Advantage: Relative Performance Improvement', 
                 fontweight='bold', pad=20)
    ax.set_xticks(threads)
    ax.legend(loc='upper left')
    ax.grid(True, alpha=0.3, axis='y')
    
    # Annotate regions
    ax.text(threads[-1], 1.5, 'Lock-Free\nFaster', 
           ha='center', fontsize=12, color='#e74c3c', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('performance_ratio.png', dpi=300, bbox_inches='tight')
    print("✓ Generated: performance_ratio.png")
    plt.close()


def main():
    # Get input file
    csv_file = sys.argv[1] if len(sys.argv) > 1 else 'results.csv'
    
    print(f"\n📈 Lock-Free Stack Visualization Generator")
    print(f"{'='*60}")
    print(f"Reading data from: {csv_file}\n")
    
    try:
        # Read CSV
        df = pd.read_csv(csv_file)
        print(f"✓ Loaded {len(df)} data points")
        
        # Validate columns
        required_cols = ['Implementation', 'Threads', 'Throughput(Mops/s)', 'Speedup']
        if not all(col in df.columns for col in required_cols):
            print(f"❌ Error: CSV must contain columns: {required_cols}")
            return 1
        
        # Set style
        set_publication_style()
        
        # Generate charts
        print("\nGenerating charts...")
        plot_throughput_comparison(df)
        plot_speedup_comparison(df)
        plot_performance_ratio(df)
        
                
        print("✅ All charts generated successfully!")
        
        return 0
        
    except FileNotFoundError:
        print(f"❌ Error: Could not find '{csv_file}'")
        print("   Run the benchmark first: ./stack_benchmark")
        return 1
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main())
