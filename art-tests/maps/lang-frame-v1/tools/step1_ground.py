"""ground 2800x1876 from Upscayl x4 + terrain classes at world res: grass / tan (path, pads, plaza) / water / rock (cliff faces, stone curbs, bridge wood)"""
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
W, H = 3640, 2436
up = Image.open('up4_ultramix.png').convert('RGB').resize((W, H), Image.LANCZOS)
g = np.array(up); Image.fromarray(g).save('v13/ground.png')
hsv = cv2.cvtColor(g, cv2.COLOR_RGB2HSV).astype(int); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
vb = ndi.uniform_filter(v.astype(float), 5)
water = (h >= 88) & (h <= 115) & (s > 70) & (v > 110)
grass = (h >= 30) & (h <= 75) & (s > 70) & (v > 90)
tan = (h >= 8) & (h <= 30) & (v > 150) & (s > 25) & (s < 150)
stone_light = (s < 60) & (v > 150)                 # plaza paving
cls = np.full((H, W), 3, np.uint8)                  # 3 = rock / other
cls[grass] = 0; cls[tan | stone_light] = 1; cls[water] = 2
# smooth classes (majority in 9x9)
oh = np.stack([ndi.uniform_filter((cls == k).astype(np.float32), 9) for k in range(4)], -1)
cls = oh.argmax(-1).astype(np.uint8)
np.save('v13/cls.npy', cls)
col = np.array([[90, 200, 60], [230, 200, 140], [40, 120, 255], [200, 40, 40]], np.uint8)
dbg = (g * 0.4 + col[cls] * 0.6).astype(np.uint8)
Image.fromarray(dbg).resize((1400, 933)).save('v13/cls_dbg.jpg', quality=85)
print({k: round(float((cls == k).mean()) * 100, 1) for k in range(4)})
