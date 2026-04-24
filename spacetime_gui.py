#!/usr/bin/env python3
"""SPACETIME SIMULATOR v6.0 - REAL PHYSICS EDITION"""
import tkinter as tk
from tkinter import scrolledtext, messagebox
import subprocess
from pathlib import Path
import threading

class SpacetimeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Spacetime Simulator v6.0 - Real Physics")
        self.root.geometry("1000x800")
        self.root.configure(bg="#0a0a0a")
        
        # Header
        header_frame = tk.Frame(root, bg="#1a1a2e", height=120)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        header = tk.Label(header_frame, text="🌌 SPACETIME SIMULATOR v6.0 🌌", 
                         font=("Arial", 26, "bold"), bg="#1a1a2e", fg="#00d4ff")
        header.pack(expand=True, pady=(15,0))
        
        subtitle = tk.Label(header_frame, 
                           text="Real NASA Data • General Relativity • Wave Analysis • Time Dilation", 
                           font=("Arial", 10), bg="#1a1a2e", fg="#888888")
        subtitle.pack(pady=(0,15))
        
        # Main frame with real systems section
        main_frame = tk.Frame(root, bg="#0a0a0a")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Real Systems Section
        real_label = tk.Label(main_frame, text="🛰️  REAL PLANETARY SYSTEMS", 
                             font=("Arial", 12, "bold"), bg="#0a0a0a", fg="#00ff00")
        real_label.pack(anchor="w", pady=(0,5))
        
        real_frame = tk.Frame(main_frame, bg="#0a0a0a")
        real_frame.pack(fill=tk.X, pady=(0,15))
        
        tk.Button(real_frame, text="TRAPPIST-1\n(7 planets from NASA)", 
                 command=self.run_trappist, width=22, height=2,
                 bg="#8B0000", fg="white", font=("Arial", 9, "bold")).grid(row=0, column=0, padx=5)
        
        tk.Button(real_frame, text="Kepler-90\n(8 planets)", 
                 command=self.run_kepler90, width=22, height=2,
                 bg="#006400", fg="white", font=("Arial", 9, "bold")).grid(row=0, column=1, padx=5)
        
        tk.Button(real_frame, text="Solar System\n(Mercury-Mars)", 
                 command=self.run_solar, width=22, height=2,
                 bg="#4B0082", fg="white", font=("Arial", 9, "bold")).grid(row=0, column=2, padx=5)
        
        tk.Button(real_frame, text="🔬 Test GR Physics\n(Schwarzschild)", 
                 command=self.test_gr, width=22, height=2,
                 bg="#8B4513", fg="white", font=("Arial", 9, "bold")).grid(row=0, column=3, padx=5)
        
        # Standard Simulations
        std_label = tk.Label(main_frame, text="⚡ STANDARD SIMULATIONS", 
                            font=("Arial", 12, "bold"), bg="#0a0a0a", fg="#00d4ff")
        std_label.pack(anchor="w", pady=(10,5))
        
        std_frame = tk.Frame(main_frame, bg="#0a0a0a")
        std_frame.pack(fill=tk.X, pady=(0,15))
        
        tk.Button(std_frame, text="Full Simulation\n(400 frames)", 
                 command=self.run_full, width=22, height=2,
                 bg="#16213e", fg="white", font=("Arial", 9, "bold")).grid(row=0, column=0, padx=5)
        
        tk.Button(std_frame, text="With Animation\n(MP4 export)", 
                 command=self.run_animation, width=22, height=2,
                 bg="#7b2869", fg="white", font=("Arial", 9, "bold")).grid(row=0, column=1, padx=5)
        
        tk.Button(std_frame, text="Ultimate Physics\n(all analysis)", 
                 command=self.run_ultimate, width=22, height=2,
                 bg="#0e4c92", fg="white", font=("Arial", 9, "bold")).grid(row=0, column=2, padx=5)
        
        tk.Button(std_frame, text="Quick Test\n(100 frames)", 
                 command=self.run_quick, width=22, height=2,
                 bg="#533483", fg="white", font=("Arial", 9, "bold")).grid(row=0, column=3, padx=5)
        
        # Tools
        tools_label = tk.Label(main_frame, text="🛠️  TOOLS & ANALYSIS", 
                              font=("Arial", 12, "bold"), bg="#0a0a0a", fg="#FFD700")
        tools_label.pack(anchor="w", pady=(10,5))
        
        tools_frame = tk.Frame(main_frame, bg="#0a0a0a")
        tools_frame.pack(fill=tk.X)
        
        tk.Button(tools_frame, text="View Results", 
                 command=self.view_results, width=22, height=2,
                 bg="#2e7d32", fg="white", font=("Arial", 9, "bold")).grid(row=0, column=0, padx=5)
        
        tk.Button(tools_frame, text="Open Outputs", 
                 command=self.open_outputs, width=22, height=2,
                 bg="#388e3c", fg="white", font=("Arial", 9, "bold")).grid(row=0, column=1, padx=5)
        
        tk.Button(tools_frame, text="Batch Run", 
                 command=self.batch_run, width=22, height=2,
                 bg="#1a5490", fg="white", font=("Arial", 9, "bold")).grid(row=0, column=2, padx=5)
        
        tk.Button(tools_frame, text="Run Tests", 
                 command=self.run_tests, width=22, height=2,
                 bg="#455a64", fg="white", font=("Arial", 9, "bold")).grid(row=0, column=3, padx=5)
        
        # Console
        console_label = tk.Label(main_frame, text="📟 Console:", 
                                font=("Arial", 10, "bold"), bg="#0a0a0a", fg="white")
        console_label.pack(anchor="w", pady=(15,5))
        
        self.console = scrolledtext.ScrolledText(main_frame, height=10, 
                                                 bg="#1e1e1e", fg="#00ff00", 
                                                 font=("Courier", 9))
        self.console.pack(fill=tk.BOTH, expand=True)
        
        # Status
        status_frame = tk.Frame(root, bg="#16213e", height=35)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)
        status_frame.pack_propagate(False)
        
        self.status = tk.Label(status_frame, text="✓ Ready - v6.0 with Real Physics & GR", 
                              font=("Arial", 9), bg="#16213e", fg="#00ff00", anchor=tk.W)
        self.status.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        
        self.log("🌌 Spacetime Simulator v6.0 initialized")
        self.log("✓ Real NASA exoplanet data integration")
        self.log("✓ General Relativity (Schwarzschild metric)")
        self.log("✓ Post-Newtonian gravity corrections\n")
    
    def log(self, msg):
        self.console.insert(tk.END, f"{msg}\n")
        self.console.see(tk.END)
        self.console.update()
    
    def run_async(self, cmd, desc):
        def worker():
            self.status.config(text=f"⏳ {desc}", fg="#ffaa00")
            self.log(f"\n{'='*70}\n▶ {desc}\n{'='*70}")
            try:
                process = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, 
                                         stderr=subprocess.STDOUT, text=True, cwd=str(Path.cwd()), bufsize=1)
                for line in process.stdout:
                    self.log(line.rstrip())
                process.wait()
                self.log(f"{'='*70}")
                self.log(f"✓ Complete" if process.returncode == 0 else f"✗ Failed")
                self.status.config(text="✓ Ready", fg="#00ff00")
            except Exception as e:
                self.log(f"✗ ERROR: {e}")
                self.status.config(text="✗ Error", fg="#ff0000")
        threading.Thread(target=worker, daemon=True).start()
    
    def run_trappist(self):
        self.run_async("PYTHONPATH=. python3 run_from_config.py configs/real_trappist-1.json", 
                      "TRAPPIST-1 System (7 Real Planets)")
    
    def run_kepler90(self):
        self.run_async("PYTHONPATH=. python3 create_real_system_config.py Kepler-90 && PYTHONPATH=. python3 run_from_config.py configs/real_kepler-90.json", 
                      "Kepler-90 System (8 Planets)")
    
    def run_solar(self):
        self.run_async("PYTHONPATH=. python3 create_real_system_config.py 'Solar System' && PYTHONPATH=. python3 run_from_config.py configs/real_solar_system.json", 
                      "Solar System (Inner Planets)")
    
    def test_gr(self):
        self.run_async("PYTHONPATH=. python3 test_gr_physics.py", 
                      "Test General Relativity Physics")
    
    def run_full(self):
        self.run_async("PYTHONPATH=. python3 run_full_instrumentation.py --no-diagnostics", "Full Simulation")
    
    def run_animation(self):
        self.run_async("PYTHONPATH=. python3 run_with_animation.py 200", "Animation Export")
    
    def run_ultimate(self):
        self.run_async("PYTHONPATH=. python3 run_ultimate.py 200", "Ultimate Physics")
    
    def run_quick(self):
        self.run_async("PYTHONPATH=. python3 run_from_config.py configs/quick_test.json", "Quick Test")
    
    def view_results(self):
        self.run_async("PYTHONPATH=. python3 view_results.py", "View Results")
    
    def batch_run(self):
        if messagebox.askyesno("Batch Run", "Run all configs?"):
            self.run_async("PYTHONPATH=. python3 batch_run.py", "Batch Run")
    
    def run_tests(self):
        self.run_async("PYTHONPATH=. python3 tests/test_stability.py", "Tests")
    
    def open_outputs(self):
        output_dir = Path("experiments/outputs").resolve()
        if output_dir.exists():
            try:
                subprocess.Popen(["xdg-open", str(output_dir)])
                self.log(f"✓ Opened: {output_dir}")
            except:
                messagebox.showinfo("Output Folder", f"{output_dir}")
        else:
            messagebox.showwarning("Not Found", "Run a simulation first!")

if __name__ == "__main__":
    root = tk.Tk()
    app = SpacetimeGUI(root)
    root.mainloop()
