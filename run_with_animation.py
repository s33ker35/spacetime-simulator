#!/usr/bin/env python3
"""RUN WITH ANIMATION EXPORT"""
import sys
import matplotlib.pyplot as plt
from engine.simulator import SimulationEngine, Config
from tools.diagnostics import StabilityMonitor
from tools.animation import AnimationExporter, FieldVisualizer
from data_io.exporters import DataExporter

def run_with_animation(frames=200, export_video=True):
    """Run simulation with 3D animation export"""
    print("="*80)
    print("SPACETIME SIMULATION WITH ANIMATION EXPORT")
    print("="*80)
    
    config = Config()
    config.total_frames = frames
    sim = SimulationEngine(config)
    monitor = StabilityMonitor()
    exporter = DataExporter()
    visualizer = FieldVisualizer(resolution=config.resolution)
    
    print(f"Configuration:")
    print(f"  Frames: {frames}")
    print(f"  Resolution: {config.resolution}x{config.resolution}")
    print(f"  Export video: {export_video}")
    print()
    
    # Setup visualization
    fig, ax = visualizer.setup_figure()
    
    # Setup animation export
    animator = None
    if export_video:
        video_path = exporter.output_dir / f"animation_{exporter.timestamp}.mp4"
        animator = AnimationExporter(fps=30, dpi=100)
        animator.setup(fig, str(video_path))
    
    plt.ion()
    print("Running simulation with 3D visualization...")
    print("-"*80)
    
    for frame in range(frames):
        sim.step()
        monitor.sample(sim)
        
        # Update visualization every 2 frames (performance)
        if frame % 2 == 0:
            visualizer.render_field(sim)
            plt.pause(0.01)
            
            if animator:
                animator.capture_frame()
        
        if frame % 20 == 0:
            progress = 100 * frame / frames
            stability = "✓" if monitor.is_stable() else "⚠"
            print(f"Frame {frame:4d}/{frames} [{progress:5.1f}%] {stability}")
    
    print("-"*80)
    print("✓ Simulation complete")
    
    # Finalize video
    if animator:
        animator.finalize()
    
    plt.ioff()
    
    # Export data
    exporter.export_stability_csv(monitor)
    exporter.export_metadata_json(monitor, config)
    
    verdict = monitor.get_verdict()
    print(f"\nVERDICT: {verdict['status']}")
    print(f"Energy drift: {verdict['details']['energy_drift_pct']:.3f}%")
    
    if export_video:
        print(f"\n📹 Video saved: {video_path}")
    
    plt.show()
    return sim, monitor, exporter

if __name__ == "__main__":
    frames = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    run_with_animation(frames=frames)
