# import os, json, math
# from PIL import Image, ImageFilter
# import numpy as np
# import cv2

# IMG_PATH = 'new-photo2.jpeg'

# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# OUT_JS = os.path.join(BASE_DIR, 'portrait-data.js')

# COLS = 280
# ROWS = 118
# W, H = 1024, 576
# CW = W / COLS
# CH = H / ROWS

# R_HAIR, R_FACE, R_EYE_L, R_EYE_R, R_BINDI, R_HAND, R_BODY = 1, 2, 3, 4, 5, 6, 7
# RAMP = " .,:;-~=+*!?#%@08&$"

# def eye_local_coords(x, y, eye):
#     dx = x - eye['cx']
#     dy = y - eye['cy']
#     ct, st = math.cos(eye['tilt']), math.sin(eye['tilt'])
#     rx_p = dx * ct + dy * st
#     ry_p = -dx * st + dy * ct
#     u = rx_p / eye['rx']
#     v = ry_p / eye['ry']
#     if abs(u) >= 1.0:
#         return None
#     max_v = (1.0 - u * u) ** 0.75
#     if abs(v) <= max_v:
#         return (u, v / (max_v + 1e-6), max_v)
#     return None

# src_bgr = cv2.imread(IMG_PATH)
# if src_bgr is None:
#     raise FileNotFoundError(f"Could not open image at: {IMG_PATH}")

# orig_gray = cv2.cvtColor(src_bgr, cv2.COLOR_BGR2GRAY)
# face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
# eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

# oh, ow = src_bgr.shape[:2]
# faces = face_cascade.detectMultiScale(orig_gray, scaleFactor=1.06, minNeighbors=4, minSize=(int(ow * 0.12), int(oh * 0.12)))

# if len(faces) > 0:
#     fx, fy, fw, fh = max(faces, key=lambda b: b[2] * b[3])
#     cx_orig = fx + fw * 0.5
#     cy_orig = fy + fh * 0.54
#     crop_h = min(oh, int(fh * 2.65))
#     crop_w = min(ow, int(crop_h * 1.12))
#     x1 = max(0, min(ow - crop_w, int(cx_orig - crop_w * 0.5)))
#     y1 = max(0, min(oh - crop_h, int(cy_orig - crop_h * 0.35)))
#     src_bgr = src_bgr[y1:y1 + crop_h, x1:x1 + crop_w]

# sh, sw = src_bgr.shape[:2]
# scale = min((W * 0.72) / sw, H / sh)
# nw, nh = int(sw * scale), int(sh * scale)
# resized_bgr = cv2.resize(src_bgr, (nw, nh), interpolation=cv2.INTER_LANCZOS4)

# # Edge-preserving bilateral filter: smooths skin speckles while keeping eyes/brows/lips crisp
# smooth_bgr = cv2.bilateralFilter(resized_bgr, d=9, sigmaColor=55, sigmaSpace=55)

# canvas_bgr = np.zeros((H, W, 3), dtype=np.uint8)
# x_off = W - nw - int(W * 0.03)
# y_off = H - nh
# canvas_bgr[y_off:y_off+nh, x_off:x_off+nw] = smooth_bgr
# canvas_rgb = cv2.cvtColor(canvas_bgr, cv2.COLOR_BGR2RGB)
# gray_cv = cv2.cvtColor(canvas_bgr, cv2.COLOR_BGR2GRAY)

# hsv = cv2.cvtColor(canvas_bgr, cv2.COLOR_BGR2HSV).astype(float)
# hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.25, 0, 235)
# hsv[:, :, 2] = np.clip(hsv[:, :, 2] * 1.08 + 12, 0, 245)
# vibrant_rgb = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)

# faces2 = face_cascade.detectMultiScale(gray_cv, scaleFactor=1.06, minNeighbors=4, minSize=(80, 80))
# if len(faces2) > 0:
#     fx, fy, fw, fh = max(faces2, key=lambda b: b[2] * b[3])
#     face_cx = fx + fw * 0.50
#     face_cy = fy + fh * 0.52
#     face_rx = fw * 0.45
#     face_ry = fh * 0.56

