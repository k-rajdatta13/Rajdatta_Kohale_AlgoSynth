import math
import numpy as np

# ================== WINDOW ==================
WIDTH, HEIGHT = 900, 700
FPS = 60

BACKGROUND = (25, 25, 25)
EDGE_COLOR = (0, 0, 0)

# ================== COLORS ==================
COLORS = {
    'W': (245,245,245),
    'Y': (255,215,0),
    'G': (0,180,0),
    'B': (0,90,200),
    'R': (200,0,0),
    'O': (255,140,0),
    'M': (255,0,255),   # Debug / Missing
    ' ': (30,30,30),    # Hidden/Empty
}

# ================== CAMERA ==================
CAMERA_DISTANCE = 4.0
SCALE = 260

MOUSE_SENSITIVITY = 0.005
MAX_PITCH = math.radians(89)   # prevent flipping

# ================== CUBE GEOMETRY ==================
CUBE_SIZE = 1.0
STICKER_GAP = 0.02
STEP = (2.0 - 2 * STICKER_GAP) / 3.0

# ================== FACE DEFINITIONS ==================
# Normal, Axis U, Axis V
FACES_3D = {
    'F': ((0, 0, 1),  (1, 0, 0), (0, 1, 0)),   # Front
    'B': ((0, 0, -1), (-1, 0, 0), (0, 1, 0)),  # Back
    'U': ((0, 1, 0),  (1, 0, 0), (0, 0, -1)),  # Up
    'D': ((0, -1, 0), (1, 0, 0), (0, 0, 1)),   # Down
    'R': ((1, 0, 0), (0, 0, 1), (0, 1, 0)),    # Right
    'L': ((-1, 0, 0), (0, 0, -1), (0, 1, 0)),  # Left
}

CAMERA_ROT = np.identity(3)  # 3x3 rotation matrix
MOUSE_SENSITIVITY = 0.005