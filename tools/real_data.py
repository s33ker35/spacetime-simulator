#!/usr/bin/env python3
"""
REAL DATA LOADER
Load actual astronomical data from public archives
"""
import numpy as np
import requests
import json

class ExoplanetDataLoader:
    """Load real exoplanet system data from NASA"""
    
    @staticmethod
    def load_system(system_name="TRAPPIST-1"):
        """
        Load real exoplanet system from NASA archive via TAP query
        
        Args:
            system_name: Name of planetary system
        
        Returns:
            dict: System parameters with real measurements
        """
        try:
            print(f"📡 Querying NASA Exoplanet Archive for: {system_name}")
            
            # Use NASA TAP service directly
            base_url = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
            
            query = f"""
            SELECT pl_name, pl_orbper, pl_orbsmax, pl_bmasse, pl_rade, 
                   st_mass, st_rad, hostname
            FROM pscomppars
            WHERE hostname LIKE '%{system_name}%'
            """
            
            params = {
                'query': query,
                'format': 'json'
            }
            
            response = requests.get(base_url, params=params, timeout=30)
            
            if response.status_code != 200:
                print(f"⚠ Query failed: {response.status_code}")
                return ExoplanetDataLoader._get_known_system(system_name)
            
            data = response.json()
            
            if not data:
                print(f"⚠ No data found, using built-in database")
                return ExoplanetDataLoader._get_known_system(system_name)
            
            # Parse response
            system = {
                'name': system_name,
                'star': {
                    'mass': float(data[0]['st_mass']) if data[0]['st_mass'] else 1.0,
                    'radius': float(data[0]['st_rad']) if data[0]['st_rad'] else 1.0
                },
                'planets': []
            }
            
            for row in data:
                if row['pl_orbper'] and row['pl_orbsmax']:
                    planet = {
                        'name': row['pl_name'],
                        'period_days': float(row['pl_orbper']),
                        'semimajor_au': float(row['pl_orbsmax']),
                        'mass_earth': float(row['pl_bmasse']) if row['pl_bmasse'] else 1.0,
                        'radius_earth': float(row['pl_rade']) if row['pl_rade'] else 1.0
                    }
                    system['planets'].append(planet)
            
            print(f"✓ Loaded {len(system['planets'])} planets from NASA archive")
            return system
            
        except Exception as e:
            print(f"⚠ API error: {e}")
            print(f"⚠ Falling back to built-in database")
            return ExoplanetDataLoader._get_known_system(system_name)
    
    @staticmethod
    def _get_known_system(system_name):
        """Fallback: Use curated database of well-known systems"""
        
        known_systems = {
            'TRAPPIST-1': {
                'name': 'TRAPPIST-1',
                'star': {'mass': 0.089, 'radius': 0.121},
                'planets': [
                    {'name': 'TRAPPIST-1 b', 'period_days': 1.51, 'semimajor_au': 0.01154, 'mass_earth': 1.02, 'radius_earth': 1.121},
                    {'name': 'TRAPPIST-1 c', 'period_days': 2.42, 'semimajor_au': 0.01580, 'mass_earth': 1.16, 'radius_earth': 1.095},
                    {'name': 'TRAPPIST-1 d', 'period_days': 4.05, 'semimajor_au': 0.02227, 'mass_earth': 0.30, 'radius_earth': 0.784},
                    {'name': 'TRAPPIST-1 e', 'period_days': 6.10, 'semimajor_au': 0.02925, 'mass_earth': 0.77, 'radius_earth': 0.910},
                    {'name': 'TRAPPIST-1 f', 'period_days': 9.21, 'semimajor_au': 0.03849, 'mass_earth': 0.93, 'radius_earth': 1.045},
                    {'name': 'TRAPPIST-1 g', 'period_days': 12.35, 'semimajor_au': 0.04683, 'mass_earth': 1.15, 'radius_earth': 1.129},
                    {'name': 'TRAPPIST-1 h', 'period_days': 18.77, 'semimajor_au': 0.06189, 'mass_earth': 0.33, 'radius_earth': 0.755}
                ]
            },
            'Kepler-90': {
                'name': 'Kepler-90',
                'star': {'mass': 1.2, 'radius': 1.2},
                'planets': [
                    {'name': 'Kepler-90 b', 'period_days': 7.01, 'semimajor_au': 0.074, 'mass_earth': 2.7, 'radius_earth': 1.31},
                    {'name': 'Kepler-90 c', 'period_days': 8.72, 'semimajor_au': 0.089, 'mass_earth': 2.9, 'radius_earth': 1.19},
                    {'name': 'Kepler-90 i', 'period_days': 14.45, 'semimajor_au': 0.107, 'mass_earth': 3.0, 'radius_earth': 1.32},
                    {'name': 'Kepler-90 d', 'period_days': 59.74, 'semimajor_au': 0.32, 'mass_earth': 8.0, 'radius_earth': 2.88},
                    {'name': 'Kepler-90 e', 'period_days': 91.94, 'semimajor_au': 0.42, 'mass_earth': 10.0, 'radius_earth': 2.67},
                    {'name': 'Kepler-90 f', 'period_days': 124.91, 'semimajor_au': 0.48, 'mass_earth': 11.0, 'radius_earth': 2.89},
                    {'name': 'Kepler-90 g', 'period_days': 210.60, 'semimajor_au': 0.71, 'mass_earth': 15.0, 'radius_earth': 8.1},
                    {'name': 'Kepler-90 h', 'period_days': 331.60, 'semimajor_au': 1.01, 'mass_earth': 200, 'radius_earth': 11.3}
                ]
            },
            'Solar System': {
                'name': 'Solar System',
                'star': {'mass': 1.0, 'radius': 1.0},
                'planets': [
                    {'name': 'Mercury', 'period_days': 88, 'semimajor_au': 0.387, 'mass_earth': 0.055, 'radius_earth': 0.383},
                    {'name': 'Venus', 'period_days': 225, 'semimajor_au': 0.723, 'mass_earth': 0.815, 'radius_earth': 0.949},
                    {'name': 'Earth', 'period_days': 365, 'semimajor_au': 1.0, 'mass_earth': 1.0, 'radius_earth': 1.0},
                    {'name': 'Mars', 'period_days': 687, 'semimajor_au': 1.524, 'mass_earth': 0.107, 'radius_earth': 0.532}
                ]
            }
        }
        
        system = known_systems.get(system_name)
        if system:
            print(f"✓ Loaded {len(system['planets'])} planets from built-in database")
            return system
        else:
            print(f"✗ System '{system_name}' not found in database")
            return None
    
    @staticmethod
    def get_available_systems():
        """List available systems"""
        return [
            "TRAPPIST-1",
            "Kepler-90",
            "Solar System"
        ]
    
    @staticmethod
    def convert_to_simulation_units(system, scale_factor=10.0):
        """Convert real AU/days to simulation units"""
        if not system:
            return None
        
        sim_system = {
            'name': system['name'],
            'bodies': []
        }
        
        # Add star at center
        sim_system['bodies'].append({
            'name': system['name'] + ' (Star)',
            'mass': system['star']['mass'],
            'radius': 0,
            'speed': 0,
            'color': 'yellow'
        })
        
        # Add planets
        colors = ['#8B4513', '#CD853F', '#4169E1', '#DC143C', '#FFD700', '#00CED1', '#FF69B4', '#32CD32']
        for i, planet in enumerate(system['planets']):
            radius = planet['semimajor_au'] * scale_factor
            period = planet['period_days'] / 365.25
            speed = (2 * np.pi) / period
            
            sim_system['bodies'].append({
                'name': planet['name'],
                'mass': planet['mass_earth'],
                'radius': radius,
                'speed': speed,
                'color': colors[i % len(colors)],
                'real_data': planet
            })
        
        return sim_system

class LIGODataLoader:
    """Real gravitational wave events"""
    
    @staticmethod
    def get_gw_events():
        return {
            'GW150914': {
                'date': '2015-09-14',
                'type': 'BBH',
                'mass1': 36,
                'mass2': 29,
                'final_mass': 62,
                'distance_mpc': 410,
                'peak_frequency_hz': 250,
                'description': 'First GW detection - binary black hole merger'
            },
            'GW170817': {
                'date': '2017-08-17',
                'type': 'BNS',
                'mass1': 1.46,
                'mass2': 1.27,
                'distance_mpc': 40,
                'peak_frequency_hz': 2000,
                'description': 'Binary neutron star with kilonova'
            }
        }