#     # Anatomical eye line (below eyebrow ridge) with compact, natural almond proportions
#     EYE_L = {'cx': fx + fw * 0.335, 'cy': fy + fh * 0.435, 'rx': fw * 0.095, 'ry': fh * 0.038, 'tilt': -0.02}
#     EYE_R = {'cx': fx + fw * 0.665, 'cy': fy + fh * 0.435, 'rx': fw * 0.095, 'ry': fh * 0.038, 'tilt': 0.02}

#     # Only refine horizontally/vertically if detected eye lies inside the true eye band (0.35..0.52 of face)
#     roi_gray = gray_cv[fy:fy + int(fh * 0.65), fx:fx + fw]
#     eyes = eye_cascade.detectMultiScale(roi_gray, scaleFactor=1.05, minNeighbors=4, minSize=(16, 12))
#     valid_eyes = sorted(
#         [e for e in eyes if fh * 0.33 <= (e[1] + e[3] * 0.5) <= fh * 0.52],
#         key=lambda e: e[0]
#     )
#     if len(valid_eyes) >= 2:
#         el_box, er_box = valid_eyes[0], valid_eyes[-1]
#         if er_box[0] - el_box[0] > fw * 0.20:
#             EYE_L['cx'] = fx + el_box[0] + el_box[2] * 0.5
#             EYE_L['cy'] = fy + el_box[1] + el_box[3] * 0.52
#             EYE_R['cx'] = fx + er_box[0] + er_box[2] * 0.5
#             EYE_R['cy'] = fy + er_box[1] + er_box[3] * 0.52
# else:
#     face_cx = x_off + nw * 0.50
#     face_cy = y_off + nh * 0.34
#     face_rx = nw * 0.24
#     face_ry = nh * 0.22
#     EYE_L = {'cx': face_cx - face_rx * 0.36, 'cy': face_cy - face_ry * 0.12, 'rx': face_rx * 0.21, 'ry': face_ry * 0.08, 'tilt': -0.02}
#     EYE_R = {'cx': face_cx + face_rx * 0.36, 'cy': face_cy - face_ry * 0.12, 'rx': face_rx * 0.21, 'ry': face_ry * 0.08, 'tilt': 0.02}

# face_mask = np.zeros((H, W), dtype=np.uint8)
# cv2.ellipse(face_mask, (int(face_cx), int(face_cy)), (int(face_rx), int(face_ry)), 0, 0, 360, 1, -1)

# body_mask = np.zeros((H, W), dtype=np.uint8)
# shoulder_top = int(min(H - 20, face_cy + face_ry * 1.15))
# shoulder_poly = np.array([
#     [max(0, int(face_cx - face_rx * 2.4)), H],
#     [max(0, int(face_cx - face_rx * 1.8)), shoulder_top + 25],
#     [int(face_cx), shoulder_top],
#     [min(W, int(face_cx + face_rx * 1.8)), shoulder_top + 25],
#     [min(W, int(face_cx + face_rx * 2.4)), H]
# ], dtype=np.int32)
# cv2.fillPoly(body_mask, [shoulder_poly], 1)

# img_gray = Image.fromarray(canvas_rgb).convert('L')
# raw_arr = np.array(img_gray, dtype=float)
# blur_soft = np.array(img_gray.filter(ImageFilter.GaussianBlur(radius=1.1)), dtype=float)
# blur_wide = np.array(img_gray.filter(ImageFilter.GaussianBlur(radius=10.0)), dtype=float)

# detail_arr = blur_soft + 0.65 * (blur_soft - blur_wide)
# detail_arr = np.clip(detail_arr, 0, 255)

# fg_pixels = detail_arr[raw_arr > 12]
# if len(fg_pixels) > 0:
#     p_low = np.percentile(fg_pixels, 2)
#     p_high = np.percentile(fg_pixels, 98)
#     if p_high > p_low + 10:
#         detail_arr = np.clip((detail_arr - p_low) / (p_high - p_low) * 240.0, 0, 255)

# COLOR_PALETTE = []
# for ri in range(6):
#     for gi in range(6):
#         for bi in range(6):
#             r_val = int(round(38 + (ri / 5.0) * 217))
#             g_val = int(round(38 + (gi / 5.0) * 217))
#             b_val = int(round(38 + (bi / 5.0) * 217))
#             COLOR_PALETTE.append(f"rgb({r_val},{g_val},{b_val})")

