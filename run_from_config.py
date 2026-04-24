#!/usr/bin/env python3
"""RUN FROM CONFIG FILE"""
import sys
from pathlib import Path
from engine.simulator import SimulationEngine
from tools.diagnostics import StabilityMonitor
from tools.probes import ProbeArray
from tools.geodesics import GeodesicTracker
from tools.config_loader import load_config_from_json, print_config_summary
from data_io.exporters import DataExporter

def run_from_config(config_file):
    """Run simulation from JSON config"""
    print("="*80)
    print("SPACETIME SIMULATION FROM CONFIG")
    print("="*80)
    
    # Load config
    config = load_config_from_json(config_file)
    print_config_summary(config)
    print()
    
    # Initialize
    sim = SimulationEngine(config)
    monitor = StabilityMonitor(window_size=50)
    probes = ProbeArray()
    geodesics = GeodesicTracker()
    exporter = DataExporter()
    
    # Setup probes from config
    for probe_cfg in config.probe_positions:
        probes.add_probe(probe_cfg['position'], name=probe_cfg['name'])
    
    # Setup geodesics
    if len(sim.particles) >= 2:
        geodesics.add_pair(sim.particles[0], sim.particles[1], "Pair_1-2")
    if len(sim.particles) >= 4:
        geodesics.add_pair(sim.particles[2], sim.particles[3], "Pair_3-4")
    if len(sim.particles) >= 6:
        geodesics.add_pair(sim.particles[4], sim.particles[5], "Pair_5-6")
    
    print("Running simulation...")
    print("-"*80)
    
    for frame in range(config.total_frames):
        sim.step()
        monitor.sample(sim)
        probes.sample_all(sim)
        geodesics.sample_all(sim.time)
        
        if frame % 50 == 0:
            progress = 100 * frame / config.total_frames
            stability = "✓" if monitor.is_stable() else "⚠"
            print(f"Frame {frame:4d}/{config.total_frames} [{progress:5.1f}%] {stability}")
    
    print("-"*80)
    print("✓ Complete")
    
    monitor.print_summary()
    
    if config.export_data:
        exporter.export_stability_csv(monitor)
        exporter.export_metadata_json(monitor, config)
        if len(probes.probes) > 0:
            exporter.export_probe_data_csv(probes)
        if len(geodesics.pairs) > 0:
            exporter.export_geodesic_data_csv(geodesics)
    
    verdict = monitor.get_verdict()
    print(f"\nVERDICT: {verdict['status']}")
    return sim, monitor, probes, geodesics, exporter

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 run_from_config.py <config.json>")
        print("Example: python3 run_from_config.py configs/default.json")
        sys.exit(1)
    
    config_file = sys.argv[1]
    if not Path(config_file).exists():
        print(f"Error: Config file not found: {config_file}")
        sys.exit(1)
    
    run_from_config(config_file)
