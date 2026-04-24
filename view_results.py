#!/usr/bin/env python3
"""RESULTS VIEWER - Browse past simulation runs"""
import json
from pathlib import Path
from datetime import datetime

def list_results(output_dir="experiments/outputs"):
    """List all past simulation results"""
    output_path = Path(output_dir)
    if not output_path.exists():
        print("No results found")
        return []
    
    # Find all metadata files
    metadata_files = sorted(output_path.glob("metadata_*.json"), reverse=True)
    
    print("="*80)
    print(f"PAST SIMULATION RESULTS ({len(metadata_files)} runs)")
    print("="*80)
    
    results = []
    for i, meta_file in enumerate(metadata_files[:20], 1):  # Show last 20
        with open(meta_file, 'r') as f:
            data = json.load(f)
        
        timestamp = data['simulation']['timestamp']
        verdict = data['stability']['verdict']
        frames = data['simulation']['frames']
        drift = data['stability']['details']['energy_drift_pct']
        
        symbol = {'STABLE': '✓', 'MARGINAL': '⚠', 'UNSTABLE': '✗', 'FAILED': '✗✗'}.get(verdict, '?')
        
        print(f"{i:2d}. {timestamp} {symbol} {verdict:10s} | Frames: {frames:4d} | Drift: {drift:6.3f}%")
        
        results.append({
            'timestamp': timestamp,
            'verdict': verdict,
            'metadata_file': meta_file
        })
    
    print("="*80)
    return results

def view_result_details(timestamp):
    """Show detailed results for a specific run"""
    meta_file = Path(f"experiments/outputs/metadata_{timestamp}.json")
    
    if not meta_file.exists():
        print(f"Results not found for: {timestamp}")
        return
    
    with open(meta_file, 'r') as f:
        data = json.load(f)
    
    print("\n" + "="*80)
    print(f"RESULTS: {timestamp}")
    print("="*80)
    print(f"Name: {data['simulation']['name']}")
    print(f"Frames: {data['simulation']['frames']}")
    print(f"Duration: {data['simulation']['duration_seconds']:.2f} s")
    print(f"\nConfig:")
    print(f"  Resolution: {data['config']['resolution']}")
    print(f"  Timestep: {data['config']['dt']}")
    print(f"  Particles: {data['config']['num_test_particles']}")
    print(f"\nStability: {data['stability']['verdict']}")
    for key, val in data['stability']['details'].items():
        print(f"  {key}: {val}")
    print("="*80)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        view_result_details(sys.argv[1])
    else:
        list_results()
