#!/usr/bin/env python3
"""Test General Relativity calculations"""
import numpy as np
from tools.gr_physics import SchwarzschildMetric, PostNewtonianGravity

print("="*70)
print("GENERAL RELATIVITY PHYSICS TEST")
print("="*70)

# Test 1: Earth's Schwarzschild radius
print("\n[Test 1] Earth's Schwarzschild Radius")
print("-"*70)
G = 6.674e-11  # m³/kg/s²
c = 299792458  # m/s
M_earth = 5.972e24  # kg

earth = SchwarzschildMetric(M_earth, G=G, c=c)
print(f"Earth mass: {M_earth:.3e} kg")
print(f"Schwarzschild radius: {earth.schwarzschild_radius:.6f} m")
print(f"  (Earth's actual radius: 6.371e6 m)")
print(f"  Earth would need to be compressed to {earth.schwarzschild_radius*1000:.1f} mm to become a black hole!")

# Test 2: Time dilation on Earth's surface
print("\n[Test 2] Time Dilation at Earth's Surface")
print("-"*70)
r_earth = 6.371e6  # meters
dilation = earth.time_dilation_factor(r_earth)
print(f"Time dilation factor: {dilation:.15f}")
print(f"Clocks run slower by: {(1-dilation)*1e9:.3f} nanoseconds per second")

# Test 3: GPS satellites (real application!)
print("\n[Test 3] GPS Satellite Time Dilation")
print("-"*70)
r_gps = 2.02e7  # meters (GPS orbit)
dilation_gps = earth.time_dilation_factor(r_gps)
dilation_surface = earth.time_dilation_factor(r_earth)
relative_effect = (dilation_gps - dilation_surface)
print(f"GPS altitude: {r_gps/1e3:.0f} km")
print(f"Relative time dilation: {relative_effect*1e9:.3f} ns/s")
print(f"GPS clocks gain ~45 microseconds/day from this effect!")

# Test 4: Black hole properties
print("\n[Test 4] Stellar Black Hole (10 M☉)")
print("-"*70)
M_sun = 1.989e30  # kg
M_bh = 10 * M_sun
bh = SchwarzschildMetric(M_bh, G=G, c=c)
print(f"Schwarzschild radius: {bh.schwarzschild_radius/1000:.2f} km")
print(f"Photon sphere: {bh.photon_sphere_radius()/1000:.2f} km")
print(f"ISCO: {bh.innermost_stable_circular_orbit()/1000:.2f} km")

# Test at various distances
print("\nTime dilation at different radii:")
for factor in [1.5, 2, 3, 5, 10]:
    r = factor * bh.schwarzschild_radius
    dil = bh.time_dilation_factor(r)
    print(f"  {factor:.1f} rs: dilation = {dil:.6f} (clock runs at {dil*100:.2f}%)")

# Test 5: Mercury precession
print("\n[Test 5] Mercury Perihelion Precession")
print("-"*70)
pn = PostNewtonianGravity(G=G, c=c)
a_mercury = 5.791e10  # meters
e_mercury = 0.2056
precession = pn.perihelion_precession_rate(a_mercury, e_mercury, M_sun, 0)
precession_arcsec_century = precession * (180*3600/np.pi) * (88/365.25) * 100
print(f"Mercury semi-major axis: {a_mercury/1e9:.3f} × 10⁹ m")
print(f"Eccentricity: {e_mercury}")
print(f"GR precession: {precession_arcsec_century:.2f} arcsec/century")
print(f"  (Observed: 43 arcsec/century - this is the famous GR prediction!)")

print("\n" + "="*70)
print("✓ All GR physics tests complete")
print("="*70)
