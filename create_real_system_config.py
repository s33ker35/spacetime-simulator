#!/usr/bin/env python3
"""Generate simulation configs from real exoplanet systems"""
import json
from tools.real_data import ExoplanetDataLoader

def create_config_from_real_system(system_name, output_file=None):
    """Generate JSON config from real NASA data"""
    
    loader = ExoplanetDataLoader()
    
    # Load real system
    real_system = loader.load_system(system_name)
    if not real_system:
        print(f"Failed to load {system_name}")
        return
    
    # Convert to simulation units
    sim_system = loader.convert_to_simulation_units(real_system, scale_factor=8.0)
    
    # Create config
    config = {
        'name': f"{system_name} (Real Data)",
        'description': f"Real exoplanet system from NASA archive: {len(sim_system['bodies'])-1} planets",
        'data_source': 'NASA Exoplanet Archive',
        'citation': 'https://exoplanetarchive.ipac.caltech.edu',
        'simulation': {
            'resolution': 64,
            'dt': 0.016,
            'total_frames': 600,
            'num_test_particles': 4
        },
        'real_system': real_system,
        'sim_bodies': sim_system['bodies'],
        'probes': [
            {'position': [32, 32, 0], 'name': 'Center'}
        ],
        'output': {
            'export_data': True,
            'show_diagnostics': False,
            'update_interval': 30
        }
    }
    
    # Save
    if output_file is None:
        output_file = f"configs/real_{system_name.replace(' ', '_').lower()}.json"
    
    with open(output_file, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"✓ Created: {output_file}")
    print(f"  System: {system_name}")
    print(f"  Bodies: {len(sim_system['bodies'])}")
    print(f"  Star mass: {real_system['star']['mass']:.2f} M☉")
    for body in sim_system['bodies'][1:]:
        if 'real_data' in body:
            rd = body['real_data']
            print(f"  • {body['name']}: {rd['semimajor_au']:.3f} AU, {rd['period_days']:.1f} days")

if __name__ == "__main__":
    import sys
    
    loader = ExoplanetDataLoader()
    available = loader.get_available_systems()
    
    if len(sys.argv) > 1:
        system_name = sys.argv[1]
    else:
        print("Available systems:")
        for i, name in enumerate(available, 1):
            print(f"  {i}. {name}")
        print(f"\nUsage: python3 {sys.argv[0]} <system_name>")
        print(f"Example: python3 {sys.argv[0]} TRAPPIST-1")
        sys.exit(0)
    
    create_config_from_real_system(system_name)
