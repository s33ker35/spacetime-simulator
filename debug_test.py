from engine.simulator import SimulationEngine, Config
from tools.diagnostics import StabilityMonitor

config = Config()
config.total_frames = 100
sim = SimulationEngine(config)
monitor = StabilityMonitor()

for _ in range(config.total_frames):
    sim.step()
    monitor.sample(sim)

verdict = monitor.get_verdict()
print(f"\nStatus: {verdict['status']}")
print(f"\nAll details:")
for key, val in verdict['details'].items():
    print(f"  {key}: {val}")

print(f"\nMax velocity over time: {max(monitor.max_velocity):.3f}")
print(f"Bounds violations: {sum(1 for b in monitor.bounds_ok if not b)}")
print(f"NaN errors: {sum(monitor.nan_count)}")
print(f"Inf errors: {sum(monitor.inf_count)}")
