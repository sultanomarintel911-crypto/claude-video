"""Logo The Grinds sebagai syiling 3D: tebal (ekstrusi), berpusing masuk, kilauan cahaya, bayang.

render(t_local, alpha) -> imej RGBA (ROI x ROI) untuk ditampal pada bingkai.
"""
import math

import cv2
import numpy as np

ROI = 1000          # saiz kanvas logo (px)
FACE = 520          # diameter muka syiling pada kedalaman 0
THICK = 0.24        # ketebalan relatif kepada jejari
LAYERS = 28
FOCAL = 1500.0


def _ease_out_back(x, s=1.4):
    x = min(1.0, max(0.0, x))
    x -= 1
    return x * x * ((s + 1) * x + s) + 1


def _ease(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


class Coin:
    def __init__(self, logo_path):
        lg = cv2.imread(logo_path, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255.0  # BGRA
        self.n = lg.shape[0]
        self.face = lg
        a = lg[..., 3]
        # tekstur tepi syiling: logam gelap dengan sedikit kilau
        self.edge_a = a
        self.src = np.float32([[0, 0], [self.n, 0], [self.n, self.n], [0, self.n]])
        yy, xx = np.mgrid[0:self.n, 0:self.n].astype(np.float32) / self.n
        self.xx, self.yy = xx, yy

    def _project(self, ry, rx, z_off, scale):
        r = 0.5
        pts = np.array([[-r, -r, z_off], [r, -r, z_off], [r, r, z_off], [-r, r, z_off]], np.float64)
        cy, sy, cx, sx = math.cos(ry), math.sin(ry), math.cos(rx), math.sin(rx)
        Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
        Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
        p = pts @ (Rx @ Ry).T * (FACE / scale)
        z = p[:, 2] + FOCAL
        u = ROI / 2 + p[:, 0] * FOCAL / z
        v = ROI / 2 + p[:, 1] * FOCAL / z
        return np.float32(np.stack([u, v], 1)), (Rx @ Ry) @ np.array([0, 0, -1.0])

    def render(self, t, alpha=1.0):
        """t = saat sejak kad penutup bermula."""
        p_in = _ease_out_back(t / 1.25)
        ry = math.radians(-95 * (1 - p_in) + 22 * math.sin(t * 1.1) * _ease((t - 1.0) / 1.0))
        rx = math.radians(17 - 6 * math.sin(t * 0.9 + 0.5) * _ease((t - 1.0) / 1.0))
        scale = 1.0 / (0.80 + 0.20 * _ease(t / 1.1))
        out = np.zeros((ROI, ROI, 4), np.float32)

        # bayang lembut di bawah syiling
        sh = np.zeros((ROI, ROI), np.float32)
        w = FACE / scale * (0.42 + 0.3 * abs(math.cos(ry)))
        cv2.ellipse(sh, (ROI // 2, int(ROI / 2 + FACE / scale * 0.62)), (int(w), int(FACE * 0.06)), 0, 0, 360, 1.0, -1)
        sh = cv2.GaussianBlur(sh, (0, 0), 28) * 0.55 * alpha
        out[..., 3] = sh

        def over(rgb, a):
            a = a[..., None]
            out[..., :3] = rgb * a + out[..., :3] * (1 - a)
            out[..., 3:] = a + out[..., 3:] * (1 - a)

        # ekstrusi: lapisan dari belakang ke depan
        normal_z = None
        for k in range(LAYERS, 0, -1):
            d = THICK * 0.5 * k / LAYERS
            dst, nrm = self._project(ry, rx, d, scale)
            M = cv2.getPerspectiveTransform(self.src, dst)
            a = cv2.warpPerspective(self.edge_a, M, (ROI, ROI), flags=cv2.INTER_LINEAR)
            # tepi logam: gelap di belakang, lebih cerah ke depan, kilau ikut sudut
            shade = 0.38 + 0.38 * (1 - k / LAYERS) ** 2 + 0.25 * max(0.0, math.sin(ry + 0.6))
            col = np.clip(np.array([0.16, 0.62, 0.86], np.float32) * shade * 1.35, 0, 1)   # tepi emas (BGR)
            over(np.broadcast_to(col, (ROI, ROI, 3)), a * alpha)
            normal_z = nrm

        # muka depan
        dst, nrm = self._project(ry, rx, 0.0, scale)
        M = cv2.getPerspectiveTransform(self.src, dst)
        face = cv2.warpPerspective(self.face, M, (ROI, ROI), flags=cv2.INTER_CUBIC)
        light = np.clip(0.55 + 0.55 * (-nrm[2]) + 0.12 * nrm[0], 0.35, 1.08)
        rgb = face[..., :3] * light
        # kilauan cahaya melintas (specular sweep) selepas syiling mendarat
        sweep_t = (t - 1.05) / 0.9
        if 0 < sweep_t < 1.2:
            band = np.float32(np.clip(1 - np.abs((self.xx + self.yy) - (-0.3 + 2.6 * sweep_t)) / 0.16, 0, 1)) ** 2
            bw = cv2.warpPerspective(band, M, (ROI, ROI), flags=cv2.INTER_LINEAR)
            rgb = rgb + bw[..., None] * 0.55
        # kilau lembut tetap dari atas-kiri
        over(np.clip(rgb, 0, 1), face[..., 3] * alpha)

        bgra = np.clip(out, 0, 1)
        rgba = bgra[..., [2, 1, 0, 3]]
        return (rgba * 255).astype(np.uint8)
