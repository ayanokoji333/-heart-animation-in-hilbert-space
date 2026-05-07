"""Particle system — vectorized NumPy arrays with four phases."""

import numpy as np
import colorsys
from config import WIDTH, HEIGHT, N_PARTICLES, CX, CY, SCALE
from heart import generate_targets, beat_scale
from phases import PhaseController


class Particles:
    """Vectorized particle system using NumPy arrays."""
    
    def __init__(self, n=N_PARTICLES):
        """Initialize particle arrays and targets."""
        self.n = n
        
        # Seed positions: radial bands
        # 40% at r ∈ [20, 120], 35% at r ∈ [130, 290], 25% at r ∈ [290, 390]
        idx = 0
        angles = np.random.uniform(0, 2 * np.pi, n)
        radii = np.zeros(n)
        
        # Band 1: 40%
        n1 = int(0.4 * n)
        radii[:n1] = np.random.uniform(20, 120, n1)
        
        # Band 2: 35%
        n2 = int(0.35 * n)
        radii[n1:n1+n2] = np.random.uniform(130, 290, n2)
        
        # Band 3: 25%
        radii[n1+n2:] = np.random.uniform(290, 390, n-n1-n2)
        
        # Convert to x, y with jitter
        self.x = CX + radii * np.cos(angles) + np.random.normal(0, 40, n)
        self.y = CY + radii * np.sin(angles) + np.random.normal(0, 40, n)
        self.x = self.x.astype(np.float32)
        self.y = self.y.astype(np.float32)
        
        # Velocity
        self.vx = np.zeros(n, dtype=np.float32)
        self.vy = np.zeros(n, dtype=np.float32)
        
        # Generate heart targets
        targets = generate_targets(n, CX, CY, SCALE)
        self.tx = targets[:, 0].astype(np.float32)
        self.ty = targets[:, 1].astype(np.float32)
        
        # Parametric angles on heart curve
        self.t_param = np.linspace(0, 2 * np.pi, n, endpoint=False).astype(np.float32)
        
        # Visual properties
        self.hue = np.random.uniform(320, 370, n).astype(np.float32)
        self.freq = np.random.uniform(0.4, 2.2, n).astype(np.float32)
        self.amp = np.random.uniform(20, 75, n).astype(np.float32)
        self.phase_off = np.random.uniform(0, 2 * np.pi, n).astype(np.float32)
        
        # Activation delay
        self.delay = np.random.randint(0, 60, n).astype(np.int32)
        self.active = np.zeros(n, dtype=bool)
    
    def update_chaos(self, frame, cx, cy):
        """Van der Pol oscillator chaos phase."""
        self.active = frame >= self.delay
        idx = self.active
        
        dx = self.x[idx] - cx
        dy = self.y[idx] - cy
        r = np.sqrt(dx * dx + dy * dy)
        r = np.maximum(r, 1)
        
        # Van der Pol equations
        noise_x = np.random.normal(0, 0.28, np.sum(idx))
        noise_y = np.random.normal(0, 0.28, np.sum(idx))
        
        self.vx[idx] += 0.35 * (1 - r / 180) * dx * 0.004 - dy * 0.0045 + noise_x
        self.vy[idx] += 0.35 * (1 - r / 180) * dy * 0.004 + dx * 0.0045 + noise_y
        
        self.vx[idx] *= 0.965
        self.vy[idx] *= 0.965
        
        self.x[idx] += self.vx[idx]
        self.y[idx] += self.vy[idx]
    
    def update_converge(self, frame, alpha, cx, cy):
        """Spring convergence with perpendicular wobble."""
        idx = self.active
        ea = PhaseController.ease_in_out(alpha)
        
        wobble = self.amp[idx] * (1 - ea) * np.sin(self.freq[idx] * frame * 0.09 + self.phase_off[idx])
        
        # Perpendicular to heart curve
        nx = -np.sin(self.t_param[idx])
        ny = np.cos(self.t_param[idx])
        
        target_x = self.tx[idx] + wobble * nx
        target_y = self.ty[idx] + wobble * ny
        
        k = 0.018 + ea * 0.055
        self.x[idx] += k * (target_x - self.x[idx])
        self.y[idx] += k * (target_y - self.y[idx])
    
    def update_beat(self, alpha, cx, cy):
        """Heartbeat pulse with radial scaling."""
        idx = self.active
        scale = beat_scale(alpha)
        
        bx = cx + (self.tx[idx] - cx) * scale
        by = cy + (self.ty[idx] - cy) * scale
        
        self.x[idx] += 0.18 * (bx - self.x[idx])
        self.y[idx] += 0.18 * (by - self.y[idx])
    
    def update_scatter(self, alpha, cx, cy):
        """Radial scatter divergence."""
        idx = self.active
        scl = 1 + PhaseController.cubic_out(alpha) * 3.2
        
        self.x[idx] = cx + (self.tx[idx] - cx) * scl
        self.y[idx] = cy + (self.ty[idx] - cy) * scl
    
    def get_colors(self, phase, alpha, frame):
        """Return (N, 3) uint8 RGB using colorsys."""
        colors = np.zeros((self.n, 3), dtype=np.uint8)
        
        for i in range(self.n):
            if not self.active[i]:
                colors[i] = (0, 0, 0)
                continue
            
            h = self.hue[i]
            
            # Per-phase color adjustments
            if phase == "chaos":
                h = (h + 35 * (1 - alpha)) % 360
                s = 0.65 + 0.22 * alpha
                v = 0.48 + 0.12 * alpha
            elif phase == "converge":
                s = 0.80
                v = 0.52 + 0.14 * PhaseController.ease_in_out(alpha)
            elif phase == "beat":
                s = 0.95
                v = 0.60 + 0.22 * abs(np.sin(alpha * 2 * np.pi * 2.5))
            else:  # scatter
                s = 0.80 - 0.30 * alpha
                v = 0.60 - 0.25 * alpha
            
            # HSV to RGB
            r, g, b = colorsys.hsv_to_rgb(h / 360, s, v)
            colors[i] = (int(r * 255), int(g * 255), int(b * 255))
        
        return colors
