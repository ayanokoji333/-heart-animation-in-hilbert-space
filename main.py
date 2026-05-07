"""Main game loop for Heart Divergence Animation."""

import sys
import pygame
from config import WIDTH, HEIGHT, FPS, BG_COLOR, TRAIL_ALPHA, CX, CY, TOTAL_FRAMES
from particles import Particles
from phases import PhaseController


def main():
    """Pygame game loop."""
    pygame.init()
    
    # Create window
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Heart Divergence")
    clock = pygame.time.Clock()
    
    # Motion blur surface
    blur_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    
    # Initialize
    controller = PhaseController()
    particles = Particles()
    
    frame = 0
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
        
        frame = (frame + 1) % TOTAL_FRAMES
        
        phase = controller.current_phase(frame)
        alpha = controller.alpha(frame)
        
        # Update particles
        if phase == "chaos":
            particles.update_chaos(frame, CX, CY)
        elif phase == "converge":
            particles.update_converge(frame, alpha, CX, CY)
        elif phase == "beat":
            particles.update_beat(alpha, CX, CY)
        elif phase == "scatter":
            particles.update_scatter(alpha, CX, CY)
        
        colors = particles.get_colors(phase, alpha, frame)
        
        # Motion blur
        blur_surf.fill((BG_COLOR[0], BG_COLOR[1], BG_COLOR[2], TRAIL_ALPHA))
        screen.blit(blur_surf, (0, 0))
        
        # Draw particles
        for i in range(particles.n):
            if particles.active[i]:
                x = int(particles.x[i])
                y = int(particles.y[i])
                color = tuple(colors[i])
                pygame.draw.circle(screen, color, (x, y), 1.5)
        
        # Draw equations during beat or late scatter
        if phase == "beat" or (phase == "scatter" and alpha < 0.55):
            font = pygame.font.SysFont("monospace", 11)
            lines = [
                "x(t) = 16 sin^3(t)",
                "y(t) = 13cos t - 5cos 2t - 2cos 3t - cos 4t"
            ]
            
            for i, line in enumerate(lines):
                text = font.render(line, True, (180, 120, 140))
                if phase == "scatter":
                    text.set_alpha(int(255 * (0.55 - alpha) / 0.55))
                screen.blit(text, (10, HEIGHT - 40 + i * 15))
        
        # Draw phase label (top-right, 30% opacity)
        font = pygame.font.SysFont("monospace", 13)
        label_text = font.render(controller.label(frame), True, (150, 150, 180))
        label_text.set_alpha(int(255 * 0.3))
        screen.blit(label_text, (WIDTH - 200, 10))
        
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
