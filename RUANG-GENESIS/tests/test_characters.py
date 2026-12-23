"""Semua karakter Character Bible dapat dirender, identitas dasar terjaga, semua properti dapat digambar."""
import numpy as np
import pytest

import character
from animate import pose_at
from character import PROPS, bible, draw_character

CHARS = sorted(bible()["characters"])


def _alpha(img):
    return np.asarray(img)[..., 3] > 40


@pytest.mark.parametrize("cid", CHARS)
def test_character_renders(cid):
    img, hip = draw_character(pose_at("idle", 0.5, 3.0), cid, px_per_unit=4.0, ss=1, glow=False, quality="draft")
    a = _alpha(img)
    assert a.sum() > 300, f"{cid}: hampir tidak ada piksel karakter"
    h = np.where(a.any(axis=1))[0]
    w = np.where(a.any(axis=0))[0]
    assert (h[-1] - h[0]) > (w[-1] - w[0]) * 0.6 or cid.startswith(("gajah", "kereta")), f"{cid}: proporsi tidak wajar"


def test_no_prophet_characters():
    for cid, c in bible()["characters"].items():
        name = (cid + " " + str(c.get("name", ""))).lower()
        assert "nabi" not in name and "rasul" not in name, cid


def test_main_character_identity():
    img, _ = draw_character(pose_at("idle", 0.0, 3.0), "rg-main", px_per_unit=6.0, ss=1, quality="draft")
    arr = np.asarray(img)
    a = arr[..., 3] > 40
    rows = np.where(a.any(axis=1))[0]
    top = arr[rows[0]: rows[0] + (rows[-1] - rows[0]) // 4]          # seperempat atas: kepala hitam + mata putih
    vis = top[top[..., 3] > 40][:, :3].astype(int)
    assert (vis.sum(axis=1) < 120).mean() > 0.3, "kepala tidak lagi didominasi hitam"
    assert (vis.min(axis=1) > 200).any(), "mata putih tidak terlihat"


@pytest.mark.parametrize("prop", PROPS)
def test_prop_renders(prop):
    pose = pose_at("idle", 0.5, 3.0)
    pose.prop_R = prop
    img, _ = draw_character(pose, "rg-main", px_per_unit=4.0, ss=1, glow=False, quality="draft")
    assert _alpha(img).sum() > 300
