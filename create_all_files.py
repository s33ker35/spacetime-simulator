#!/usr/bin/env python3

diagnostics_code = '''#!/usr/bin/env python3
"""STABILITY MONITOR"""
import numpy as np
import matplotlib.pyplot as plt
from collections import deque

class StabilityMonitor:
    def __init__(self, window_size=50):
        self.window_size = window_size
        self.time = []
        self.total_energy = []
        self.field_variance = []
        self.max_velocity = []
        self.bounds_ok = []
        self.nan_count = []
        self.inf_count = []
        self.energy_window = deque(maxlen=window_size)
        self.initial_energy = None
        self.initial_variance = None
    
    def sample(self, sim):
        self.time.append(sim.time)
        energy = sim.get_total_energy()
        self.total_energy.append(energy)
        self.energy_window.append(energy)
        if self.initial_energy is None:
            self.initial_energy = energy
        variance = sim.field.get_field_variance()
        self.field_variance.append(variance)
        if self.initial_variance is None:
            self.initial_variance = variance
        max_vel = sim.get_max_velocity()
        self.max_velocity.append(max_vel)
        bounds = sim.check_bounds()
        self.bounds_ok.append(bounds)
        has_errors = sim.field.has_numerical_errors()
        nan_cnt = 1 if has_errors and np.any(np.isnan(sim.field.Z_bottom)) else 0
        inf_cnt = 1 if has_errors and np.any(np.isinf(sim.field.Z_bottom)) else 0
        self.nan_count.append(nan_cnt)
        self.inf_count.append(inf_cnt)
    
    def get_energy_drift_percent(self):
        if self.initial_energy is None or len(self.total_energy) == 0:
            return 0.0
        current = self.total_energy[-1]
        return 100.0 * abs(current - self.initial_energy) / abs(self.initial_energy)
    
    def is_stable(self, energy_threshold=5.0, velocity_threshold=10.0):
        energy_drift = self.get_energy_drift_percent()
        if energy_drift > energy_threshold:
            return False
        if len(self.max_velocity) > 0 and self.max_velocity[-1] > velocity_threshold:
            return False
        if sum(self.nan_count) > 0 or sum(self.inf_count) > 0:
            return False
        if len(self.bounds_ok) > 0 and not self.bounds_ok[-1]:
            return False
        return True
    
    def get_verdict(self):
        verdict = {'status': 'STABLE', 'details': {}}
        energy_drift = self.get_energy_drift_percent()
        verdict['details']['energy_drift_pct'] = round(energy_drift, 3)
        if energy_drift > 10.0:
            verdict['status'] = 'UNSTABLE'
            verdict['details']['energy_issue'] = 'Severe drift (>10%)'
        elif energy_drift > 5.0:
            verdict['status'] = 'MARGINAL'
            verdict['details']['energy_issue'] = 'Moderate drift (5-10%)'
        if len(self.max_velocity) > 0:
            max_v = max(self.max_velocity)
            verdict['details']['max_velocity'] = round(max_v, 3)
            if max_v > 10.0:
                verdict['status'] = 'UNSTABLE'
                verdict['details']['velocity_issue'] = 'Runaway velocities'
        total_nan = sum(self.nan_count)
        total_inf = sum(self.inf_count)
        verdict['details']['nan_errors'] = total_nan
        verdict['details']['inf_errors'] = total_inf
        if total_nan > 0 or total_inf > 0:
            verdict['status'] = 'FAILED'
            verdict['details']['numerical_issue'] = 'NaN/Inf detected'
        bounds_violations = sum(1 for b in self.bounds_ok if not b)
        verdict['details']['bounds_violations'] = bounds_violations
        if bounds_violations > 10:
            verdict['status'] = 'MARGINAL'
            verdict['details']['bounds_issue'] = 'Particles escaping'
        return verdict
    
    def plot(self, fig=None):
        if fig is None:
            fig = plt.figure(figsize=(14, 10))
        fig.patch.set_facecolor('white')
        ax1 = plt.subplot(2, 2, 1)
        if len(self.time) > 0:
            energy_drift_pct = [100 * abs(e - self.initial_energy) / abs(self.initial_energy) for e in self.total_energy]
            ax1.plot(self.time, energy_drift_pct, 'b-', linewidth=2)
            ax1.axhline(y=5.0, color='orange', linestyle='--', label='Warning (5%)')
            ax1.axhline(y=10.0, color='red', linestyle='--', label='Critical (10%)')
            ax1.set_xlabel('Time (s)', fontsize=12)
            ax1.set_ylabel('Energy Drift (%)', fontsize=12)
            ax1.set_title('Energy Conservation', fontsize=14, fontweight='bold')
            ax1.grid(True, alpha=0.3)
            ax1.legend()
        ax2 = plt.subplot(2, 2, 2)
        if len(self.time) > 0:
            ax2.plot(self.time, self.field_variance, 'g-', linewidth=2)
            ax2.set_xlabel('Time (s)', fontsize=12)
            ax2.set_ylabel('Variance', fontsize=12)
            ax2.set_title('Field Fluctuations', fontsize=14, fontweight='bold')
            ax2.grid(True, alpha=0.3)
        ax3 = plt.subplot(2, 2, 3)
        if len(self.time) > 0:
            ax3.plot(self.time, self.max_velocity, 'r-', linewidth=2)
            ax3.axhline(y=10.0, color='red', linestyle='--', label='Critical')
            ax3.set_xlabel('Time (s)', fontsize=12)
            ax3.set_ylabel('Max Velocity', fontsize=12)
            ax3.set_title('Velocity Bounds', fontsize=14, fontweight='bold')
            ax3.grid(True, alpha=0.3)
            ax3.legend()
        ax4 = plt.subplot(2, 2, 4)
        ax4.axis('off')
        verdict = self.get_verdict()
        status_color = {'STABLE': 'green', 'MARGINAL': 'orange', 'UNSTABLE': 'red', 'FAILED': 'darkred'}
        color = status_color.get(verdict['status'], 'black')
        ax4.text(0.5, 0.8, verdict['status'], ha='center', va='center', fontsize=28, fontweight='bold', color=color, bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.5))
        details_text = []
        for key, val in verdict['details'].items():
            details_text.append(f"{key}: {val}")
        details_str = '\\n'.join(details_text)
        ax4.text(0.5, 0.4, details_str, ha='center', va='center', fontsize=11, family='monospace', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        ax4.text(0.5, 0.05, f"Frames: {len(self.time)}", ha='center', va='center', fontsize=10, style='italic')
        plt.tight_layout()
        return fig
    
    def print_summary(self):
        print("\\n" + "="*60)
        print("STABILITY MONITOR SUMMARY")
        print("="*60)
        verdict = self.get_verdict()
        print(f"Status: {verdict['status']}")
        print(f"Frames analyzed: {len(self.time)}")
        print(f"Time span: {self.time[0]:.3f} - {self.time[-1]:.3f} s")
        print("\\nMetrics:")
        for key, val in verdict['details'].items():
            print(f"  {key}: {val}")
        print("="*60 + "\\n")
'''

