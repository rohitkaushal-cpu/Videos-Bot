"""Shimmer/shake test on the mp4: phase-correlate consecutive frames on a crop, then the jitter is the
frame-to-frame deviation from a smooth path (second difference of the measured displacement)."""
import subprocess, sys
import numpy as np, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
def frames(a, b, crop):
    w, h, x, y = crop
    r = subprocess.run([FF, "-loglevel", "error", "-ss", str(a), "-t", str(b - a), "-i", "renders/final.mp4",
                        "-vf", f"crop={w}:{h}:{x}:{y},format=gray", "-f", "rawvideo", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w).astype(np.float32)
def shift(f0, f1):
    F = np.fft.fft2(f0) * np.conj(np.fft.fft2(f1)); F /= np.abs(F) + 1e-9
    c = np.fft.ifft2(F).real; i, j = np.unravel_index(c.argmax(), c.shape)
    def sub(v, n, k):  # parabolic sub-pixel
        a, b, cc = v[(k - 1) % n], v[k], v[(k + 1) % n]; d = (a - cc) / (2 * (a - 2 * b + cc) + 1e-12); return d
    di = i + sub(c[:, j], c.shape[0], i); dj = j + sub(c[i, :], c.shape[1], j)
    if di > c.shape[0] / 2: di -= c.shape[0]
    if dj > c.shape[1] / 2: dj -= c.shape[1]
    return np.array([di, dj])
for name, a, b, crop in [("recovery hold", 40.0, 43.0, (512, 384, 900, 300)), ("legal hold", 70.0, 73.0, (512, 384, 700, 350)),
                         ("issuer register", 121.0, 124.0, (512, 384, 600, 500)), ("card 01 text", 25.0, 27.0, (512, 256, 150, 480)),
                         ("statement", 86.0, 87.5, (512, 256, 60, 340))]:
    F = frames(a, b, crop); d = np.array([shift(F[k], F[k + 1]) for k in range(len(F) - 1)])
    jit = np.abs(np.diff(d, axis=0)).max(1)
    print(f"{name:16} n={len(F)} mean move {np.abs(d).mean():.3f}px  jitter p95 {np.percentile(jit, 95):.3f}px  max {jit.max():.3f}px")
