"""Phase controller — manages animation phases with easing."""

from config import PHASE_CHAOS, PHASE_CONV, PHASE_BEAT, PHASE_SCAT, TOTAL_FRAMES


class PhaseController:
    """Manages the four phases of the heart animation."""
    
    @staticmethod
    def current_phase(frame):
        """Return current phase name: chaos, converge, beat, scatter."""
        if PHASE_CHAOS[0] <= frame <= PHASE_CHAOS[1]:
            return "chaos"
        elif PHASE_CONV[0] <= frame <= PHASE_CONV[1]:
            return "converge"
        elif PHASE_BEAT[0] <= frame <= PHASE_BEAT[1]:
            return "beat"
        elif PHASE_SCAT[0] <= frame <= PHASE_SCAT[1]:
            return "scatter"
        return "chaos"
    
    @staticmethod
    def alpha(frame):
        """Return progress 0→1 within current phase."""
        phase = PhaseController.current_phase(frame)
        
        if phase == "chaos":
            start, end = PHASE_CHAOS
        elif phase == "converge":
            start, end = PHASE_CONV
        elif phase == "beat":
            start, end = PHASE_BEAT
        else:  # scatter
            start, end = PHASE_SCAT
        
        return (frame - start) / (end - start + 1)
    
    @staticmethod
    def ease_in_out(x):
        """Smoothstep easing: x*x*(3-2*x)."""
        return x * x * (3 - 2 * x)
    
    @staticmethod
    def cubic_out(x):
        """Cubic ease out: 1 - (1-x)**3."""
        return 1 - (1 - x) ** 3
    
    @staticmethod
    def eased_alpha(frame):
        """Apply easing based on current phase."""
        phase = PhaseController.current_phase(frame)
        alpha = PhaseController.alpha(frame)
        
        if phase == "converge":
            return PhaseController.ease_in_out(alpha)
        elif phase == "scatter":
            return PhaseController.cubic_out(alpha)
        else:
            return alpha
    
    @staticmethod
    def label(frame):
        """Return display label for current phase."""
        phase = PhaseController.current_phase(frame)
        
        if phase == "chaos":
            return "Van der Pol attractor"
        elif phase == "converge":
            return "Phase-space convergence"
        elif phase == "beat":
            return "Cardiac harmonic"
        elif phase == "scatter":
            return "Divergence"
        return ""
