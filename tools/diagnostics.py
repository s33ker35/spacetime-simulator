#!/usr/bin/env python3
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
        details_str = '\n'.join(details_text)
        ax4.text(0.5, 0.4, details_str, ha='center', va='center', fontsize=11, family='monospace', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        ax4.text(0.5, 0.05, f"Frames: {len(self.time)}", ha='center', va='center', fontsize=10, style='italic')
        plt.tight_layout()
        return fig
    
    def print_summary(self):
        print("\n" + "="*60)
        print("STABILITY MONITOR SUMMARY")
        print("="*60)
        verdict = self.get_verdict()
        print(f"Status: {verdict['status']}")
        print(f"Frames analyzed: {len(self.time)}")
        print(f"Time span: {self.time[0]:.3f} - {self.time[-1]:.3f} s")
        print("\nMetrics:")
        for key, val in verdict['details'].items():
            print(f"  {key}: {val}")
        print("="*60 + "\n")
