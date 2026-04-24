#!/usr/bin/env python3
"""
SPACETIME PROBES
Instruments for measuring local field properties
"""
import numpy as np

class CurvatureProbe:
    """Measures local spacetime curvature at a fixed point"""
    def __init__(self, position, name="Probe"):
        self.position = np.array(position)  # (x, y, z)
        self.name = name
        self.time = []
        self.curvature = []
        self.field_height = []
    
    def sample(self, sim):
        """Sample field at probe location"""
        x, y = int(self.position[0]), int(self.position[1])
        
        # Bounds check
        if not (0 <= x < sim.config.resolution and 0 <= y < sim.config.resolution):
            return
        
        # Sample field height
        height = sim.field.Z_bottom[y, x]
        self.field_height.append(height)
        
        # Estimate curvature (second derivative proxy)
        if x > 0 and x < sim.config.resolution - 1 and y > 0 and y < sim.config.resolution - 1:
            # Simple 2nd derivative approximation
            d2x = sim.field.Z_bottom[y, x+1] - 2*sim.field.Z_bottom[y, x] + sim.field.Z_bottom[y, x-1]
            d2y = sim.field.Z_bottom[y+1, x] - 2*sim.field.Z_bottom[y, x] + sim.field.Z_bottom[y-1, x]
            curv = abs(d2x) + abs(d2y)
        else:
            curv = 0.0
        
        self.curvature.append(curv)
        self.time.append(sim.time)
    
    def get_data(self):
        """Return probe data as dict"""
        return {
            'name': self.name,
            'position': self.position.tolist(),
            'time': self.time,
            'curvature': self.curvature,
            'field_height': self.field_height
        }

class ProbeArray:
    """Collection of probes for multi-point monitoring"""
    def __init__(self):
        self.probes = []
    
    def add_probe(self, position, name=None):
        """Add a probe at specified position"""
        if name is None:
            name = f"Probe_{len(self.probes)+1}"
        probe = CurvatureProbe(position, name)
        self.probes.append(probe)
        return probe
    
    def sample_all(self, sim):
        """Sample all probes"""
        for probe in self.probes:
            probe.sample(sim)
    
    def get_all_data(self):
        """Return data from all probes"""
        return [probe.get_data() for probe in self.probes]
