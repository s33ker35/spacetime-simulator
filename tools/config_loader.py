#!/usr/bin/env python3
"""CONFIG LOADER - Load scenarios from JSON"""
import json
from pathlib import Path
from engine.simulator import Config

def load_config_from_json(filepath):
    """Load simulation config from JSON file"""
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    # Create Config object
    config = Config()
    
    # Apply simulation settings
    sim = data.get('simulation', {})
    config.resolution = sim.get('resolution', 64)
    config.dt = sim.get('dt', 0.016)
    config.total_frames = sim.get('total_frames', 400)
    config.num_test_particles = sim.get('num_test_particles', 8)
    
    # Store metadata
    config.scenario_name = data.get('name', 'Unnamed')
    config.scenario_description = data.get('description', '')
    
    # Store probe config
    config.probe_positions = data.get('probes', [])
    
    # Store output settings
    output = data.get('output', {})
    config.export_data = output.get('export_data', True)
    config.show_diagnostics = output.get('show_diagnostics', True)
    config.update_interval = output.get('update_interval', 20)
    
    return config

def list_available_configs(config_dir="configs"):
    """List all JSON configs in directory"""
    config_path = Path(config_dir)
    if not config_path.exists():
        return []
    return sorted(config_path.glob("*.json"))

def print_config_summary(config):
    """Print config details"""
    print(f"\nScenario: {config.scenario_name}")
    print(f"Description: {config.scenario_description}")
    print(f"Resolution: {config.resolution}x{config.resolution}")
    print(f"Timestep: {config.dt} s")
    print(f"Frames: {config.total_frames}")
    print(f"Particles: {config.num_test_particles}")
    print(f"Probes: {len(config.probe_positions)}")
