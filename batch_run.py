#!/usr/bin/env python3
"""BATCH RUNNER - Run multiple configs"""
import sys
from pathlib import Path
from tools.config_loader import list_available_configs
from run_from_config import run_from_config

def batch_run(pattern="configs/*.json"):
    """Run all matching config files"""
    configs = sorted(Path(".").glob(pattern))
    
    if not configs:
        print(f"No configs found matching: {pattern}")
        return
    
    print("="*80)
    print(f"BATCH RUN: {len(configs)} scenarios")
    print("="*80)
    
    results = []
    for i, config_file in enumerate(configs, 1):
        print(f"\n[{i}/{len(configs)}] Running: {config_file.name}")
        print("-"*80)
        try:
            sim, monitor, probes, geodesics, exporter = run_from_config(str(config_file))
            verdict = monitor.get_verdict()
            results.append({
                'config': config_file.name,
                'status': verdict['status'],
                'energy_drift': verdict['details']['energy_drift_pct'],
                'frames': len(monitor.time)
            })
        except Exception as e:
            print(f"ERROR: {e}")
            results.append({
                'config': config_file.name,
                'status': 'FAILED',
                'error': str(e)
            })
    
    # Summary
    print("\n" + "="*80)
    print("BATCH RESULTS SUMMARY")
    print("="*80)
    for r in results:
        if 'error' in r:
            print(f"✗ {r['config']}: {r['status']} - {r['error']}")
        else:
            symbol = {'STABLE': '✓', 'MARGINAL': '⚠', 'UNSTABLE': '✗', 'FAILED': '✗✗'}.get(r['status'], '?')
            print(f"{symbol} {r['config']}: {r['status']} (drift: {r['energy_drift']:.3f}%, frames: {r['frames']})")
    print("="*80)

if __name__ == "__main__":
    pattern = sys.argv[1] if len(sys.argv) > 1 else "configs/*.json"
    batch_run(pattern)
