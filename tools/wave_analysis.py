#!/usr/bin/env python3
"""
WAVE ENERGY ANALYSIS
FFT-based frequency decomposition and energy tracking
"""
import numpy as np
from scipy import signal, fft

class WaveAnalyzer:
    """Analyze gravitational wave energy and frequencies"""
    def __init__(self, sample_rate=1.0):
        self.sample_rate = sample_rate
        self.time = []
        self.field_energy = []
        self.wave_amplitude = []
        self.dominant_frequency = []
    
    def sample(self, sim):
        """Sample current field state"""
        self.time.append(sim.time)
        
        # Total field energy (proxy for wave energy)
        energy = sim.field.get_field_energy()
        self.field_energy.append(energy)
        
        # Wave amplitude (field variance)
        amplitude = np.sqrt(sim.field.get_field_variance())
        self.wave_amplitude.append(amplitude)
        
        # Frequency analysis (need enough samples)
        if len(self.field_energy) > 32:
            freq = self._compute_dominant_frequency()
            self.dominant_frequency.append(freq)
        else:
            self.dominant_frequency.append(0.0)
    
    def _compute_dominant_frequency(self):
        """FFT to find dominant frequency"""
        # Use last 32 samples for rolling FFT
        signal_window = np.array(self.field_energy[-32:])
        
        # Remove DC component
        signal_window = signal_window - np.mean(signal_window)
        
        # Apply window function
        window = np.hanning(len(signal_window))
        signal_window = signal_window * window
        
        # FFT
        freqs = fft.fftfreq(len(signal_window), d=1.0/self.sample_rate)
        fft_vals = np.abs(fft.fft(signal_window))
        
        # Find dominant frequency (ignore DC)
        positive_freqs = freqs[1:len(freqs)//2]
        positive_fft = fft_vals[1:len(fft_vals)//2]
        
        if len(positive_fft) > 0:
            dominant_idx = np.argmax(positive_fft)
            return abs(positive_freqs[dominant_idx])
        return 0.0
    
    def get_frequency_spectrum(self):
        """Compute full frequency spectrum of field energy"""
        if len(self.field_energy) < 8:
            return None, None
        
        signal_data = np.array(self.field_energy)
        signal_data = signal_data - np.mean(signal_data)
        
        # FFT
        freqs = fft.fftfreq(len(signal_data), d=1.0/self.sample_rate)
        fft_vals = np.abs(fft.fft(signal_data))
        
        # Return positive frequencies only
        positive_mask = freqs > 0
        return freqs[positive_mask], fft_vals[positive_mask]
    
    def get_total_wave_energy(self):
        """Integrate wave energy over time"""
        if len(self.field_energy) == 0:
            return 0.0
        return np.trapz(self.field_energy, self.time)
    
    def get_peak_amplitude(self):
        """Maximum wave amplitude observed"""
        if len(self.wave_amplitude) == 0:
            return 0.0
        return max(self.wave_amplitude)
    
    def get_data(self):
        """Return all wave analysis data"""
        return {
            'time': self.time,
            'field_energy': self.field_energy,
            'wave_amplitude': self.wave_amplitude,
            'dominant_frequency': self.dominant_frequency,
            'total_energy': self.get_total_wave_energy(),
            'peak_amplitude': self.get_peak_amplitude()
        }

class TimeDilationTracker:
    """Track time dilation at different positions"""
    def __init__(self):
        self.probes = []  # List of (position, name, dilation_history)
    
    def add_probe(self, position, name="Clock"):
        """Add a clock at specified position"""
        self.probes.append({
            'position': np.array(position),
            'name': name,
            'time': [],
            'dilation_factor': [],
            'proper_time': 0.0
        })
    
    def sample(self, sim):
        """Calculate time dilation at each probe location"""
        for probe in self.probes:
            x, y = int(probe['position'][0]), int(probe['position'][1])
            
            # Bounds check
            if not (0 <= x < sim.config.resolution and 0 <= y < sim.config.resolution):
                continue
            
            # Approximate time dilation from field height
            # In GR: dt_proper = dt_coordinate * sqrt(1 - 2GM/rc^2)
            # Here we use field height as proxy for potential
            field_height = sim.field.Z_bottom[y, x]
            
            # Simplified dilation factor (stronger field = slower time)
            # This is a proxy - real GR would use full metric
            dilation = 1.0 / (1.0 + abs(field_height) * 0.01)
            
            probe['time'].append(sim.time)
            probe['dilation_factor'].append(dilation)
            probe['proper_time'] += dilation * sim.config.dt
    
    def get_data(self):
        """Return all time dilation data"""
        return [{
            'name': p['name'],
            'position': p['position'].tolist(),
            'time': p['time'],
            'dilation_factor': p['dilation_factor'],
            'proper_time': p['proper_time']
        } for p in self.probes]
