import serial
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from mpl_toolkits.mplot3d import Axes3D
from collections import deque
import sys
import math

PORT = '/dev/ttyACM0'  # Change to your port
BAUD = 115200
WINDOW = 200

try:
    ser = serial.Serial(PORT, BAUD, timeout=1)
except serial.SerialException:
    print(f"Error connecting to {PORT}")
    sys.exit(1)

pitch_buf = deque(maxlen=WINDOW)
roll_buf = deque(maxlen=WINDOW)
yaw_buf = deque(maxlen=WINDOW)
x_idx = deque(maxlen=WINDOW)

fig = plt.figure(figsize=(10, 8))
ax1 = fig.add_subplot(2, 1, 1)
line_pitch, = ax1.plot([], [], 'b-', label='Pitch (°)')
line_roll, = ax1.plot([], [], 'g-', label='Roll (°)')
line_yaw, = ax1.plot([], [], 'r-', label='Yaw (°)')
ax1.set_xlim(0, WINDOW)
ax1.set_ylim(-180, 180)
ax1.set_xlabel('Samples')
ax1.set_ylabel('Angle (°)')
ax1.set_title('MPU6050 Pitch, Roll, & Yaw Visualization')
ax1.legend()
ax1.grid(True)

ax2 = fig.add_subplot(2, 1, 2, projection='3d')
ax2.set_title('3D Orientation (Pitch, Roll, Yaw)')
ax2.set_xlim(-3, 3)
ax2.set_ylim(-3, 3)
ax2.set_zlim(-3, 3)
ax2.set_xlabel('X')
ax2.set_ylabel('Y')
ax2.set_zlabel('Z')

SCALE = 2.0
chair = {
    'seat_bl': (-0.5 * SCALE, -0.5 * SCALE, 0.5 * SCALE),
    'seat_br': (0.5 * SCALE, -0.5 * SCALE, 0.5 * SCALE),
    'seat_tl': (-0.5 * SCALE, 0.5 * SCALE, 0.5 * SCALE),
    'seat_tr': (0.5 * SCALE, 0.5 * SCALE, 0.5 * SCALE),
    'back_bl': (-0.5 * SCALE, 0.5 * SCALE, 0.5 * SCALE),
    'back_br': (0.5 * SCALE, 0.5 * SCALE, 0.5 * SCALE),
    'back_tl': (-0.5 * SCALE, 0.5 * SCALE, 1.5 * SCALE),
    'back_tr': (0.5 * SCALE, 0.5 * SCALE, 1.5 * SCALE),
    'leg1_top': (-0.5 * SCALE, -0.5 * SCALE, 0.5 * SCALE),
    'leg1_bot': (-0.5 * SCALE, -0.5 * SCALE, 0.0),
    'leg2_top': (0.5 * SCALE, -0.5 * SCALE, 0.5 * SCALE),
    'leg2_bot': (0.5 * SCALE, -0.5 * SCALE, 0.0),
    'leg3_top': (-0.5 * SCALE, 0.5 * SCALE, 0.5 * SCALE),
    'leg3_bot': (-0.5 * SCALE, 0.5 * SCALE, 0.0),
    'leg4_top': (0.5 * SCALE, 0.5 * SCALE, 0.5 * SCALE),
    'leg4_bot': (0.5 * SCALE, 0.5 * SCALE, 0.0),
}

stick_lines = [
    ('seat_bl', 'seat_br', 'b'),
    ('seat_br', 'seat_tr', 'b'),
    ('seat_tr', 'seat_tl', 'b'),
    ('seat_tl', 'seat_bl', 'b'),
    ('back_bl', 'back_br', 'r'),
    ('back_br', 'back_tr', 'r'),
    ('back_tr', 'back_tl', 'r'),
    ('back_tl', 'back_bl', 'r'),
    ('seat_tl', 'back_bl', 'k'),
    ('seat_tr', 'back_br', 'k'),
    ('leg1_top', 'leg1_bot', 'g'),
    ('leg2_top', 'leg2_bot', 'g'),
    ('leg3_top', 'leg3_bot', 'g'),
    ('leg4_top', 'leg4_bot', 'g'),
]

line_objs = []
for p1, p2, color in stick_lines:
    line, = ax2.plot([], [], [], color=color, linewidth=2)
    line_objs.append((p1, p2, line))

def parse_line(line):
    try:
        parts = line.strip().split(',')
        if len(parts) == 3:
            return float(parts[0]), float(parts[1]), float(parts[2])
    except:
        pass
    return None, None, None

def init():
    line_pitch.set_data([], [])
    line_roll.set_data([], [])
    line_yaw.set_data([], [])
    for _, _, line in line_objs:
        line.set_data([], [])
        line.set_3d_properties([])
    return [line_pitch, line_roll, line_yaw] + [l for _, _, l in line_objs]

def rotate_point(x, y, z, pitch_deg, roll_deg, yaw_deg):
    roll = math.radians(roll_deg)
    pitch = math.radians(pitch_deg)
    yaw = math.radians(yaw_deg)
    x1 = x
    y1 = y * math.cos(roll) - z * math.sin(roll)
    z1 = y * math.sin(roll) + z * math.cos(roll)
    x2 = x1 * math.cos(pitch) + z1 * math.sin(pitch)
    y2 = y1
    z2 = -x1 * math.sin(pitch) + z1 * math.cos(pitch)
    x3 = x2 * math.cos(yaw) - y2 * math.sin(yaw)
    y3 = x2 * math.sin(yaw) + y2 * math.cos(yaw)
    z3 = z2
    return x3, y3, z3

def update(frame):
    for _ in range(5):
        raw = ser.readline().decode(errors='ignore').strip()
        if not raw:
            break
        p, r, y = parse_line(raw)
        if p is not None:
            pitch_buf.append(p)
            roll_buf.append(r or 0)
            yaw_buf.append(y or 0)
            x_idx.append(len(x_idx) + 1 if x_idx else 1)
    
    xs = list(range(len(x_idx)))
    line_pitch.set_data(xs, list(pitch_buf))
    line_roll.set_data(xs, list(roll_buf))
    line_yaw.set_data(xs, list(yaw_buf))
    ax1.set_xlim(max(0, len(xs) - WINDOW), max(WINDOW, len(xs)))
    
    if pitch_buf and roll_buf and yaw_buf:
        pitch_val = pitch_buf[-1]
        roll_val = roll_buf[-1]
        yaw_val = yaw_buf[-1]
        rotated = {}
        for name, (x, y, z) in chair.items():
            rotated[name] = rotate_point(x, y, z, pitch_val, roll_val, yaw_val)
        for (p1, p2, line) in line_objs:
            x1, y1, z1 = rotated[p1]
            x2, y2, z2 = rotated[p2]
            line.set_data([x1, x2], [y1, y2])
            line.set_3d_properties([z1, z2])
    
    return [line_pitch, line_roll, line_yaw] + [l for _, _, l in line_objs]

ani = animation.FuncAnimation(fig, update, init_func=init, interval=30, blit=False)
plt.tight_layout()
plt.show()