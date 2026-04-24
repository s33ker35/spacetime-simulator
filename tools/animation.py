#!/usr/bin/env python3
"""
ANIMATION EXPORTER
Create MP4 videos from simulations
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter
import cv2
from pathlib import Path

class AnimationExporter:
    """Export simulation as MP4 video"""
    def __init__(self, fps=30, dpi=150, bitrate=8000):
        self.fps = fps
        self.dpi = dpi
        self.bitrate = bitrate
        self.frames = []
    
    def setup(self, fig, output_path):
        """Initialize video writer"""
        self.writer = FFMpegWriter(fps=self.fps, bitrate=self.bitrate)
        self.writer.setup(fig, output_path, dpi=self.dpi)
        print(f"📹 Recording to: {output_path}")
    
    def capture_frame(self):
        """Capture current figure as frame"""
        self.writer.grab_frame()
    
    def finalize(self):
        """Finish and save video"""
        self.writer.finish()
        print("✓ Video export complete")

class FieldVisualizer:
    """3D visualization of spacetime field"""
    def __init__(self, resolution=64):
        self.resolution = resolution
        self.fig = None
        self.ax = None
    
    def setup_figure(self):
        """Create 3D visualization figure"""
        from mpl_toolkits.mplot3d import Axes3D
        self.fig = plt.figure(figsize=(12, 10), facecolor='black')
        self.ax = self.fig.add_subplot(111, projection='3d', facecolor='black')
        self.ax.set_xlabel('X', color='white', fontsize=10)
        self.ax.set_ylabel('Y', color='white', fontsize=10)
        self.ax.set_zlabel('Z', color='white', fontsize=10)
        self.ax.tick_params(colors='white', labelsize=8)
        return self.fig, self.ax
    
    def render_field(self, sim, show_bodies=True, show_particles=True):
        """Render current simulation state in 3D"""
        if self.ax is None:
            self.setup_figure()
        
        self.ax.clear()
        
        # Plot field surface
        X, Y = sim.field.X, sim.field.Y
        Z = sim.field.Z_bottom
        
        # Create surface with gradient coloring
        surface = self.ax.plot_surface(
            X, Y, Z,
            cmap='viridis',
            alpha=0.7,
            antialiased=True,
            linewidth=0.1,
            edgecolors='none'
        )
        
        # Plot bodies
        if show_bodies:
            for body in sim.bodies:
                if len(body.trail) > 0:
                    x, y, z = body.trail[-1]
                    # Body marker
                    self.ax.scatter(x, y, z, c=body.color, s=100, marker='o', 
                                   edgecolors='white', linewidths=1)
                    # Trail
                    if len(body.trail) > 1:
                        trail = np.array(body.trail[-50:])
                        self.ax.plot(trail[:, 0], trail[:, 1], trail[:, 2],
                                    c=body.color, alpha=0.5, linewidth=2)
        
        # Plot test particles
        if show_particles:
            for particle in sim.particles:
                if len(particle.trail) > 0:
                    x, y, z = particle.pos
                    self.ax.scatter(x, y, z, c='lime', s=30, marker='^',
                                   edgecolors='white', linewidths=0.5, alpha=0.8)
                    # Trail
                    if len(particle.trail) > 1:
                        trail = np.array(particle.trail[-30:])
                        self.ax.plot(trail[:, 0], trail[:, 1], trail[:, 2],
                                    c='lime', alpha=0.3, linewidth=1)
        
        # Set limits
        self.ax.set_xlim(0, sim.config.resolution)
        self.ax.set_ylim(0, sim.config.resolution)
        z_min = np.min(Z) - 5
        z_max = np.max(Z) + 5
        self.ax.set_zlim(z_min, z_max)
        
        # Title
        self.ax.set_title(
            f"Spacetime Field - Frame {sim.frame} (t={sim.time:.2f}s)",
            color='cyan',
            fontsize=14,
            fontweight='bold',
            pad=20
        )
        
        # Rotate view
        angle = sim.frame * 0.5  # Slow rotation
        self.ax.view_init(elev=30, azim=angle)
        
        return self.fig