# def rgb_to_palette_idx(r, g, b):
#     ri = min(5, max(0, int(round((r / 255.0) * 5))))
#     gi = min(5, max(0, int(round((g / 255.0) * 5))))
#     bi = min(5, max(0, int(round((b / 255.0) * 5))))
#     return ri * 36 + gi * 6 + bi

# cells = []
# dist_from_face = cv2.distanceTransform(1 - face_mask, cv2.DIST_L2, 5)

# for r in range(ROWS):
#     y0, y1 = int(r * CH), max(int(r * CH) + 1, int((r + 1) * CH))
#     cy = (r + 0.5) * CH
#     iy = min(H - 1, int(cy))
#     for c in range(COLS):
#         x0, x1 = int(c * CW), max(int(c * CW) + 1, int((c + 1) * CW))
#         cx = (c + 0.5) * CW
#         ix = min(W - 1, int(cx))

#         if raw_arr[y0:y1, x0:x1].mean() < 10.0:
#             continue

#         raw_v = detail_arr[y0:y1, x0:x1].mean()
#         mean_rgb = vibrant_rgb[y0:y1, x0:x1].mean(axis=(0, 1))
#         color_idx = rgb_to_palette_idx(mean_rgb[0], mean_rgb[1], mean_rgb[2])

#         el = eye_local_coords(cx, cy, EYE_L)
#         er = eye_local_coords(cx, cy, EYE_R)
#         extra = {}

#         if el is not None:
#             region = R_EYE_L
#             extra = {'u': round(el[0], 3), 'v': round(el[1], 3)}
#         elif er is not None:
#             region = R_EYE_R
#             extra = {'u': round(er[0], 3), 'v': round(er[1], 3)}
#         elif face_mask[iy, ix] == 1:
#             region = R_FACE
#         elif body_mask[iy, ix] == 1:
#             region = R_BODY
#         else:
#             region = R_HAIR

#         if region == R_HAIR:
#             v = min(255.0, raw_v * 1.12)
#             threshold = 12.0
#         elif region in (R_EYE_L, R_EYE_R):
#             # High-contrast S-curve inside the eye so pupil/lashes stay dark & sclera stays bright
#             norm_e = min(1.0, max(0.0, raw_v / 220.0))
#             v = (norm_e ** 1.45) * 235.0
#             threshold = -1.0
#         elif region == R_FACE:
#             v = min(225.0, (raw_v / 255.0) ** 1.15 * 225.0)
#             threshold = 9.0
#         else:
#             v = min(255.0, raw_v * 0.95)
#             threshold = 14.0

#         if v < threshold:
#             continue

#         hw, hs, hz = 0.0, 0, 0
#         if region == R_HAIR:
#             d_face = float(dist_from_face[iy, ix])
#             w_dist = min(1.0, d_face / 85.0)
#             w_vert = min(1.0, max(0.0, (cy - 22.0) / 240.0))
#             hw = max(0.08, min(1.0, 0.25 * w_dist + 0.75 * (w_dist ** 0.65) * (0.38 + 0.62 * w_vert)))
#             if cy > 340:
#                 hw = min(1.0, hw * 1.18)

#             if cy < face_cy - 110:
#                 hz, hs = 0, int(cx / 32) % 8
#             elif cx <= face_cx:
#                 hz = 3 if cy > face_cy + 120 else 1
#                 hs = int((cx + math.sin(cy * 0.014) * 28.0) / 34.0) % 10
#             else:
#                 hz = 4 if cy > face_cy + 80 else 2
#                 hs = (10 + int((cx + math.sin(cy * 0.016 + 1.2) * 20.0) / 28.0)) % 16

#             outer_c = max(0, c - 2) if cx < face_cx else min(COLS - 1, c + 2)
#             ox0, ox1 = int(outer_c * CW), int((outer_c + 1) * CW)
#             extra['edge'] = 1 if raw_arr[y0:y1, ox0:ox1].mean() < 10.0 and cy > 45 else 0

#         idx = 0 if v < 12 else min(len(RAMP) - 1, max(1, int((v / 255.0) * (len(RAMP) - 1))))
#         lum = int(min(255, 0 if v < 12 else (24 + v * 0.90)))

