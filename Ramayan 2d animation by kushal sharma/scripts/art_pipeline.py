"""Illustrated 2D asset post-processor: studio background removal & sprite normalization.

Usage:
  python3 art_pipeline.py key input.png output_rgba.png [--tol 52]
"""
import argparse
from collections import deque
import numpy as np
from PIL import Image, ImageFilter


def key_sprite(in_path: str, out_path: str, tol: float = 52.0, feather: float = 1.2):
    """Remove connected solid studio background via corner-sampled flood-fill + soft edge alpha."""
    im = Image.open(in_path).convert("RGBA")
    arr = np.array(im, dtype=np.float32)
    h, w, _ = arr.shape

    # Sample background color from the 4 corners (5x5 patches)
    corners = np.concatenate([
        arr[:5, :5, :3].reshape(-1, 3),
        arr[:5, -5:, :3].reshape(-1, 3),
        arr[-5:, :5, :3].reshape(-1, 3),
        arr[-5:, -5:, :3].reshape(-1, 3),
    ], axis=0)
    bg = np.median(corners, axis=0)

    dist = np.linalg.norm(arr[:, :, :3] - bg[None, None, :], axis=2)
    is_bg_cand = dist < tol

    # Flood-fill from image borders so interior matching colors are never punched out
    visited = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if is_bg_cand[y, x] and not visited[y, x]:
                visited[y, x] = True; q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if is_bg_cand[y, x] and not visited[y, x]:
                visited[y, x] = True; q.append((y, x))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg_cand[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    # Also remove large enclosed background pockets (e.g. inside bowstring or arm/tail loops)
    # while preserving small eye whites / highlights (< 120 px)
    interior_cand = (dist < tol * 0.65) & (~visited)
    comp_vis = np.zeros((h, w), dtype=bool)
    ys, xs = np.where(interior_cand)
    for sy, sx in zip(ys, xs):
        if comp_vis[sy, sx]:
            continue
        cq = deque([(int(sy), int(sx))])
        comp_vis[sy, sx] = True
        pts = [(int(sy), int(sx))]
        while cq:
            cy, cx = cq.popleft()
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < h and 0 <= nx < w and not comp_vis[ny, nx] and interior_cand[ny, nx]:
                    comp_vis[ny, nx] = True
                    cq.append((ny, nx))
                    pts.append((ny, nx))
        if len(pts) >= 120:
            for py, px in pts:
                visited[py, px] = True

    alpha = np.where(visited, 0.0, 255.0).astype(np.uint8)
    alpha_im = Image.fromarray(alpha, mode="L").filter(ImageFilter.GaussianBlur(radius=feather))
    # Tighten core opacity while keeping smooth edges
    a_np = np.array(alpha_im, dtype=np.float32)
    a_np = np.clip((a_np - 24.0) * (255.0 / 215.0), 0.0, 255.0).astype(np.uint8)

    out_arr = arr.astype(np.uint8)
    out_arr[:, :, 3] = a_np
    out_im = Image.fromarray(out_arr, mode="RGBA")
    # Crop to non-transparent bounding box with small padding
    bbox = out_im.getbbox()
    if bbox:
        pad = 12
        x0 = max(0, bbox[0] - pad); y0 = max(0, bbox[1] - pad)
        x1 = min(w, bbox[2] + pad); y1 = min(h, bbox[3] + pad)
        out_im = out_im.crop((x0, y0, x1, y1))
    out_im.save(out_path)
    print(f"[Art Pipeline] Keyed sprite -> {out_path} ({out_im.size[0]}x{out_im.size[1]})")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    kp = sub.add_parser("key")
    kp.add_argument("input")
    kp.add_argument("output")
    kp.add_argument("--tol", type=float, default=52.0)
    args = ap.parse_args()
    if args.cmd == "key":
        key_sprite(args.input, args.output, tol=args.tol)


if __name__ == "__main__":
    main()
