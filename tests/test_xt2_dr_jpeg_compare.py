import numpy as np

from tools.xt2_dr_jpeg_compare import BLOCK, block_luma, sample


def test_block_luma_and_sample_synthetic():
    rgb = np.zeros((BLOCK * 40, BLOCK * 40, 3), np.float32)
    for i in range(40):
        rgb[i * BLOCK:(i + 1) * BLOCK] = 5 * (i + 1)
    base = block_luma(rgb, np)
    assert base.shape == (1600,)
    b, o = sample(base, base + 3, np)
    assert all(abs(y - x - 3) < 1e-4 for x, y in zip(b, o))
