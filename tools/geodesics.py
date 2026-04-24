#!/usr/bin/env python3
"""
GEODESIC DEVIATION TRACKER
Measures separation of nearby test particles (tidal forces)
"""
import numpy as np

class GeodesicPair:
    """Tracks separation between two nearby geodesics"""
    def __init__(self, particle1, particle2, name="Pair"):
        self.p1 = particle1
        self.p2 = particle2
        self.name = name
        self.time = []
        self.separation = []
        self.relative_velocity = []
        self.initial_separation = None
    
    def sample(self, sim_time):
        """Measure current separation"""
        sep = np.linalg.norm(self.p1.pos - self.p2.pos)
        
        if self.initial_separation is None:
            self.initial_separation = sep
        
        self.separation.append(sep)
        self.time.append(sim_time)
        
        # Relative velocity
        rel_vel = np.linalg.norm(self.p1.vel - self.p2.vel)
        self.relative_velocity.append(rel_vel)
    
    def get_deviation_rate(self):
        """Calculate rate of separation (tidal force proxy)"""
        if len(self.separation) < 2:
            return 0.0
        return (self.separation[-1] - self.separation[0]) / len(self.separation)
    
    def get_data(self):
        """Return tracking data"""
        return {
            'name': self.name,
            'initial_separation': self.initial_separation,
            'time': self.time,
            'separation': self.separation,
            'relative_velocity': self.relative_velocity,
            'deviation_rate': self.get_deviation_rate()
        }

class GeodesicTracker:
    """Manages multiple geodesic pairs"""
    def __init__(self):
        self.pairs = []
    
    def add_pair(self, p1, p2, name=None):
        """Track a pair of particles"""
        if name is None:
            name = f"Pair_{len(self.pairs)+1}"
        pair = GeodesicPair(p1, p2, name)
        self.pairs.append(pair)
        return pair
    
    def sample_all(self, sim_time):
        """Sample all pairs"""
        for pair in self.pairs:
            pair.sample(sim_time)
    
    def get_all_data(self):
        """Get data from all pairs"""
        return [pair.get_data() for pair in self.pairs]