with open('tools/diagnostics.py', 'w') as f:
    f.write(diagnostics_code)
print("✓ Created tools/diagnostics.py")

exporters_code = '''#!/usr/bin/env python3
"""DATA EXPORT SYSTEM"""
import json
import csv
from pathlib import Path
from datetime import datetime

class DataExporter:
    def __init__(self, output_dir="experiments/outputs"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def export_stability_csv(self, monitor, filename=None):
        if filename is None:
            filename = f"stability_{self.timestamp}.csv"
        filepath = self.output_dir / filename
        rows = []
        for i in range(len(monitor.time)):
            if monitor.initial_energy is not None:
                energy_drift = 100 * abs(monitor.total_energy[i] - monitor.initial_energy) / abs(monitor.initial_energy)
            else:
                energy_drift = 0.0
            row = {
                'frame': i,
                'time': round(monitor.time[i], 6),
                'total_energy': round(monitor.total_energy[i], 6),
                'energy_drift_pct': round(energy_drift, 6),
                'field_variance': round(monitor.field_variance[i], 6),
                'max_velocity': round(monitor.max_velocity[i], 6),
                'nan_count': monitor.nan_count[i],
                'inf_count': monitor.inf_count[i],
                'bounds_ok': monitor.bounds_ok[i]
            }
            rows.append(row)
        with open(filepath, 'w', newline='') as f:
            if rows:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
        print(f"✓ Exported stability data → {filepath}")
        return filepath
    
    def export_metadata_json(self, monitor, config, filename=None):
        if filename is None:
            filename = f"metadata_{self.timestamp}.json"
        filepath = self.output_dir / filename
        verdict = monitor.get_verdict()
        metadata = {
            'simulation': {'name': 'DUAL-LAYER Spacetime v3.1', 'timestamp': self.timestamp, 'frames': len(monitor.time), 'duration_seconds': monitor.time[-1] if monitor.time else 0.0},
            'config': {'resolution': config.resolution, 'dt': config.dt, 'total_frames': config.total_frames, 'height_scale': config.height_scale, 'num_test_particles': config.num_test_particles},
            'stability': {'verdict': verdict['status'], 'details': verdict['details']},
            'statistics': {'initial_energy': monitor.initial_energy, 'final_energy': monitor.total_energy[-1] if monitor.total_energy else None, 'mean_energy_drift_pct': round(monitor.get_energy_drift_percent(), 3), 'max_velocity_observed': round(max(monitor.max_velocity), 3) if monitor.max_velocity else 0.0, 'total_nan_errors': sum(monitor.nan_count), 'total_inf_errors': sum(monitor.inf_count), 'bounds_violations': sum(1 for b in monitor.bounds_ok if not b)}
        }
        with open(filepath, 'w') as f:
            json.dump(metadata, f, indent=2)
        print(f"✓ Exported metadata → {filepath}")
        return filepath
'''

