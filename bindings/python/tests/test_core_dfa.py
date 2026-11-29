"""
Detrended fluctuation analysis for ``symworx.core.dynamics``.

Run after:
    maturin develop --manifest-path bindings/python/Cargo.toml
"""

import pytest

from symworx.core import dynamics as dyn


def _xorshift(n, seed):
    """Same generator as the Rust DFA scaling test."""
    mask = (1 << 64) - 1
    state = seed & mask
    out = []
    for _ in range(n):
        state ^= (state << 13) & mask
        state &= mask
        state ^= state >> 7
        state ^= (state << 17) & mask
        state &= mask
        unit = (state >> 11) / float(1 << 53)
        out.append(unit * 2.0 - 1.0)
    return out


def test_dfa_default_windows_drop_alpha2_on_a_short_series():
    cfg = dyn.DfaConfig()
    assert cfg.order == 1
    assert cfg.min_repeats == 4
    assert cfg.always_alpha2 is False
    assert cfg.alpha_scales[0] == list(range(4, 17))
    assert cfg.alpha_scales[1] == list(range(16, 65))

    short = dyn.dfa([float((i * 3) % 7) for i in range(40)])
    assert short.alphas[0] is not None
    assert short.alphas[1] is None
    assert short.scales == list(range(4, 17))
    assert len(short.fluctuation) == len(short.scales)

    forced = dyn.DfaConfig(always_alpha2=True)
    kept = dyn.dfa([float((i * 5) % 9) for i in range(128)], forced)
    assert kept.alphas[1].scales == list(range(16, 65))
    assert dyn.dfa([float(i % 5) for i in range(40)], forced).alphas[1] is None

    both = dyn.dfa(_xorshift(256, 1))
    assert both.alphas[0] is not None
    assert both.alphas[1] is not None
    assert both.scales == list(range(4, 65))


def test_dfa_rejects_bad_input():
    with pytest.raises(ValueError, match="series is empty"):
        dyn.dfa([])
    with pytest.raises(ValueError, match="non-finite"):
        dyn.dfa([0.0, float("nan")])
    cfg = dyn.DfaConfig(order=0, alpha_scales=[[4, 8], [16, 24]], min_repeats=1)
    with pytest.raises(ValueError, match="polynomial order was zero"):
        dyn.dfa([0.0] * 32, cfg)
    with pytest.raises(ValueError, match="scale does not fit"):
        dyn.dfa([1.0] * 8)
    with pytest.raises(ValueError, match="fluctuation is not positive"):
        dyn.dfa([5.0] * 64, dyn.DfaConfig(alpha_scales=[[4, 8, 16], [16, 32]], min_repeats=1))


def test_dfa_white_noise_and_a_walk_land_near_the_known_exponents():
    noise = _xorshift(2048, 0x1234_5678_9ABC)
    white = dyn.dfa(noise)
    assert 0.35 < white.alphas[0].alpha < 0.75
    assert 0.35 < white.alphas[1].alpha < 0.75

    acc = 0.0
    walk = []
    for sample in noise:
        acc += sample
        walk.append(acc)
    integrated = dyn.dfa(walk)
    assert 1.15 < integrated.alphas[0].alpha < 1.85
    assert 1.15 < integrated.alphas[1].alpha < 1.85

    payload = white.to_dict()
    assert payload["scales"] == white.scales
    assert payload["alphas"][0]["alpha"] == white.alphas[0].alpha
    assert payload["alphas"][1]["scales"] == list(range(16, 65))
