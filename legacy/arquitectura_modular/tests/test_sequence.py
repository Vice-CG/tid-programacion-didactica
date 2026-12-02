import numpy as np

from tid.core.models import DetectedMarker
from tid.core.sequence import order_left_to_right


def _marker(marker_id: int, x: float) -> DetectedMarker:
    corners = np.array([[x, 0], [x + 10, 0], [x + 10, 10], [x, 10]], dtype=np.float32)
    return DetectedMarker(id=marker_id, corners=corners)


def test_orders_by_x_regardless_of_detection_order():
    markers = [_marker(3, 300), _marker(1, 50), _marker(0, 500), _marker(2, 150)]
    assert order_left_to_right(markers) == [1, 2, 3, 0]


def test_empty():
    assert order_left_to_right([]) == []