#         if region in (R_EYE_L, R_EYE_R):
#             u_int, v_int = int(round(extra['u'] * 100)), int(round(extra['v'] * 100))
#         else:
#             u_int, v_int = extra.get('edge', 0), color_idx

#         cells.append([c, r, idx, lum, region, int(round(hw * 100)), hs, hz, u_int, v_int])

# payload = {
#     'cols': COLS,
#     'rows': ROWS,
#     'srcW': W,
#     'srcH': H,
#     'ramp': RAMP,
#     'colors': COLOR_PALETTE,
#     'faceCenter': [round(face_cx / W, 4), round(face_cy / H, 4)],
#     'eyes': {
#         'left': {'cx': round(EYE_L['cx'] / W, 4), 'cy': round(EYE_L['cy'] / H, 4), 'rx': round(EYE_L['rx'] / W, 4), 'ry': round(EYE_L['ry'] / H, 4)},
#         'right': {'cx': round(EYE_R['cx'] / W, 4), 'cy': round(EYE_R['cy'] / H, 4), 'rx': round(EYE_R['rx'] / W, 4), 'ry': round(EYE_R['ry'] / H, 4)},
#     },
#     'cells': cells
# }

# with open(OUT_JS, 'w') as f:
#     f.write('// Auto-generated color ASCII portrait\n')
#     f.write('window.PORTRAIT_DATA = ')
#     json.dump(payload, f, separators=(',', ':'))
#     f.write(';\n')

# print('Total color cells exported:', len(cells))
import os, json, math
from PIL import Image, ImageFilter
import numpy as np
import cv2

IMG_PATH = 'new-photo3.jpeg'

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_JS = os.path.join(BASE_DIR, 'portrait-data.js')

COLS = 300
ROWS = 126
W, H = 1024, 576
CW = W / COLS
CH = H / ROWS

R_HAIR, R_FACE, R_EYE_L, R_EYE_R, R_BINDI, R_HAND, R_BODY = 1, 2, 3, 4, 5, 6, 7
# Clean, high-contrast ASCII ramp without bulky '8', '&', '$' blobs that blur small faces
RAMP = " .,:;-~=+*!?#%@"

def eye_local_coords(x, y, eye):
    dx = x - eye['cx']
    dy = y - eye['cy']
    ct, st = math.cos(eye['tilt']), math.sin(eye['tilt'])
    rx_p = dx * ct + dy * st
    ry_p = -dx * st + dy * ct
    u = rx_p / eye['rx']
    v = ry_p / eye['ry']
    if abs(u) >= 1.0:
        return None
    max_v = (1.0 - u * u) ** 0.75
    if abs(v) <= max_v:
        return (u, v / (max_v + 1e-6), max_v)
    return None

src_bgr = cv2.imread(IMG_PATH)
if src_bgr is None:
    raise FileNotFoundError(f"Could not open image at: {IMG_PATH}")

orig_gray = cv2.cvtColor(src_bgr, cv2.COLOR_BGR2GRAY)
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

oh, ow = src_bgr.shape[:2]
faces = face_cascade.detectMultiScale(orig_gray, scaleFactor=1.06, minNeighbors=4, minSize=(int(ow * 0.10), int(oh * 0.10)))

# Frame ALL detected faces together (supports 1 or 2+ people without cutting anyone off)
if len(faces) > 0:
    min_x = min(f[0] for f in faces)
    min_y = min(f[1] for f in faces)
    max_x = max(f[0] + f[2] for f in faces)
    max_y = max(f[1] + f[3] for f in faces)
    avg_fh = sum(f[3] for f in faces) / len(faces)

    cx_all = (min_x + max_x) * 0.5
    cy_all = (min_y + max_y) * 0.5
    span_w = max_x - min_x
    span_h = max_y - min_y

    crop_h = min(oh, int(max(span_h * 1.95, avg_fh * 2.55)))
    crop_w = min(ow, int(max(span_w * 1.45, crop_h * 1.18)))
    x1 = max(0, min(ow - crop_w, int(cx_all - crop_w * 0.5)))
    y1 = max(0, min(oh - crop_h, int(cy_all - crop_h * 0.38)))
    src_bgr = src_bgr[y1:y1 + crop_h, x1:x1 + crop_w]
    print(f"Detected {len(faces)} face(s); framed together ({crop_w}x{crop_h}).")

