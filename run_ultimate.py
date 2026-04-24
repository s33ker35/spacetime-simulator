#!/usr/bin/env python3
"""ULTIMATE SIMULATION - ALL INSTRUMENTS + PHYSICS"""
import sys
import matplotlib.pyplot as plt
from engine.simulator import SimulationEngine, Config
from tools.diagnostics import StabilityMonitor
from tools.probes import ProbeArray
from tools.geodesics import GeodesicTracker
from tools.wave_analysis import WaveAnalyzer, TimeDilationTracker
from data_io.exporters import DataExporter

def run_ultimate_simulation(frames=400, show_plots=True):
    """Run with ALL instrumentation and physics analysis"""
    print("="*80)
    print("🌌 ULTIMATE SPACETIME SIMULATION v5.0 🌌")
    print("="*80)
    
    config = Config()
    config.total_frames = frames
    sim = SimulationEngine(config)
    
    # Initialize ALL instruments
    monitor = StabilityMonitor()
    probes = ProbeArray()
    geodesics = GeodesicTracker()
    wave_analyzer = WaveAnalyzer(sample_rate=1.0/config.dt)
    time_dilation = TimeDilationTracker()
    exporter = DataExporter()
    
    # Setup probes
    probes.add_probe([32, 32, 0], name="Center")
    probes.add_probe([16, 32, 0], name="West")
    probes.add_probe([48, 32, 0], name="East")
    
    # Setup geodesics
    if len(sim.particles) >= 2:
        geodesics.add_pair(sim.particles[0], sim.particles[1], "Pair_1-2")
    if len(sim.particles) >= 4:
        geodesics.add_pair(sim.particles[2], sim.particles[3], "Pair_3-4")
    
    # Setup time dilation clocks
    time_dilation.add_probe([32, 32, 0], "Center_Clock")
    time_dilation.add_probe([16, 16, 0], "Corner_Clock")
    time_dilation.add_probe([48, 48, 0], "Opposite_Clock")
    
    print(f"Configuration:")
    print(f"  Frames: {frames}")
    print(f"  Resolution: {config.resolution}x{config.resolution}")
    print(f"  Instruments deployed:")
    print(f"    • Stability monitor")
    print(f"    • Curvature probes: {len(probes.probes)}")
    print(f"    • Geodesic pairs: {len(geodesics.pairs)}")
    print(f"    • Wave analyzer (FFT)")
    print(f"    • Time dilation clocks: {len(time_dilation.probes)}")
    print()
    
    print("Running ultimate simulation...")
    print("-"*80)
    
    for frame in range(frames):
        sim.step()
        
        # Sample ALL instruments
        monitor.sample(sim)
        probes.sample_all(sim)
        geodesics.sample_all(sim.time)
        wave_analyzer.sample(sim)
        time_dilation.sample(sim)
        
        if frame % 50 == 0:
            progress = 100 * frame / frames
            stability = "✓" if monitor.is_stable() else "⚠"
            print(f"Frame {frame:4d}/{frames} [{progress:5.1f}%] {stability}")
    
    print("-"*80)
    print("✓ Simulation complete")
    
    # Analysis summary
    print("\n" + "="*80)
    print("PHYSICS ANALYSIS SUMMARY")
    print("="*80)
    
    verdict = monitor.get_verdict()
    print(f"Stability: {verdict['status']}")
    print(f"Energy drift: {verdict['details']['energy_drift_pct']:.4f}%")
    
    wave_data = wave_analyzer.get_data()
    print(f"\nWave Energy:")
    print(f"  Total energy: {wave_data['total_energy']:.2e}")
    print(f"  Peak amplitude: {wave_data['peak_amplitude']:.4f}")
    if len(wave_data['dominant_frequency']) > 0:
        avg_freq = sum(wave_data['dominant_frequency']) / len(wave_data['dominant_frequency'])
        print(f"  Avg frequency: {avg_freq:.4f} Hz")
    
    td_data = time_dilation.get_data()
    print(f"\nTime Dilation:")
    for clock in td_data:
        print(f"  {clock['name']}: proper time = {clock['proper_time']:.4f}s")
    
    print("="*80)
    
    # Export ALL data
    print("\nExporting data...")
    exporter.export_stability_csv(monitor)
    exporter.export_metadata_json(monitor, config)
    exporter.export_probe_data_csv(probes)
    exporter.export_geodesic_data_csv(geodesics)
    exporter.export_wave_data_csv(wave_analyzer)
    exporter.export_time_dilation_csv(time_dilation)
    
    # Plot results
    if show_plots:
        plot_results(monitor, wave_analyzer, time_dilation, exporter)
    
    return sim, monitor, probes, geodesics, wave_analyzer, time_dilation, exporter

