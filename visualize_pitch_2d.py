import serial
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from collections import deque
import sys

PORT = '/dev/ttyACM0'  # Change to your port
BAUD = 115200
WINDOW = 200

try:
    ser = serial.Serial(PORT, BAUD, timeout=1)
except serial.SerialException:
    print(f"Error connecting to {PORT}")
    sys.exit(1)

pitch_buf = deque(maxlen=WINDOW)
x_idx = deque(maxlen=WINDOW)

fig, ax = plt.subplots(figsize=(10, 6))
line_pitch, = ax.plot([], [], 'b-', label='Pitch (°)')
ax.set_xlim(0, WINDOW)
ax.set_ylim(-90, 90)
ax.set_xlabel('Samples')
ax.set_ylabel('Angle (°)')
ax.set_title('MPU6050 Pitch Visualization (2D)')
ax.legend()
ax.grid(True)

def parse_line(line):
    try:
        parts = line.strip().split(',')
        if len(parts) >= 1:
            return float(parts[0]), None, None
    except:
        pass
    return None, None, None

def init():
    line_pitch.set_data([], [])
    return line_pitch,

def update(frame):
    raw = ser.readline().decode(errors='ignore').strip()
    if raw:
        p, _, _ = parse_line(raw)
        if p is not None:
            pitch_buf.append(p)
            x_idx.append(len(x_idx) + 1 if x_idx else 1)
    
    xs = list(range(len(x_idx)))
    line_pitch.set_data(xs, list(pitch_buf))
    ax.set_xlim(max(0, len(xs) - WINDOW), max(WINDOW, len(xs)))
    
    return line_pitch,

ani = animation.FuncAnimation(fig, update, init_func=init, interval=50, blit=True)
plt.tight_layout()
plt.show()