sh, sw = src_bgr.shape[:2]
scale = min((W * 0.74) / sw, H / sh)
nw, nh = int(sw * scale), int(sh * scale)
resized_bgr = cv2.resize(src_bgr, (nw, nh), interpolation=cv2.INTER_LANCZOS4)

# Smooth skin noise while preserving sharp facial edges
smooth_bgr = cv2.bilateralFilter(resized_bgr, d=7, sigmaColor=45, sigmaSpace=45)
gray_resized = cv2.cvtColor(smooth_bgr, cv2.COLOR_BGR2GRAY)

# Local adaptive lighting equalizer (CLAHE) so darker face & brighter face match in clarity
clahe = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(6, 6))
balanced_gray = clahe.apply(gray_resized)

canvas_gray = np.zeros((H, W), dtype=np.uint8)
x_off = W - nw - int(W * 0.02)
y_off = H - nh
canvas_gray[y_off:y_off+nh, x_off:x_off+nw] = balanced_gray

# Detect all faces on the fitted canvas
faces2 = face_cascade.detectMultiScale(canvas_gray, scaleFactor=1.06, minNeighbors=4, minSize=(65, 65))
face_mask = np.zeros((H, W), dtype=np.uint8)
eye_boxes = []

if len(faces2) > 0:
    # Sort faces left-to-right; primary face for camera zoom is the largest face
    primary_face = max(faces2, key=lambda b: b[2] * b[3])
    pfx, pfy, pfw, pfh = primary_face
    face_cx = pfx + pfw * 0.50
    face_cy = pfy + pfh * 0.52

    for (fx, fy, fw, fh) in faces2:
        fcx = fx + fw * 0.50
        fcy = fy + fh * 0.52
        frx = fw * 0.46
        fry = fh * 0.56
        cv2.ellipse(face_mask, (int(fcx), int(fcy)), (int(frx), int(fry)), 0, 0, 360, 1, -1)

        el = {'cx': fx + fw * 0.335, 'cy': fy + fh * 0.435, 'rx': fw * 0.095, 'ry': fh * 0.038, 'tilt': -0.02}
        er = {'cx': fx + fw * 0.665, 'cy': fy + fh * 0.435, 'rx': fw * 0.095, 'ry': fh * 0.038, 'tilt': 0.02}

        roi_gray = canvas_gray[fy:fy + int(fh * 0.65), fx:fx + fw]
        eyes = eye_cascade.detectMultiScale(roi_gray, scaleFactor=1.05, minNeighbors=4, minSize=(14, 10))
        valid_eyes = sorted(
            [e for e in eyes if fh * 0.33 <= (e[1] + e[3] * 0.5) <= fh * 0.52],
            key=lambda e: e[0]
        )
        if len(valid_eyes) >= 2:
            el_box, er_box = valid_eyes[0], valid_eyes[-1]
            if er_box[0] - el_box[0] > fw * 0.20:
                el['cx'] = fx + el_box[0] + el_box[2] * 0.5
                el['cy'] = fy + el_box[1] + el_box[3] * 0.52
                er['cx'] = fx + er_box[0] + er_box[2] * 0.5
                er['cy'] = fy + er_box[1] + er_box[3] * 0.52

        eye_boxes.append((el, er))
else:
    face_cx = x_off + nw * 0.50
    face_cy = y_off + nh * 0.36
    cv2.ellipse(face_mask, (int(face_cx), int(face_cy)), (int(nw * 0.24), int(nh * 0.22)), 0, 0, 360, 1, -1)
    el = {'cx': face_cx - nw * 0.08, 'cy': face_cy - nh * 0.03, 'rx': nw * 0.045, 'ry': nh * 0.018, 'tilt': -0.02}
    er = {'cx': face_cx + nw * 0.08, 'cy': face_cy - nh * 0.03, 'rx': nw * 0.045, 'ry': nh * 0.018, 'tilt': 0.02}
    eye_boxes.append((el, er))

EYE_L, EYE_R = eye_boxes[0]

