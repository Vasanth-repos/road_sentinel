"""Camera-local ByteTrack adapted from RoadSentinel_AI/src/roadsentinel/bytetrack.py."""

import numpy as np

from .temporary import TemporaryTrack

def linear_sum_assignment(cost):
    if cost.shape[0] > cost.shape[1]:
        cols, rows = linear_sum_assignment(cost.T)
        return rows, cols
    n, m = cost.shape
    u, v = np.zeros(n + 1), np.zeros(m + 1)
    owner, parent = np.zeros(m + 1, int), np.zeros(m + 1, int)
    for row in range(1, n + 1):
        owner[0] = row
        column = 0
        slack = np.full(m + 1, np.inf)
        used = np.zeros(m + 1, bool)
        while owner[column]:
            used[column] = True
            i = owner[column]
            free = np.flatnonzero(~used)
            reduced = cost[i - 1, free - 1] - u[i] - v[free]
            better = reduced < slack[free]
            slack[free[better]] = reduced[better]
            parent[free[better]] = column
            column = free[np.argmin(slack[free])]
            delta = slack[column]
            u[owner[used]] += delta
            v[used] -= delta
            slack[free] -= delta
        while column:
            owner[column] = owner[parent[column]]
            column = parent[column]
    cols = np.flatnonzero(owner[1:])
    return owner[cols + 1] - 1, cols

NEW, TRACKED, LOST, REMOVED = 0, 1, 2, 3

class KalmanFilterXYAH:
    def __init__(self):
        self.F = np.eye(8)
        for i in range(4):
            self.F[i, 4 + i] = 1.0
        self.H = np.eye(4, 8)
        self.wp, self.wv = 1.0 / 20, 1.0 / 160

    def initiate(self, z):
        mean = np.r_[z, np.zeros(4)]
        h = z[3]
        std = [2 * self.wp * h, 2 * self.wp * h, 1e-2, 2 * self.wp * h,
               10 * self.wv * h, 10 * self.wv * h, 1e-5, 10 * self.wv * h]
        return mean, np.diag(np.square(std))

    def predict(self, mean, cov):
        h = mean[3]
        std = [self.wp * h, self.wp * h, 1e-2, self.wp * h, self.wv * h, self.wv * h, 1e-5, self.wv * h]
        Q = np.diag(np.square(std))
        return self.F @ mean, self.F @ cov @ self.F.T + Q

    def update(self, mean, cov, z):
        h = mean[3]
        R = np.diag(np.square([self.wp * h, self.wp * h, 1e-1, self.wp * h]))
        S = self.H @ cov @ self.H.T + R
        K = np.linalg.solve(S, self.H @ cov).T
        mean = mean + K @ (z - self.H @ mean)
        cov = cov - K @ S @ K.T
        return mean, cov

def xyxy_to_xyah(b):
    w, h = b[2] - b[0], max(1e-3, b[3] - b[1])
    return np.array([b[0] + w / 2, b[1] + h / 2, w / h, h], float)

def xyah_to_xyxy(m):
    w = m[2] * m[3]
    return np.array([m[0] - w / 2, m[1] - m[3] / 2, m[0] + w / 2, m[1] + m[3] / 2], float)

def iou_matrix(a, b):
    if len(a) == 0 or len(b) == 0:
        return np.zeros((len(a), len(b)))
    a, b = np.asarray(a, float), np.asarray(b, float)
    x1 = np.maximum(a[:, None, 0], b[None, :, 0]); y1 = np.maximum(a[:, None, 1], b[None, :, 1])
    x2 = np.minimum(a[:, None, 2], b[None, :, 2]); y2 = np.minimum(a[:, None, 3], b[None, :, 3])
    inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    aa = (a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1]); ab = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1])
    return inter / (aa[:, None] + ab[None, :] - inter + 1e-9)

def assign(cost, thresh):
    if cost.size == 0:
        return [], list(range(cost.shape[0])), list(range(cost.shape[1]))
    c = cost.copy()
    c[c > thresh] = 1e6
    r, k = linear_sum_assignment(c)
    matches = [(i, j) for i, j in zip(r, k) if cost[i, j] <= thresh]
    mr = {i for i, _ in matches}; mc = {j for _, j in matches}
    return matches, [i for i in range(cost.shape[0]) if i not in mr], [j for j in range(cost.shape[1]) if j not in mc]

class _Track:
    kf = KalmanFilterXYAH()

    def __init__(self, box, score, cls):
        self.box = np.asarray(box, float)
        self.score, self.cls = float(score), int(cls)
        self.mean = self.cov = None
        self.state = NEW
        self.confirmed = False
        self.public_id = None
        self.hits = 1
        self.frame_id = self.start_frame = 0

    def predict(self):
        m = self.mean.copy()
        if self.state != TRACKED:
            m[7] = 0
        self.mean, self.cov = self.kf.predict(m, self.cov)

    def kf_box(self):
        return xyah_to_xyxy(self.mean) if self.mean is not None else self.box

    def activate(self, frame_id, confirmed):
        self.mean, self.cov = self.kf.initiate(xyxy_to_xyah(self.box))
        self.state = TRACKED
        self.confirmed = confirmed
        self.frame_id = self.start_frame = frame_id

    def update(self, det, frame_id, confirm=True):
        self.mean, self.cov = self.kf.update(self.mean, self.cov, xyxy_to_xyah(det.box))
        self.box, self.score, self.cls = det.box, det.score, det.cls
        self.state = TRACKED
        self.confirmed = self.confirmed or confirm
        self.frame_id = frame_id