with open('io/exporters.py', 'w') as f:
    f.write(exporters_code)
print("✓ Created io/exporters.py")

runner_code = '''#!/usr/bin/env python3
"""MONITORED SPACETIME SIMULATION"""
import sys
import matplotlib.pyplot as plt
from engine.simulator import SimulationEngine, Config
from tools.diagnostics import StabilityMonitor
from io.exporters import DataExporter

def run_monitored_simulation(export_data=True, show_diagnostics=True, diagnostic_update_interval=20):
    print("="*80)
    print("MONITORED SPACETIME SIMULATION v3.1")
    print("="*80)
    config = Config()
    sim = SimulationEngine(config)
    monitor = StabilityMonitor(window_size=50)
    exporter = DataExporter()
    print(f"\\nConfiguration:")
    print(f"  Resolution: {config.resolution}x{config.resolution}")
    print(f"  Timestep: {config.dt} s")
    print(f"  Total frames: {config.total_frames}")
    print(f"  Test particles: {config.num_test_particles}")
    print()
    diag_fig = None
    if show_diagnostics:
        diag_fig = plt.figure(figsize=(14, 10))
        plt.ion()
    print("Running simulation...")
    print("-"*80)
    for frame in range(config.total_frames):
        sim.step()
        monitor.sample(sim)
        if show_diagnostics and frame % diagnostic_update_interval == 0:
            diag_fig.clear()
            monitor.plot(fig=diag_fig)
            plt.pause(0.01)
        if frame % 50 == 0:
            progress = 100 * frame / config.total_frames
            stability = "✓" if monitor.is_stable() else "⚠"
            print(f"Frame {frame:4d}/{config.total_frames} [{progress:5.1f}%] {stability}")
    print("-"*80)
    print("✓ Simulation complete\\n")
    if show_diagnostics:
        diag_fig.clear()
        monitor.plot(fig=diag_fig)
        plt.ioff()
        diag_path = exporter.output_dir / f"diagnostics_{exporter.timestamp}.png"
        diag_fig.savefig(diag_path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved diagnostic plot → {diag_path}\\n")
    monitor.print_summary()
    if export_data:
        exporter.export_stability_csv(monitor, config)
        exporter.export_metadata_json(monitor, config)
    verdict = monitor.get_verdict()
    verdict_symbols = {'STABLE': '✓', 'MARGINAL': '⚠', 'UNSTABLE': '✗', 'FAILED': '✗✗'}
    symbol = verdict_symbols.get(verdict['status'], '?')
    print("\\n" + "="*80)
    print(f"FINAL VERDICT: {symbol} {verdict['status']}")
    print("="*80 + "\\n")
    if show_diagnostics:
        plt.show()
    return sim, monitor, exporter

if __name__ == "__main__":
    export = "--no-export" not in sys.argv
    diagnostics = "--no-diagnostics" not in sys.argv
    sim, monitor, exporter = run_monitored_simulation(export_data=export, show_diagnostics=diagnostics)
'''

with open('run_monitored_sim.py', 'w') as f:
    f.write(runner_code)
print("✓ Created run_monitored_sim.py")

test_code = '''#!/usr/bin/env python3
"""VALIDATION TEST"""
import numpy as np
from engine.simulator import SimulationEngine, Config
from tools.diagnostics import StabilityMonitor

def test_stable_config():
    print("\\n" + "="*60)
    print("TEST 1: Stable Configuration")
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
    assert verdict['status'] in ['STABLE', 'MARGINAL'], f"Default config should be stable, got {verdict['status']}"
    assert verdict['details']['energy_drift_pct'] < 20.0, f"Energy drift too high: {verdict['details']['energy_drift_pct']:.3f}%"
    print("✓ TEST PASSED\\n")

def run_all_tests():
    print("\\n" + "="*60)
    print("STABILITY MONITOR VALIDATION SUITE")
    print("="*60)
    try:
        test_stable_config()
        print("="*60)
        print("✓ ALL TESTS PASSED")
        print("="*60 + "\\n")
        return True
    except AssertionError as e:
        print(f"\\n✗ TEST FAILED: {e}\\n")
        return False
    except Exception as e:
        print(f"\\n✗ UNEXPECTED ERROR: {e}\\n")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
'''

with open('tests/test_stability.py', 'w') as f:
    f.write(test_code)
print("✓ Created tests/test_stability.py")

print("\\n✅ ALL FILES CREATED!")
