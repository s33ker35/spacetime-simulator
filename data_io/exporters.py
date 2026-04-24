#!/usr/bin/env python3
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

    def export_probe_data_csv(self, probe_array, filename=None):
        """Export probe array data to CSV"""
        if filename is None:
            filename = f"probes_{self.timestamp}.csv"
        filepath = self.output_dir / filename
        
        import csv
        all_data = probe_array.get_all_data()
        
        if not all_data or not all_data[0]['time']:
            print("⚠ No probe data to export")
            return None
        
        # Write CSV with all probes
        with open(filepath, 'w', newline='') as f:
            # Create headers
            headers = ['frame', 'time']
            for probe_data in all_data:
                headers.append(f"{probe_data['name']}_curvature")
                headers.append(f"{probe_data['name']}_height")
            
            writer = csv.writer(f)
            writer.writerow(headers)
            
            # Write data rows
            num_frames = len(all_data[0]['time'])
            for i in range(num_frames):
                row = [i, all_data[0]['time'][i]]
                for probe_data in all_data:
                    row.append(probe_data['curvature'][i])
                    row.append(probe_data['field_height'][i])
                writer.writerow(row)
        
        print(f"✓ Exported probe data → {filepath}")
        return filepath

    def export_geodesic_data_csv(self, tracker, filename=None):
        """Export geodesic deviation data to CSV"""
        if filename is None:
            filename = f"geodesics_{self.timestamp}.csv"
        filepath = self.output_dir / filename
        
        import csv
        all_data = tracker.get_all_data()
        
        if not all_data or not all_data[0]['time']:
            print("⚠ No geodesic data to export")
            return None
        
        with open(filepath, 'w', newline='') as f:
            headers = ['frame', 'time']
            for pair_data in all_data:
                headers.append(f"{pair_data['name']}_separation")
                headers.append(f"{pair_data['name']}_rel_velocity")
            
            writer = csv.writer(f)
            writer.writerow(headers)
            
            num_frames = len(all_data[0]['time'])
            for i in range(num_frames):
                row = [i, all_data[0]['time'][i]]
                for pair_data in all_data:
                    row.append(pair_data['separation'][i])
                    row.append(pair_data['relative_velocity'][i])
                writer.writerow(row)
        
        print(f"✓ Exported geodesic data → {filepath}")
        return filepath

    def export_wave_data_csv(self, analyzer, filename=None):
        """Export wave analysis data to CSV"""
        if filename is None:
            filename = f"wave_analysis_{self.timestamp}.csv"
        filepath = self.output_dir / filename
        
        import csv
        data = analyzer.get_data()
        
        if not data['time']:
            print("⚠ No wave data to export")
            return None
        
        with open(filepath, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['frame', 'time', 'field_energy', 'wave_amplitude', 'dominant_frequency'])
            
            for i, t in enumerate(data['time']):
                writer.writerow([
                    i,
                    t,
                    data['field_energy'][i],
                    data['wave_amplitude'][i],
                    data['dominant_frequency'][i]
                ])
        
        print(f"✓ Exported wave analysis → {filepath}")
        return filepath
    
    def export_time_dilation_csv(self, tracker, filename=None):
        """Export time dilation data to CSV"""
        if filename is None:
            filename = f"time_dilation_{self.timestamp}.csv"
        filepath = self.output_dir / filename
        
        import csv
        all_data = tracker.get_data()
        
        if not all_data or not all_data[0]['time']:
            print("⚠ No time dilation data to export")
            return None
        
        with open(filepath, 'w', newline='') as f:
            headers = ['frame', 'time']
            for probe_data in all_data:
                headers.append(f"{probe_data['name']}_dilation")
            
            writer = csv.writer(f)
            writer.writerow(headers)
            
            num_frames = len(all_data[0]['time'])
            for i in range(num_frames):
                row = [i, all_data[0]['time'][i]]
                for probe_data in all_data:
                    row.append(probe_data['dilation_factor'][i])
                writer.writerow(row)
        
        print(f"✓ Exported time dilation → {filepath}")
        return filepath
