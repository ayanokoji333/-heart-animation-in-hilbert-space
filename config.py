"""Heart Animation Configuration — global constants."""

WIDTH, HEIGHT = 680, 560
FPS = 60
N_PARTICLES = 2200
BG_COLOR = (6, 0, 8)
TRAIL_ALPHA = 51          # motion blur opacity (0-255)

CX = WIDTH // 2
CY = HEIGHT // 2 + 20     # shift heart down slightly
SCALE = 11                # heart curve scale factor

TOTAL_FRAMES = 480
PHASE_CHAOS = (0, 90)
PHASE_CONV = (90, 310)
PHASE_BEAT = (310, 420)
PHASE_SCAT = (420, 480)
