#!/usr/bin/env python3
import os

# File contents as strings
simulator_code = '''#!/usr/bin/env python3
"""SPACETIME SIMULATION ENGINE"""
import numpy as np

class Body:
    def __init__(self, name, radius, speed, color, mass=1.0):
        self.name = name
        self.radius = radius
        self.speed = speed
        self.color = color
        self.mass = mass
        self.angle = np.random.rand() * 2 * np.pi
        self.trail = []
        self.velocity = np.array([0.0, 0.0, 0.0])
    
    def update(self, dt, center, base_height, height_scale):
        cx, cy = center
        self.angle += self.speed * dt
        x = cx + self.radius * np.cos(self.angle)
        y = cy + self.radius * np.sin(self.angle)
        z = base_height + height_scale / 2
        if len(self.trail) > 0:
            prev_x, prev_y, prev_z = self.trail[-1]
            self.velocity = np.array([(x - prev_x) / dt, (y - prev_y) / dt, (z - prev_z) / dt])
        self.trail.append((x, y, z))
        if len(self.trail) > 80:
            self.trail.pop(0)
        return x, y, z
    
    def get_kinetic_energy(self):
        return 0.5 * self.mass * np.linalg.norm(self.velocity)**2

class GeodesicParticle:
    def __init__(self, pos, vel, mass=0.1):
        self.pos = np.array(pos, dtype=float)
        self.vel = np.array(vel, dtype=float)
        self.mass = mass
        self.trail = []
    
    def update(self, dt, bodies):
        acc = np.zeros(3)
        for b in bodies:
            if len(b.trail) == 0:
                continue
            bx, by, bz = b.trail[-1]
            r = np.array([bx, by, bz]) - self.pos
            d = np.linalg.norm(r) + 1e-6
            acc += r / d * (0.01 * b.mass)
        self.vel += acc * dt
        self.pos += self.vel * dt
        self.trail.append(self.pos.copy())
        if len(self.trail) > 150:
            self.trail.pop(0)
    
    def get_kinetic_energy(self):
        return 0.5 * self.mass * np.linalg.norm(self.vel)**2

class SpacetimeField:
    def __init__(self, resolution):
        self.resolution = resolution
        self.X, self.Y = np.meshgrid(np.arange(resolution), np.arange(resolution))
        self.Z_bottom = np.zeros_like(self.X, dtype=float)
        self.Z_top = np.zeros_like(self.X, dtype=float)
    
    def update(self, frame, base_height_bottom, base_height_top):
        self.Z_bottom = np.sin(self.X * 0.3 + frame * 0.1) * np.cos(self.Y * 0.3) * 2 + base_height_bottom
        self.Z_top = self.Z_bottom + base_height_top
    
    def get_field_energy(self):
        return np.sum(self.Z_bottom**2) + np.sum(self.Z_top**2)
    
    def get_field_variance(self):
        return np.var(self.Z_bottom) + np.var(self.Z_top)
    
    def has_numerical_errors(self):
        return (np.any(np.isnan(self.Z_bottom)) or np.any(np.isnan(self.Z_top)) or 
                np.any(np.isinf(self.Z_bottom)) or np.any(np.isinf(self.Z_top)))

class SimulationEngine:
    def __init__(self, config):
        self.config = config
        self.frame = 0
        self.time = 0.0
        self.field = SpacetimeField(config.resolution)
        self.bodies = self._create_bodies()
        self.particles = self._create_particles()
    
    def _create_bodies(self):
        return [
            Body("Mercury", 6, 1.6, "gray", mass=0.5),
            Body("Venus", 10, 1.2, "orange", mass=0.8),
            Body("Earth", 14, 1.0, "dodgerblue", mass=1.0),
            Body("Mars", 18, 0.8, "red", mass=0.7)
        ]
    
    def _create_particles(self):
        particles = []
        cx = self.config.resolution / 2
        cy = self.config.resolution / 2
        base_z = self.config.base_height_bottom + 6
        for i in range(self.config.num_test_particles):
            angle = i * 2 * np.pi / self.config.num_test_particles
            pos = [cx + 15 * np.cos(angle), cy + 15 * np.sin(angle), base_z]
            vel = [0, 0.5, 0]
            particles.append(GeodesicParticle(pos, vel))
        return particles
    
    def step(self):
        self.field.update(self.frame, self.config.base_height_bottom, self.config.base_height_top)
        center = (self.config.resolution / 2, self.config.resolution / 2)
        for body in self.bodies:
            body.update(self.config.dt, center, self.config.base_height_bottom, self.config.height_scale)
        for particle in self.particles:
            particle.update(self.config.dt, self.bodies)
        self.frame += 1
        self.time += self.config.dt
    
    def get_total_energy(self):
        kinetic = sum(b.get_kinetic_energy() for b in self.bodies)
        kinetic += sum(p.get_kinetic_energy() for p in self.particles)
        field = self.field.get_field_energy()
        return kinetic + field
    
    def get_max_velocity(self):
        velocities = [np.linalg.norm(b.velocity) for b in self.bodies]
        velocities += [np.linalg.norm(p.vel) for p in self.particles]
        return max(velocities) if velocities else 0.0
    
    def check_bounds(self):
        res = self.config.resolution
        for p in self.particles:
            if not (0 < p.pos[0] < res and 0 < p.pos[1] < res):
                return False
        return True

class Config:
    def __init__(self):
        self.resolution = 64
        self.dt = 0.016
        self.total_frames = 400
        self.height_scale = 12.0
        self.base_height_bottom = 0.0
        self.base_height_top = 35.0
        self.num_test_particles = 8
'''

with open('engine/simulator.py', 'w') as f:
    f.write(simulator_code)
print("✓ Created engine/simulator.py")
