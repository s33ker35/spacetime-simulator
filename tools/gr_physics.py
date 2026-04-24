#!/usr/bin/env python3
"""
GENERAL RELATIVITY PHYSICS
Schwarzschild metric and proper GR calculations
"""
import numpy as np

class SchwarzschildMetric:
    """
    Schwarzschild solution to Einstein field equations
    Describes spacetime around a non-rotating massive object
    """
    
    def __init__(self, mass, G=1.0, c=1.0):
        """
        Args:
            mass: Mass of central object (geometric units)
            G: Gravitational constant (default: 1 in geometric units)
            c: Speed of light (default: 1 in geometric units)
        """
        self.mass = mass
        self.G = G
        self.c = c
        self.schwarzschild_radius = 2 * G * mass / (c**2)
    
    def metric_components(self, r):
        """
        Schwarzschild metric components
        
        ds² = -f(r)c²dt² + f(r)⁻¹dr² + r²dΩ²
        where f(r) = 1 - rs/r
        
        Returns:
            g_tt, g_rr: Metric components
        """
        rs = self.schwarzschild_radius
        
        if r <= rs:
            # Inside event horizon - metric signature changes
            return 0.0, np.inf
        
        f = 1 - rs / r
        g_tt = -f * self.c**2  # Time component
        g_rr = 1.0 / f         # Radial component
        
        return g_tt, g_rr
    
    def time_dilation_factor(self, r):
        """
        Gravitational time dilation factor
        
        dτ/dt = sqrt(1 - rs/r)
        
        Proper time runs slower in stronger gravity
        """
        rs = self.schwarzschild_radius
        
        if r <= rs:
            return 0.0  # Time stops at event horizon
        
        return np.sqrt(1 - rs / r)
    
    def gravitational_redshift(self, r):
        """
        Gravitational redshift factor
        
        ν_observed/ν_emitted = sqrt(1 - rs/r)
        """
        return self.time_dilation_factor(r)
    
    def photon_sphere_radius(self):
        """
        Radius of photon sphere (unstable circular orbit for light)
        
        r_photon = 3/2 * rs
        """
        return 1.5 * self.schwarzschild_radius
    
    def innermost_stable_circular_orbit(self):
        """
        ISCO radius - innermost stable orbit for massive particles
        
        r_ISCO = 3 * rs
        """
        return 3.0 * self.schwarzschild_radius
    
    def orbital_velocity(self, r):
        """
        Circular orbital velocity at radius r
        
        v/c = sqrt(GM/rc²)
        """
        if r <= self.schwarzschild_radius:
            return self.c  # Inside horizon
        
        return np.sqrt(self.G * self.mass / r)
    
    def escape_velocity(self, r):
        """
        Escape velocity from radius r
        
        v_esc = sqrt(2GM/r)
        """
        if r <= self.schwarzschild_radius:
            return np.inf
        
        return np.sqrt(2 * self.G * self.mass / r)


class PostNewtonianGravity:
    """
    Post-Newtonian approximation for accurate orbital mechanics
    Includes GR corrections to Newtonian gravity
    """
    
    def __init__(self, G=1.0, c=1.0):
        self.G = G
        self.c = c
    
    def acceleration_PN1(self, r, v, m1, m2):
        """
        First post-Newtonian (1PN) correction to acceleration
        
        Includes:
        - Relativistic kinetic energy
        - Gravitational potential energy
        - Interaction between kinetic and potential energy
        
        Args:
            r: Position vector (from m1 to m2)
            v: Velocity vector
            m1, m2: Masses
        
        Returns:
            a_PN: Post-Newtonian acceleration correction
        """
        distance = np.linalg.norm(r)
        v_mag = np.linalg.norm(v)
        r_hat = r / distance
        
        # Newtonian term
        a_newton = -self.G * m2 * r_hat / (distance**2)
        
        # 1PN corrections (v²/c² order)
        v_over_c_sq = (v_mag / self.c)**2
        gm_over_rc_sq = self.G * m2 / (distance * self.c**2)
        
        # Correction factor
        correction = (
            1 + 
            v_over_c_sq + 
            4 * gm_over_rc_sq -
            1.5 * (np.dot(v, r_hat))**2 / self.c**2
        )
        
        a_PN = a_newton * correction
        
        return a_PN
    
    def perihelion_precession_rate(self, semi_major_axis, eccentricity, m_star, m_planet):
        """
        Calculate relativistic perihelion precession
        
        Famous for explaining Mercury's anomalous precession
        
        Δφ = 6πGM / (a(1-e²)c²) per orbit
        
        Returns:
            precession in radians per orbit
        """
        a = semi_major_axis
        e = eccentricity
        M = m_star
        
        precession_per_orbit = (
            6 * np.pi * self.G * M / 
            (a * (1 - e**2) * self.c**2)
        )
        
        return precession_per_orbit
    
    def gravitational_wave_power(self, m1, m2, separation):
        """
        Power radiated as gravitational waves (quadrupole formula)
        
        P = (32/5) * (G⁴/c⁵) * (m1*m2)²(m1+m2) / r⁵
        
        Binary systems lose energy and spiral inward
        """
        G = self.G
        c = self.c
        r = separation
        
        mu = m1 * m2 / (m1 + m2)  # Reduced mass
        M = m1 + m2               # Total mass
        
        power = (32.0 / 5.0) * (G**4 / c**5) * (mu**2 * M) / (r**5)
        
        return power


class GeodesicSolver:
    """Solve geodesic equations in curved spacetime"""
    
    def __init__(self, metric):
        self.metric = metric
    
    def compute_geodesic_deviation(self, r1, r2):
        """
        Geodesic deviation equation (equation of geodesic deviation)
        Measures tidal forces via Riemann curvature tensor
        
        D²ξ/Dτ² = R^α_βγδ u^β u^γ ξ^δ
        
        For Schwarzschild: measures tidal stretching/compression
        """
        # Simplified tidal force calculation
        rs = self.metric.schwarzschild_radius
        
        # Radial tidal force (stretching)
        F_radial = 2 * self.metric.G * self.metric.mass * (r2 - r1) / (r1**3)
        
        # Tangential tidal force (compression)
        F_tangential = -self.metric.G * self.metric.mass * (r2 - r1) / (r1**3)
        
        return F_radial, F_tangential

