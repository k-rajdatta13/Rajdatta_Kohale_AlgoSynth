import math
import config

# =====================================================
# CAMERA STATE (TURN-TABLE / SPHERICAL)
# =====================================================

# Yaw   : rotation around WORLD Y axis
# Pitch : rotation around CAMERA X axis
theta = math.radians(225)   # yaw
phi   = math.radians(-30)   # pitch

MAX_PHI = math.radians(85)  # prevent flip


# =====================================================
# CAMERA UPDATE FROM MOUSE
# =====================================================

def update_camera_from_mouse(dx, dy):
    """
    Mouse-driven camera rotation.
    dx -> yaw   (around world Y)
    dy -> pitch (sin/cos mixes Y/Z naturally)
    """
    global theta, phi

    s = config.MOUSE_SENSITIVITY

    theta += dx * s
    phi   -= dy * s

    # Clamp pitch to avoid inversion
    phi = max(-MAX_PHI, min(MAX_PHI, phi))


# =====================================================
# CAMERA TRANSFORM (SIN / COS ONLY)
# =====================================================

def apply_camera(point):
    """
    Applies yaw + pitch rotation using explicit sin/cos.
    World space -> Camera space
    """
    x, y, z = point

    ct = math.cos(theta)
    st = math.sin(theta)
    cp = math.cos(phi)
    sp = math.sin(phi)

    # --- Yaw (around world Y axis) ---
    x1 =  ct * x + st * z
    z1 = -st * x + ct * z

    # --- Pitch (around camera X axis) ---
    y2 =  cp * y - sp * z1
    z2 =  sp * y + cp * z1

    return (x1, y2, z2)


# =====================================================
# PROJECTION (VIEWPORT-CENTERED)
# =====================================================

def project(point, surface):
    """
    Project a camera-space point into the given surface.
    """
    x, y, z = point

    w, h = surface.get_size()
    factor = config.SCALE / (z + config.CAMERA_DISTANCE)

    sx = x * factor + w // 2
    sy = -y * factor + h // 2

    return int(sx), int(sy)