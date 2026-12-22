import argparse
import json
import math
import sys
import tempfile
import time
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.optimize import linear_sum_assignment

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from ai_engine.trackers.bytetrack import ByteTracker


def read_frames(archive, name, predictions):
    frames = defaultdict(list)
    for line in archive.read(name).decode().splitlines():
        row = line.split()
        frame = frames[int(row[0])]
        if row[2] != "Car":
            continue
        box = list(map(float, row[6:10]))
        if box[2] <= box[0] or box[3] <= box[1]:
            continue
        value = 1 / (1 + math.exp(-float(row[-1]))) if predictions else int(row[1])
        frame.append((value, box))
    return frames


def evaluate(algorithm, truth, detections, ocsort):
    tracker = ByteTracker() if algorithm == "ByteTrack" else ocsort(det_thresh=0.4)
    counts = Counter()
    last = {}
    associations = Counter()
    times = []
    for frame in range(max(max(truth), max(detections)) + 1):
        det = detections.get(frame, [])
        boxes = np.array([b for _, b in det]).reshape(-1, 4)
        scores = np.array([s for s, _ in det])
        inputs = np.column_stack((boxes, scores))
        start = time.perf_counter()
        if algorithm == "ByteTrack":
            tracked = tracker._associate(boxes, scores, [2] * len(det))
            out = [(i, b) for i, b, _, _ in tracked]
        else:
            tracked = tracker.update(inputs, (1, 1), (1, 1))
            out = [(int(r[4]), r[:4]) for r in tracked]
        times.append(time.perf_counter() - start)
        gt = truth.get(frame, [])
        counts.update(frames=1, gt=len(gt), predicted=len(out))
        if not gt or not out:
            continue
        a = np.array([b for _, b in gt])[:, None, :]
        b = np.array([b for _, b in out])[None, :, :]
        inter = np.maximum(0, np.minimum(a[..., 2:], b[..., 2:]) - np.maximum(a[..., :2], b[..., :2])).prod(-1)
        iou = inter / ((a[..., 2:] - a[..., :2]).prod(-1) + (b[..., 2:] - b[..., :2]).prod(-1) - inter)
        valid = iou >= 0.5
        for i, j in zip(*np.nonzero(valid)):
            associations[gt[i][0], out[j][0]] += 1
        cost = np.where(valid, -iou, max(iou.shape) + 1)
        for i, j in zip(*linear_sum_assignment(cost)):
            if valid[i, j]:
                g, p = gt[i][0], out[j][0]
                counts['matches'] += 1
                counts['switches'] += g in last and last[g] != p
                last[g] = p
    if associations:
        rows = {v: i for i, v in enumerate(sorted({g for g, _ in associations}))}
        cols = {v: i for i, v in enumerate(sorted({p for _, p in associations}))}
        overlap = np.zeros((len(rows), len(cols)), dtype=int)
        for (g, p), n in associations.items():
            overlap[rows[g], cols[p]] = n
        counts['idtp'] = int(overlap[linear_sum_assignment(-overlap)].sum())
    counts['tracking_seconds'] = sum(times)
    return counts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('oc_zip', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    folder = ROOT / 'data/kitti-tracking'
    results = {}
    with tempfile.TemporaryDirectory() as tmp, ZipFile(args.oc_zip) as src, ZipFile(folder/'data_tracking_label_2.zip') as labels, ZipFile(folder/'data_tracking_det_2_regionlets.zip') as refs:
        package = Path(tmp) / 'ocsort_tracker'
        package.mkdir()
        for module in ('association', 'ocsort', 'kalmanfilter'):
            (package / (module + '.py')).write_bytes(src.read('OC_SORT-master/trackers/ocsort_tracker/' + module + '.py'))
        sys.path.insert(0, tmp)
        from ocsort_tracker.ocsort import OCSort
        for index in range(21):
            name = f'{index:04}.txt'
            truth = read_frames(labels, 'training/label_02/' + name, False)
            det = read_frames(refs, 'training/det_02/' + name, True)
            results[name] = {algo: evaluate(algo, truth, det, OCSort) for algo in ('ByteTrack', 'OC-SORT')}
    summary = {}
    for algo in ('ByteTrack', 'OC-SORT'):
        total = sum((v[algo] for v in results.values()), Counter())
        summary[algo] = dict(total, idf1=2*total['idtp']/(total['gt']+total['predicted']),
                             missed=total['gt']-total['matches'], unmatched_outputs=total['predicted']-total['matches'],
                             tracker_fps=total['frames']/total['tracking_seconds'])
    report = dict(protocol='Local car-only association evaluation. All valid car boxes, IoU >= 0.5, no KITTI ignore-region processing. Regionlet margins mapped by sigmoid. ByteTrack defaults without edge-exit heuristic; OC-SORT threshold 0.4 and other defaults. Independent sequence IDs. FPS excludes detector and scoring. Not official leaderboard metrics.', summary=summary, sequences=results)
    args.output.write_text(json.dumps(report, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
