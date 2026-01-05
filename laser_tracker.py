import cv2, numpy as np
from collections import deque
import math

class LaserTracker:
    def __init__(self, max_jump=80, dist_weight=0.2, score_margin=25, smooth_window=5):
        self.prev = None
        self.max_jump = max_jump          # pixels allowed without "strong evidence"
        self.dist_weight = dist_weight    # penalty per pixel of movement
        self.score_margin = score_margin  # how much better a far candidate must be
        self.hist = deque(maxlen=smooth_window)

    def update(self, frame_bgr):
        b, g, r = cv2.split(frame_bgr)
        gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)

        bright = (gray > 235).astype(np.uint8) * 255
        bright = cv2.morphologyEx(bright, cv2.MORPH_OPEN, np.ones((3,3), np.uint8))

        num, labels, stats, centroids = cv2.connectedComponentsWithStats(bright, connectivity=8)

        candidates = []
        for i in range(1, num):
            x, y, w, h, area = stats[i]
            if area < 3 or area > 2000:
                continue

            pad = 6
            x0 = max(0, x - pad); y0 = max(0, y - pad)
            x1 = min(frame_bgr.shape[1], x + w + pad)
            y1 = min(frame_bgr.shape[0], y + h + pad)

            roi_r = r[y0:y1, x0:x1].astype(np.int16)
            roi_g = g[y0:y1, x0:x1].astype(np.int16)
            roi_b = b[y0:y1, x0:x1].astype(np.int16)

            red_dom = roi_r - np.maximum(roi_g, roi_b)
            red_edge_score = int(np.max(red_dom))

            cx, cy = centroids[i]
            candidates.append(((int(cx), int(cy)), red_edge_score, area))

        if not candidates:
            return None

        # choose best with temporal gating
        # base best = highest red_edge_score
        candidates.sort(key=lambda x: x[1], reverse=True)
        best_pt, best_score, best_area = candidates[0]

        if self.prev is None:
            chosen = (best_pt, best_score)
        else:
            px, py = self.prev
            # compute distance-adjusted scores
            best_adj = -1e9
            best_c = None
            for pt, score, area in candidates:
                dx = pt[0] - px
                dy = pt[1] - py
                dist = math.hypot(dx, dy)
                adj = score - self.dist_weight * dist
                if adj > best_adj:
                    best_adj = adj
                    best_c = (pt, score, dist)

            (pt_near, score_near, dist_near) = best_c

            # teleport rule: only switch far away if it's significantly better
            dx = best_pt[0] - px
            dy = best_pt[1] - py
            dist_best = math.hypot(dx, dy)

            if dist_best > self.max_jump and (best_score < score_near + self.score_margin):
                # stick near prev
                chosen = (pt_near, score_near)
            else:
                # take distance-adjusted winner
                chosen = (pt_near, score_near)

        # light smoothing (removes single-frame jumps)
        self.hist.append(chosen[0])
        sx = int(sum(p[0] for p in self.hist) / len(self.hist))
        sy = int(sum(p[1] for p in self.hist) / len(self.hist))

        self.prev = (sx, sy)
        return (sx, sy)
