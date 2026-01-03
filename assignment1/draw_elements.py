import pygame

from config import (
    COLORS,
    EDGE_COLOR,
    STEP,
    CUBE_SIZE,
    FACES_3D,
    WIDTH
)

from transform import apply_camera, project


# =====================================================
# DRAW SINGLE QUAD (STICKER)
# =====================================================

def draw_quad(surface, corners, color):
    """
    corners: list of 4 points in WORLD space
    """
    pts = []
    w, h = surface.get_size()

    for p in corners:
        cam_p = apply_camera(p)
        pts.append(project(cam_p, surface))

    pygame.draw.polygon(surface, color, pts)
    pygame.draw.polygon(surface, EDGE_COLOR, pts, 1)


# =====================================================
# DRAW FULL RUBIK'S CUBE
# =====================================================

def draw_cube(surface, cube):
    """
    Draws a cube assuming it is centered at (0,0,0)
    and reads colors from cube.faces.
    """

    quads = []

    for face, grid in cube.faces.items():
        normal, axis_u, axis_v = FACES_3D[face]

        for row in range(3):
            for col in range(3):
                sticker = grid[row][col]

                # Skip empty stickers (used during logic -> render mapping)
                if sticker == ' ':
                    continue

                color = COLORS[sticker]

                # 2D position on face
                u = (col - 1) * STEP
                v = (1 - row) * STEP

                # Sticker center in WORLD space
                cx = normal[0] * CUBE_SIZE + axis_u[0] * u + axis_v[0] * v
                cy = normal[1] * CUBE_SIZE + axis_u[1] * u + axis_v[1] * v
                cz = normal[2] * CUBE_SIZE + axis_u[2] * u + axis_v[2] * v

                h = STEP / 2

                # Sticker corners (WORLD space)
                corners = [
                    (cx + axis_u[0]*h + axis_v[0]*h,
                     cy + axis_u[1]*h + axis_v[1]*h,
                     cz + axis_u[2]*h + axis_v[2]*h),

                    (cx - axis_u[0]*h + axis_v[0]*h,
                     cy - axis_u[1]*h + axis_v[1]*h,
                     cz - axis_u[2]*h + axis_v[2]*h),

                    (cx - axis_u[0]*h - axis_v[0]*h,
                     cy - axis_u[1]*h - axis_v[1]*h,
                     cz - axis_u[2]*h - axis_v[2]*h),

                    (cx + axis_u[0]*h - axis_v[0]*h,
                     cy + axis_u[1]*h - axis_v[1]*h,
                     cz + axis_u[2]*h - axis_v[2]*h),
                ]

                # Depth for painter's algorithm
                cam = [apply_camera(c) for c in corners]
                depth = sum(p[2] for p in cam) / 4.0

                quads.append((depth, corners, color))

    # Draw far -> near
    quads.sort(key=lambda x: x[0], reverse=True)

    for _, corners, color in quads:
        draw_quad(surface, corners, color)


# =====================================================
# AXIS GIZMO (DRAWN IN SCREEN SPACE, NOT VIEWPORT)
# =====================================================

def draw_axis_gizmo(screen, pos=(WIDTH - 80, 80), size=40):
    """
    Draws a small XYZ axis gizmo on the main screen.
    Independent of viewport projection.
    """
    origin = (0, 0, 0)

    axes = [
        ((1, 0, 0), (220, 50, 50)),   # X -> Red
        ((0, 1, 0), (50, 220, 50)),   # Y -> Green
        ((0, 0, 1), (50, 50, 220)),   # Z -> Blue
    ]

    ox, oy = pos

    for axis, color in axes:
        p1 = apply_camera(origin)
        p2 = apply_camera((
            axis[0] * 0.6,
            axis[1] * 0.6,
            axis[2] * 0.6
        ))

        # Simple orthographic projection for gizmo
        x1 = ox + int(p1[0] * size)
        y1 = oy - int(p1[1] * size)
        x2 = ox + int(p2[0] * size)
        y2 = oy - int(p2[1] * size)

        pygame.draw.line(screen, color, (x1, y1), (x2, y2), 3)

    pygame.draw.circle(screen, (230, 230, 230), pos, 4)