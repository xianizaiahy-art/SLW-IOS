import os
from collections import deque
from PIL import Image

img = Image.open("assets/sonic_sheet.png").convert("RGBA")
w, h = img.size
px = img.load()

# 1. Flood-fill white background from corners so interior whites stay intact
visited = set()
queue = deque([(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)])
for pt in queue:
    visited.add(pt)

while queue:
    x, y = queue.popleft()
    r, g, b, a = px[x, y]
    if r > 235 and g > 235 and b > 235:
        px[x, y] = (255, 255, 255, 0)
        for nx, ny in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in visited:
                visited.add((nx, ny))
                queue.append((nx, ny))

# 2. Find connected non-transparent sprites (top-to-bottom, left-to-right)
seen = set()
boxes = []
for y in range(h):
    for x in range(w):
        if px[x, y][3] > 20 and (x, y) not in seen:
            q = deque([(x, y)])
            seen.add((x, y))
            min_x = max_x = x
            min_y = max_y = y
            while q:
                cx, cy = q.popleft()
                min_x, max_x = min(min_x, cx), max(max_x, cx)
                min_y, max_y = min(min_y, cy), max(max_y, cy)
                for nx, ny in ((cx+1, cy), (cx-1, cy), (cx, cy+1), (cx, cy-1)):
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 20 and (nx, ny) not in seen:
                        seen.add((nx, ny))
                        q.append((nx, ny))
            if (max_x - min_x) > 30 and (max_y - min_y) > 20:
                boxes.append((min_y // 80, min_x, min_y, max_x + 1, max_y + 1))

boxes.sort()
names = [
    "btn_l", "btn_r", "btn_select", "btn_start",
    "ring_base", "sonic_nub", "btn_a", "btn_b",
    "btn_x", "btn_y", "dpad", "btn_wisp"
]

os.makedirs("assets/controls", exist_ok=True)
for idx, (_, x0, y0, x1, y1) in enumerate(boxes):
    name = names[idx] if idx < len(names) else f"extra_{idx}"
    img.crop((x0, y0, x1, y1)).save(f"assets/controls/{name}.png")
    print(f"Saved assets/controls/{name}.png")
