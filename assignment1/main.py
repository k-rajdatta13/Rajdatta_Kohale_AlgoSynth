# main.py

import pygame
import sys

from config import WIDTH, HEIGHT, FPS, BACKGROUND
from rubiksCube import RubiksCube
from draw_elements import draw_cube, draw_axis_gizmo
from transform import update_camera_from_mouse

# ================== INIT ==================
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Rubik's Cube 3D — Assignment / Parity Model")
clock = pygame.time.Clock()

# ================== CUBES ==================
cube_orig = RubiksCube()
cube_algo = RubiksCube()

# =====================================================
# HUMAN-READABLE INPUT
# =====================================================

# EDGE INPUT
# Format: ("SRC", "DST")
cube_algo.set_edge_assignments([
    ("UF", "FD"),
    # ("UB", "RU"),
])

# CORNER INPUT
# Format: ("SRC", "DST")
# Swaps URF with DFR.
# "URF" -> "DFR" (Normal orientation)
# "URF" -> "RFD" (Twisted orientation)
cube_algo.set_corner_assignments([
    ("URF", "DFR"),
])

# Debug print (once)
print("\n=== ORIGINAL CUBE ===")
cube_orig.debug_state()

print("\n=== ALGORITHM CUBE ===")
cube_algo.debug_state()

cubes = [cube_orig, cube_algo]

# ================== INPUT STATE ==================
dragging = False
last_mouse_pos = None

# ================== MAIN LOOP ==================
while True:
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                dragging = True
                last_mouse_pos = event.pos

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                dragging = False
                last_mouse_pos = None

        elif event.type == pygame.MOUSEMOTION and dragging:
            dx = event.pos[0] - last_mouse_pos[0]
            dy = event.pos[1] - last_mouse_pos[1]
            last_mouse_pos = event.pos

            update_camera_from_mouse(dx, dy)

    # ================== RENDER ==================
    screen.fill(BACKGROUND)

    spacing = 320
    center_x = WIDTH // 2
    y = HEIGHT // 2 - 125

    # In the render loop, after drawing each cube
    for i, cube in enumerate(cubes):
        cube_surface = pygame.Surface((250, 250))
        cube_surface.fill((25, 25, 25))

        draw_cube(cube_surface, cube)

        # FLIP HORIZONTALLY to fix mirroring
        cube_surface = pygame.transform.flip(cube_surface, True, False)

        x = center_x + (i - 0.5) * spacing - 125
        screen.blit(cube_surface, (int(x), y))
    
    draw_axis_gizmo(screen)
    pygame.display.flip()
    clock.tick(FPS)