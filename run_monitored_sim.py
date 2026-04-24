#!/usr/bin/env python3
"""MONITORED SPACETIME SIMULATION"""
import sys
import matplotlib.pyplot as plt
from engine.simulator import SimulationEngine, Config
from tools.diagnostics import StabilityMonitor
from data_io.exporters import DataExporter

def run_monitored_simulation(export_data=True, show_diagnostics=True, diagnostic_update_interval=20):
    print("="*80)
    print("MONITORED SPACETIME SIMULATION v3.1")
    print("="*80)
    config = Config()
    sim = SimulationEngine(config)
    monitor = StabilityMonitor(window_size=50)
    exporter = DataExporter()
    print(f"\nConfiguration:")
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
    print("✓ Simulation complete\n")
    if show_diagnostics:
        diag_fig.clear()
        monitor.plot(fig=diag_fig)
        plt.ioff()
        diag_path = exporter.output_dir / f"diagnostics_{exporter.timestamp}.png"
        diag_fig.savefig(diag_path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved diagnostic plot → {diag_path}\n")
    monitor.print_summary()
    if export_data:
        exporter.export_stability_csv(monitor)
        exporter.export_metadata_json(monitor, config)
    verdict = monitor.get_verdict()
    verdict_symbols = {'STABLE': '✓', 'MARGINAL': '⚠', 'UNSTABLE': '✗', 'FAILED': '✗✗'}
    symbol = verdict_symbols.get(verdict['status'], '?')
    print("\n" + "="*80)
    print(f"FINAL VERDICT: {symbol} {verdict['status']}")
    print("="*80 + "\n")
    if show_diagnostics:
        plt.show()
    return sim, monitor, exporter

if __name__ == "__main__":
    export = "--no-export" not in sys.argv
    diagnostics = "--no-diagnostics" not in sys.argv
    sim, monitor, exporter = run_monitored_simulation(export_data=export, show_diagnostics=diagnostics)