def plot_results(monitor, wave_analyzer, time_dilation, exporter):
    """Create comprehensive results plot"""
    fig = plt.figure(figsize=(16, 10))
    
    # Energy conservation
    ax1 = plt.subplot(3, 2, 1)
    energy_drift = [100 * abs(e - monitor.initial_energy) / abs(monitor.initial_energy) 
                   for e in monitor.total_energy]
    ax1.plot(monitor.time, energy_drift, 'b-', linewidth=2)
    ax1.set_ylabel('Energy Drift (%)')
    ax1.set_title('Energy Conservation', fontweight='bold')
    ax1.grid(True, alpha=0.3)
    
    # Wave energy
    ax2 = plt.subplot(3, 2, 2)
    wave_data = wave_analyzer.get_data()
    ax2.plot(wave_data['time'], wave_data['field_energy'], 'r-', linewidth=2)
    ax2.set_ylabel('Field Energy')
    ax2.set_title('Wave Energy Evolution', fontweight='bold')
    ax2.grid(True, alpha=0.3)
    
    # Wave amplitude
    ax3 = plt.subplot(3, 2, 3)
    ax3.plot(wave_data['time'], wave_data['wave_amplitude'], 'g-', linewidth=2)
    ax3.set_ylabel('Amplitude')
    ax3.set_title('Wave Amplitude', fontweight='bold')
    ax3.grid(True, alpha=0.3)
    
    # Dominant frequency
    ax4 = plt.subplot(3, 2, 4)
    ax4.plot(wave_data['time'], wave_data['dominant_frequency'], 'purple', linewidth=2)
    ax4.set_ylabel('Frequency (Hz)')
    ax4.set_title('Dominant Frequency', fontweight='bold')
    ax4.grid(True, alpha=0.3)
    
    # Time dilation
    ax5 = plt.subplot(3, 2, 5)
    td_data = time_dilation.get_data()
    for clock in td_data:
        ax5.plot(clock['time'], clock['dilation_factor'], linewidth=2, label=clock['name'])
    ax5.set_xlabel('Time (s)')
    ax5.set_ylabel('Dilation Factor')
    ax5.set_title('Time Dilation at Clocks', fontweight='bold')
    ax5.legend()
    ax5.grid(True, alpha=0.3)
    
    # Frequency spectrum
    ax6 = plt.subplot(3, 2, 6)
    freqs, spectrum = wave_analyzer.get_frequency_spectrum()
    if freqs is not None:
        ax6.semilogy(freqs, spectrum, 'orange', linewidth=2)
        ax6.set_xlabel('Frequency (Hz)')
        ax6.set_ylabel('Power')
        ax6.set_title('Frequency Spectrum (FFT)', fontweight='bold')
        ax6.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    # Save
    plot_path = exporter.output_dir / f"ultimate_analysis_{exporter.timestamp}.png"
    fig.savefig(plot_path, dpi=300, bbox_inches='tight')
    print(f"✓ Saved analysis plot → {plot_path}")
    
    plt.show()

if __name__ == "__main__":
    frames = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    run_ultimate_simulation(frames=frames)
