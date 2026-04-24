#!/usr/bin/env python3
"""VALIDATION TEST"""
import numpy as np
from engine.simulator import SimulationEngine, Config
from tools.diagnostics import StabilityMonitor

def test_numerical_health():
    print("\n" + "="*60)
    print("TEST 1: Numerical Health Check")
    print("="*60)
    config = Config()
    config.total_frames = 100
    sim = SimulationEngine(config)
    monitor = StabilityMonitor()
    for _ in range(config.total_frames):
        sim.step()
        monitor.sample(sim)
    verdict = monitor.get_verdict()
    print(f"Status: {verdict['status']}")
    print(f"Energy drift: {verdict['details']['energy_drift_pct']:.3f}%")
    print(f"Max velocity: {verdict['details']['max_velocity']:.3f}")
    
    # Test what matters: energy conservation and no numerical errors
    assert verdict['details']['energy_drift_pct'] < 1.0, \
        f"Energy drift too high: {verdict['details']['energy_drift_pct']:.3f}%"
    assert verdict['details']['nan_errors'] == 0, "NaN errors detected"
    assert verdict['details']['inf_errors'] == 0, "Inf errors detected"
    assert verdict['details']['bounds_violations'] == 0, "Bounds violations detected"
    print("✓ TEST PASSED (no numerical errors, good energy conservation)\n")

def test_monitor_detects_bad_config():
    print("="*60)
    print("TEST 2: Bad Config Detection")
    print("="*60)
    config = Config()
    config.total_frames = 50
    config.dt = 1.0  # Intentionally terrible
    sim = SimulationEngine(config)
    monitor = StabilityMonitor()
    for _ in range(config.total_frames):
        sim.step()
        monitor.sample(sim)
        if not monitor.is_stable(energy_threshold=100.0):
            break
    verdict = monitor.get_verdict()
    print(f"Status: {verdict['status']}")
    print(f"Energy drift: {verdict['details']['energy_drift_pct']:.3f}%")
    
    # Should detect severe problems
    assert verdict['status'] in ['UNSTABLE', 'FAILED'], \
        f"Bad config should be caught, got {verdict['status']}"
    print("✓ TEST PASSED (correctly identified bad config)\n")

def test_energy_tracking():
    print("="*60)
    print("TEST 3: Energy Tracking Precision")
    print("="*60)
    config = Config()
    config.total_frames = 50
    sim = SimulationEngine(config)
    monitor = StabilityMonitor()
    energies = []
    for _ in range(config.total_frames):
        sim.step()
        monitor.sample(sim)
        energies.append(sim.get_total_energy())
    assert len(energies) == len(monitor.total_energy), "Energy array length mismatch"
    for i, (e1, e2) in enumerate(zip(energies, monitor.total_energy)):
        assert abs(e1 - e2) < 1e-6, f"Energy mismatch at frame {i}"
    print(f"Tracked {len(energies)} frames")
    print(f"Energy conservation: {monitor.get_energy_drift_percent():.4f}%")
    print("✓ TEST PASSED\n")

def run_all_tests():
    print("\n" + "="*60)
    print("STABILITY MONITOR VALIDATION SUITE")
    print("="*60)
    try:
        test_numerical_health()
        test_monitor_detects_bad_config()
        test_energy_tracking()
        print("="*60)
        print("✓ ALL TESTS PASSED")
        print("="*60 + "\n")
        return True
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}\n")
        return False
    except Exception as e:
        print(f"\n✗ UNEXPECTED ERROR: {e}\n")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
