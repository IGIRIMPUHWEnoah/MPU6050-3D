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
x_idx = deque(maxlen=WINDOW)

fig = plt.figure(figsize=(10, 8))
ax1 = fig.add_subplot(2, 1, 1)
line_pitch, = ax1.plot([], [], 'b-', label='Pitch (°)')
line_roll, = ax1.plot([], [], 'g-', label='Roll (°)')
ax1.set_xlim(0, WINDOW)
ax1.set_ylim(-90, 90)
ax1.set_xlabel('Samples')
ax1.set_ylabel('Angle (°)')
ax1.set_title('MPU6050 Pitch and Roll Visualization')
ax1.legend()
ax1.grid(True)

ax2 = fig.add_subplot(2, 1, 2, projection='3d')
ax2.set_title('3D Orientation (Pitch & Roll)')
ax2.set_xlim(-2, 2)
ax2.set_ylim(-2, 2)
ax2.set_zlim(-2, 2)
ax2.set_xlabel('X')
ax2.set_ylabel('Y')
ax2.set_zlabel('Z')

SCALE = 1.5
obj = {
    'p1': (-0.5 * SCALE, 0, 0),
    'p2': (0.5 * SCALE, 0, 0),
    'p3': (0, 0.5 * SCALE, 0),
    'p4': (0, -0.5 * SCALE, 0),
    'p5': (0, 0, 0.5 * SCALE),
}

lines = [
    ('p1', 'p2', 'b'),  # X axis
    ('p3', 'p4', 'g'),  # Y axis
    ('p1', 'p5', 'r'),  # Z connection
]

line_objs = []
for p1, p2, color in lines:
    line, = ax2.plot([], [], [], color=color, linewidth=3)
    line_objs.append((p1, p2, line))

def parse_line(line):
    try:
        parts = line.strip().split(',')
        if len(parts) >= 2:
            return float(parts[0]), float(parts[1]), None
    except:
        pass
    return None, None, None

def init():
    line_pitch.set_data([], [])
    line_roll.set_data([], [])
    for _, _, line in line_objs:
        line.set_data([], [])
        line.set_3d_properties([])
    return [line_pitch, line_roll] + [l for _, _, l in line_objs]

def rotate_point(x, y, z, pitch_deg, roll_deg):
    pitch = math.radians(pitch_deg)
    roll = math.radians(roll_deg)
    # Roll (X)
    x1 = x
    y1 = y * math.cos(roll) - z * math.sin(roll)
    z1 = y * math.sin(roll) + z * math.cos(roll)
    # Pitch (Y)
    x2 = x1 * math.cos(pitch) + z1 * math.sin(pitch)
    y2 = y1
    z2 = -x1 * math.sin(pitch) + z1 * math.cos(pitch)
    return x2, y2, z2

def update(frame):
    raw = ser.readline().decode(errors='ignore').strip()
    if raw:
        p, r, _ = parse_line(raw)
        if p is not None and r is not None:
            pitch_buf.append(p)
            roll_buf.append(r)
            x_idx.append(len(x_idx) + 1 if x_idx else 1)
    
    xs = list(range(len(x_idx)))
    line_pitch.set_data(xs, list(pitch_buf))
    line_roll.set_data(xs, list(roll_buf))
    ax1.set_xlim(max(0, len(xs) - WINDOW), max(WINDOW, len(xs)))
    
    if pitch_buf and roll_buf:
        pitch_val = pitch_buf[-1]
        roll_val = roll_buf[-1]
        rotated = {}
        for name, (x, y, z) in obj.items():
            rotated[name] = rotate_point(x, y, z, pitch_val, roll_val)
        for (p1, p2, line) in line_objs:
            x1, y1, z1 = rotated[p1]
            x2, y2, z2 = rotated[p2]
            line.set_data([x1, x2], [y1, y2])
            line.set_3d_properties([z1, z2])
    
    return [line_pitch, line_roll] + [l for _, _, l in line_objs]

ani = animation.FuncAnimation(fig, update, init_func=init, interval=50, blit=False)
plt.tight_layout()
plt.show()