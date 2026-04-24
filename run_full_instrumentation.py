#!/usr/bin/env python3
"""ULTIMATE INSTRUMENTED SIMULATION - ALL DIAGNOSTICS"""
import sys
import matplotlib.pyplot as plt
from engine.simulator import SimulationEngine, Config
from tools.diagnostics import StabilityMonitor
from tools.probes import ProbeArray
from tools.geodesics import GeodesicTracker
from data_io.exporters import DataExporter

def run_full_instrumentation(export_data=True, show_diagnostics=True, update_interval=20):
    print("="*80)
    print("ULTIMATE INSTRUMENTED SPACETIME SIMULATION v4.0")
    print("="*80)
    config = Config()
    sim = SimulationEngine(config)
    monitor = StabilityMonitor(window_size=50)
    probes = ProbeArray()
    geodesics = GeodesicTracker()
    exporter = DataExporter()
    probes.add_probe([32, 32, 0], name="Center")
    probes.add_probe([16, 32, 0], name="West")
    probes.add_probe([48, 32, 0], name="East")
    probes.add_probe([32, 16, 0], name="North")
    probes.add_probe([32, 48, 0], name="South")
    if len(sim.particles) >= 2:
        geodesics.add_pair(sim.particles[0], sim.particles[1], "Pair_1-2")
    if len(sim.particles) >= 4:
        geodesics.add_pair(sim.particles[2], sim.particles[3], "Pair_3-4")
    if len(sim.particles) >= 6:
        geodesics.add_pair(sim.particles[4], sim.particles[5], "Pair_5-6")
    print(f"Configuration:")
    print(f"  Resolution: {config.resolution}x{config.resolution}")
    print(f"  Timestep: {config.dt} s")
    print(f"  Total frames: {config.total_frames}")
    print(f"  Curvature probes: {len(probes.probes)}")
    print(f"  Geodesic pairs: {len(geodesics.pairs)}")
    print()
    diag_fig = None
    if show_diagnostics:
        diag_fig = plt.figure(figsize=(18, 14))
        plt.ion()
    print("Running full instrumentation...")
    print("-"*80)
    for frame in range(config.total_frames):
        sim.step()
        monitor.sample(sim)
        probes.sample_all(sim)
        geodesics.sample_all(sim.time)
        if show_diagnostics and frame % update_interval == 0:
            diag_fig.clear()
            ax1 = plt.subplot(4, 2, 1)
            if len(monitor.time) > 0:
                energy_drift = [100 * abs(e - monitor.initial_energy) / abs(monitor.initial_energy) for e in monitor.total_energy]
                ax1.plot(monitor.time, energy_drift, 'b-', linewidth=2)
                ax1.set_ylabel('Energy Drift (%)')
                ax1.set_title('Energy Conservation', fontweight='bold')
                ax1.grid(True, alpha=0.3)
            ax2 = plt.subplot(4, 2, 2)
            if len(monitor.time) > 0:
                ax2.plot(monitor.time, monitor.max_velocity, 'r-', linewidth=2)
                ax2.set_ylabel('Max Velocity')
                ax2.set_title('Velocity Bounds', fontweight='bold')
                ax2.grid(True, alpha=0.3)
            ax3 = plt.subplot(4, 1, 2)
            for probe in probes.probes:
                if len(probe.time) > 0:
                    ax3.plot(probe.time, probe.curvature, linewidth=2, label=probe.name)
            ax3.set_ylabel('Curvature')
            ax3.set_title('Curvature Probes', fontweight='bold')
            ax3.legend(loc='upper right', fontsize=8)
            ax3.grid(True, alpha=0.3)
            ax4 = plt.subplot(4, 1, 3)
            for probe in probes.probes:
                if len(probe.time) > 0:
                    ax4.plot(probe.time, probe.field_height, linewidth=2, label=probe.name, alpha=0.7)
            ax4.set_ylabel('Field Height')
            ax4.set_title('Field Height at Probes', fontweight='bold')
            ax4.legend(loc='upper right', fontsize=8)
            ax4.grid(True, alpha=0.3)
            ax5 = plt.subplot(4, 1, 4)
            for pair in geodesics.pairs:
                if len(pair.time) > 0:
                    ax5.plot(pair.time, pair.separation, linewidth=2, label=pair.name)
            ax5.set_xlabel('Time (s)')
            ax5.set_ylabel('Separation')
            ax5.set_title('Geodesic Deviation (Tidal Forces)', fontweight='bold')
            ax5.legend(loc='upper right', fontsize=8)
            ax5.grid(True, alpha=0.3)
            plt.tight_layout()
            plt.pause(0.01)
        if frame % 50 == 0:
            progress = 100 * frame / config.total_frames
            stability = "✓" if monitor.is_stable() else "⚠"
            print(f"Frame {frame:4d}/{config.total_frames} [{progress:5.1f}%] {stability}")
    print("-"*80)
    print("✓ Simulation complete")
    if show_diagnostics:
        diag_path = exporter.output_dir / f"diagnostics_full_{exporter.timestamp}.png"
        diag_fig.savefig(diag_path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved → {diag_path}")
        plt.ioff()
    monitor.print_summary()
    if export_data:
        exporter.export_stability_csv(monitor)
        exporter.export_metadata_json(monitor, config)
        exporter.export_probe_data_csv(probes)
        exporter.export_geodesic_data_csv(geodesics)
    verdict = monitor.get_verdict()
    print(f"VERDICT: {verdict['status']}")
    print(f"Probes: {len(probes.probes)} × {len(probes.probes[0].time)}")
    print(f"Geodesics: {len(geodesics.pairs)} × {len(geodesics.pairs[0].time) if geodesics.pairs else 0}")
    if show_diagnostics:
        plt.show()
    return sim, monitor, probes, geodesics, exporter

if __name__ == "__main__":
    export = "--no-export" not in sys.argv
    diagnostics = "--no-diagnostics" not in sys.argv
    sim, monitor, probes, geodesics, exporter = run_full_instrumentation(export_data=export, show_diagnostics=diagnostics)