# Crisp local edge detail so eyes, eyebrows, nose, and smiles stand out clearly
img_gray = Image.fromarray(canvas_gray)
raw_arr = np.array(img_gray, dtype=float)
blur_fine = np.array(img_gray.filter(ImageFilter.GaussianBlur(radius=0.8)), dtype=float)
blur_wide = np.array(img_gray.filter(ImageFilter.GaussianBlur(radius=8.0)), dtype=float)

detail_arr = blur_fine + 0.85 * (blur_fine - blur_wide)
detail_arr = np.clip(detail_arr, 0, 255)

fg_pixels = detail_arr[raw_arr > 12]
if len(fg_pixels) > 0:
    p_low = np.percentile(fg_pixels, 3)
    p_high = np.percentile(fg_pixels, 97)
    if p_high > p_low + 10:
        detail_arr = np.clip((detail_arr - p_low) / (p_high - p_low) * 240.0, 0, 255)

cells = []
for r in range(ROWS):
    y0, y1 = int(r * CH), max(int(r * CH) + 1, int((r + 1) * CH))
    cy = (r + 0.5) * CH
    iy = min(H - 1, int(cy))
    for c in range(COLS):
        x0, x1 = int(c * CW), max(int(c * CW) + 1, int((c + 1) * CW))
        cx = (c + 0.5) * CW
        ix = min(W - 1, int(cx))

        if raw_arr[y0:y1, x0:x1].mean() < 12.0:
            continue

        raw_v = detail_arr[y0:y1, x0:x1].mean()

        # Check if pixel falls inside ANY detected person's eyes
        eye_hit = None
        for (el_i, er_i) in eye_boxes:
            c_l = eye_local_coords(cx, cy, el_i)
            if c_l is not None:
                eye_hit = (R_EYE_L, c_l)
                break
            c_r = eye_local_coords(cx, cy, er_i)
            if c_r is not None:
                eye_hit = (R_EYE_R, c_r)
                break

        extra = {}
        if eye_hit is not None:
            region = eye_hit[0]
            extra = {'u': round(eye_hit[1][0], 3), 'v': round(eye_hit[1][1], 3)}
            norm_e = min(1.0, max(0.0, raw_v / 220.0))
            v = (norm_e ** 1.45) * 235.0
            threshold = -1.0
        elif face_mask[iy, ix] == 1:
            region = R_FACE
            v = min(230.0, (raw_v / 255.0) ** 1.08 * 230.0)
            threshold = 10.0
        else:
            # Keep background & shoulders stable (R_BODY) so group photo faces never warp
            region = R_BODY
            v = min(235.0, raw_v * 0.95)
            threshold = 14.0

        if v < threshold:
            continue

        idx = 0 if v < 12 else min(len(RAMP) - 1, max(1, int((v / 255.0) * (len(RAMP) - 1))))
        lum = int(min(255, 0 if v < 12 else (28 + v * 0.88)))

        if region in (R_EYE_L, R_EYE_R):
            u_int, v_int = int(round(extra['u'] * 100)), int(round(extra['v'] * 100))
        else:
            u_int, v_int = 0, 0

        cells.append([c, r, idx, lum, region, 0, 0, 0, u_int, v_int])

payload = {
    'cols': COLS,
    'rows': ROWS,
    'srcW': W,
    'srcH': H,
    'ramp': RAMP,
    'faceCenter': [round(face_cx / W, 4), round(face_cy / H, 4)],
    'eyes': {
        'left': {'cx': round(EYE_L['cx'] / W, 4), 'cy': round(EYE_L['cy'] / H, 4), 'rx': round(EYE_L['rx'] / W, 4), 'ry': round(EYE_L['ry'] / H, 4)},
        'right': {'cx': round(EYE_R['cx'] / W, 4), 'cy': round(EYE_R['cy'] / H, 4), 'rx': round(EYE_R['rx'] / W, 4), 'ry': round(EYE_R['ry'] / H, 4)},
    },
    'cells': cells
}

with open(OUT_JS, 'w') as f:
    f.write('// Auto-generated silver-white ASCII portrait\n')
    f.write('window.PORTRAIT_DATA = ')
    json.dump(payload, f, separators=(',', ':'))
    f.write(';\n')

print('Total monochrome cells exported:', len(cells))