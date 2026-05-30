from typing import Dict, List, Tuple
import numpy as np

class CentroidTracker:
    def __init__(self, max_disappeared: int = 15, max_distance: int = 80):
        self.next_object_id = 1
        self.objects: Dict[int, Tuple[int, int, int, int]] = {}
        self.disappeared: Dict[int, int] = {}
        self.max_disappeared = max_disappeared
        self.max_distance = max_distance

    def register(self, bbox: Tuple[int, int, int, int]) -> int:
        object_id = self.next_object_id
        self.next_object_id += 1
        self.objects[object_id] = bbox
        self.disappeared[object_id] = 0
        return object_id

    def deregister(self, object_id: int) -> None:
        del self.objects[object_id]
        del self.disappeared[object_id]

    def update(self, detections: List[Tuple[int, int, int, int]]) -> Dict[int, Tuple[int, int, int, int]]:
        if len(detections) == 0:
            for object_id in list(self.disappeared.keys()):
                self.disappeared[object_id] += 1
                if self.disappeared[object_id] > self.max_disappeared:
                    self.deregister(object_id)
            return self.objects

        input_centroids = np.zeros((len(detections), 2), dtype="int")
        for (i, (x, y, w, h)) in enumerate(detections):
            input_centroids[i] = (int(x + w / 2), int(y + h / 2))

        if len(self.objects) == 0:
            for bbox in detections:
                self.register(bbox)
        else:
            object_ids = list(self.objects.keys())
            object_centroids = np.zeros((len(object_ids), 2), dtype="int")
            for (i, object_id) in enumerate(object_ids):
                (x, y, w, h) = self.objects[object_id]
                object_centroids[i] = (int(x + w / 2), int(y + h / 2))

            distance_matrix = np.linalg.norm(object_centroids[:, None] - input_centroids[None, :], axis=2)
            rows = distance_matrix.min(axis=1).argsort()
            cols = distance_matrix.argmin(axis=1)[rows]

            assigned_rows = set()
            assigned_cols = set()
            for (row, col) in zip(rows, cols):
                if row in assigned_rows or col in assigned_cols:
                    continue
                if distance_matrix[row, col] > self.max_distance:
                    continue
                object_id = object_ids[row]
                self.objects[object_id] = detections[col]
                self.disappeared[object_id] = 0
                assigned_rows.add(row)
                assigned_cols.add(col)

            for i, object_id in enumerate(object_ids):
                if i not in assigned_rows:
                    self.disappeared[object_id] += 1
                    if self.disappeared[object_id] > self.max_disappeared:
                        self.deregister(object_id)

            for j, bbox in enumerate(detections):
                if j not in assigned_cols:
                    self.register(bbox)

        return self.objects