class ByteTracker:
    def __init__(self, track_thresh=0.40, low_thresh=0.1, new_track_thresh=None, match_thresh=0.8,
                 track_buffer=30, min_box_area=10, low_match_thresh=0.7,
                 min_hits=2):
        self.track_thresh = track_thresh
        self.low_thresh = low_thresh
        self.new_thresh = new_track_thresh if new_track_thresh is not None else track_thresh + 0.1
        self.match_thresh = match_thresh
        self.low_match_thresh = low_match_thresh
        self.min_hits = min_hits
        self.buffer = track_buffer
        self.min_area = min_box_area
        self.frame_id = 0
        self.tracked, self.lost = [], []
        self._next_id = 1

    @staticmethod
    def _exited(t, frame_wh, margin=4):
        w, h = frame_wh
        x1, y1, x2, y2 = t.box
        at_edge = x1 <= margin or y1 <= margin or x2 >= w - 1 - margin or y2 >= h - 1 - margin
        moving = t.mean is not None and np.hypot(t.mean[4], t.mean[5]) > 0.5
        return at_edge and moving

    def _dist(self, tracks, dets, fuse=False):

        db = [d.box for d in dets]

        iou = np.maximum(iou_matrix([t.kf_box() for t in tracks], db), iou_matrix([t.box for t in tracks], db))
        if fuse and len(dets):
            iou = iou * np.array([d.score for d in dets])[None, :]
        same_class = np.equal.outer([t.cls for t in tracks], [d.cls for d in dets])
        return np.where(same_class, 1.0 - iou, 1e6)

    def _associate(self, xyxy, scores, classes, frame_wh=None):
        """Returns list of (public_id, box_xyxy, score, class_id) for confirmed, currently-visible tracks.
        frame_wh=(w, h) lets the tracker drop vehicles that just drove out of the picture, so their
        ID is not given to a different vehicle entering at the same edge."""
        self.frame_id += 1
        fid = self.frame_id
        dets = [_Track(b, s, c) for b, s, c in zip(xyxy, scores, classes)
                if (b[2] - b[0]) * (b[3] - b[1]) >= self.min_area and s > self.low_thresh]
        high = [d for d in dets if d.score >= self.track_thresh]
        low = [d for d in dets if d.score < self.track_thresh]

        unconfirmed = [t for t in self.tracked if not t.confirmed]
        active = [t for t in self.tracked if t.confirmed]
        pool = active + [t for t in self.lost if fid - t.frame_id <= self.buffer + 1]
        for t in pool + unconfirmed:
            t.predict()

        now_tracked = []

        m, u_t, u_d = assign(self._dist(pool, high), self.match_thresh)
        for i, j in m:
            pool[i].update(high[j], fid)
            now_tracked.append(pool[i])

        rest = [pool[i] for i in u_t if pool[i].state == TRACKED]
        m2, u_t2, _ = assign(self._dist(rest, low, fuse=False), self.low_match_thresh)
        for i, j in m2:
            rest[i].update(low[j], fid)
            now_tracked.append(rest[i])
        still_lost = [pool[i] for i in u_t if pool[i].state == LOST]
        newly_lost = [rest[i] for i in u_t2]
        for t in newly_lost:
            t.state = LOST
        if frame_wh is not None:
            newly_lost = [t for t in newly_lost if not self._exited(t, frame_wh)]

        high_left = [high[j] for j in u_d]
        m3, u_un, u_d3 = assign(self._dist(unconfirmed, high_left), 0.7)
        for i, j in m3:
            unconfirmed[i].hits += 1
            unconfirmed[i].update(high_left[j], fid, confirm=unconfirmed[i].hits >= self.min_hits)
            now_tracked.append(unconfirmed[i])
        for i in u_un:
            if fid - unconfirmed[i].frame_id <= 1:
                now_tracked.append(unconfirmed[i])


        for j in u_d3:
            d = high_left[j]
            if d.score >= self.new_thresh:
                d.activate(fid, confirmed=(fid == 1 or self.min_hits <= 1))
                now_tracked.append(d)

        lost = [t for t in newly_lost + still_lost if fid - t.frame_id <= self.buffer]
        self.tracked = [t for t in now_tracked]
        self.lost = lost

        if self.tracked and self.lost:
            iou = iou_matrix([t.kf_box() for t in self.lost], [t.kf_box() for t in self.tracked])
            self.lost = [t for k, t in enumerate(self.lost)
                         if not any(other.cls == t.cls and overlap >= 0.85
                                    for other, overlap in zip(self.tracked, iou[k]))]
        out = []
        for t in self.tracked:
            if t.confirmed and t.state == TRACKED and t.frame_id == fid:
                if t.public_id is None:
                    t.public_id = self._next_id
                    self._next_id += 1
                out.append((t.public_id, t.box, t.score, t.cls))
        return out

    def update(self, detections):
        by_box = {(d.class_id, (d.x1, d.y1, d.x2, d.y2)): d for d in sorted(detections, key=lambda d: d.confidence)
                  if d.x2 > d.x1 and d.y2 > d.y1 and np.isfinite([d.x1, d.y1, d.x2, d.y2, d.confidence]).all()}
        matches = self._associate([box for _, box in by_box], [d.confidence for d in by_box.values()],
                                  [cls for cls, _ in by_box], (640, 480))
        return tuple(TemporaryTrack(track_id, by_box[cls, tuple(box)]) for track_id, box, _, cls in matches)
