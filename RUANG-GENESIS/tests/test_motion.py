"""Setiap aksi di pustaka gerak benar-benar bergerak (pose berubah terhadap waktu) dan menghasilkan nilai valid."""
import math
from dataclasses import asdict

import pytest

from animate import ACTIONS, pose_at


def _vec(p):
    v = []
    for x in asdict(p).values():
        if isinstance(x, (int, float)) and not isinstance(x, bool):
            v.append(float(x))
        elif isinstance(x, tuple):
            v += [float(y) for y in x if isinstance(y, (int, float))]
    return v


@pytest.mark.parametrize("action", sorted(ACTIONS))
def test_action_moves(action):
    poses = [_vec(pose_at(action, t, 4.0)) for t in (0.1, 0.9, 1.7, 2.6, 3.5)]
    for v in poses:
        assert all(math.isfinite(x) for x in v), f"{action}: nilai tidak valid"
    change = max(sum(abs(a - b) for a, b in zip(poses[0], v)) for v in poses[1:])
    assert change > 0.05, f"{action}: tidak ada gerak (perubahan {change:.4f})"
