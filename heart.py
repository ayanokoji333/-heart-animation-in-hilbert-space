"""Heart curve mathematics — Fourier-series parametric heart."""

import numpy as np


def heart_xy(t, cx, cy, scale):
    """
    Return (x, y) on the parametric Fourier-series heart curve.
    x = cx + scale * 16 * sin(t)^3
    y = cy - scale * (13*cos(t) - 5*cos(2t) - 2*cos(3t) - cos(4t))
    """
    x = cx + scale * 16 * np.sin(t) ** 3
    y = cy - scale * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    return x, y


def generate_targets(n, cx, cy, scale):
    """
    Generate n evenly-spaced target positions on the heart curve.
    Sample n evenly-spaced t values in [0, 2π] with ±0.005 random jitter.
    Return (n, 2) float32 NumPy array.
    """
    t_values = np.linspace(0, 2 * np.pi, n, endpoint=False)
    jitter = np.random.uniform(-0.005, 0.005, n)
    t_values = t_values + jitter
    
    targets = np.zeros((n, 2), dtype=np.float32)
    for i, t in enumerate(t_values):
        targets[i, 0], targets[i, 1] = heart_xy(t, cx, cy, scale)
    
    return targets


def beat_scale(alpha):
    """
    Radial scale factor for heartbeat pulse.
    Returns: 1 + 0.09 * sin(alpha * 2π * 2.5) * (1 - alpha * 0.5)
    """
    return 1 + 0.09 * np.sin(alpha * 2 * np.pi * 2.5) * (1 - alpha * 0.5)
