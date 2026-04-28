"""Smoke tests for the ingredients sampling module."""
import pytest
from techzie.ingredients import (
    ANGLES,
    EMOTIONAL_HOOKS,
    FORMATS,
    PILLAR_BLENDS,
    TIMELINESS,
    WILDCARDS,
    SampledIngredients,
    sample,
)


def test_minimum_axis_counts():
    assert len(ANGLES) >= 12
    assert len(FORMATS) >= 12
    assert len(TIMELINESS) >= 6
    assert len(EMOTIONAL_HOOKS) >= 8
    assert len(PILLAR_BLENDS) >= 7
    assert len(WILDCARDS) >= 8


def test_sample_returns_correct_type():
    result = sample(seed=42)
    assert isinstance(result, SampledIngredients)


def test_sample_is_deterministic():
    a = sample(seed=99)
    b = sample(seed=99)
    assert a.angle == b.angle
    assert a.format == b.format
    assert a.timeliness == b.timeliness
    assert a.emotional_hook == b.emotional_hook
    assert a.pillar_blend == b.pillar_blend
    assert a.wildcards == b.wildcards
    assert a.seed == b.seed == 99


def test_sample_varies_with_seed():
    results = {sample(seed=i).angle for i in range(50)}
    # with 50 different seeds, we expect more than 1 unique angle sampled
    assert len(results) > 1


def test_locked_pillar_respected():
    pillar = PILLAR_BLENDS[2]
    for seed in range(10):
        result = sample(seed=seed, locked_pillar=pillar)
        assert result.pillar_blend == pillar


def test_locked_format_respected():
    fmt = FORMATS[3]
    for seed in range(10):
        result = sample(seed=seed, locked_format=fmt)
        assert result.format == fmt


def test_chaos_doubles_wildcards():
    normal = sample(seed=7, chaos=False)
    chaotic = sample(seed=7, chaos=True)
    assert len(chaotic.wildcards) > len(normal.wildcards)


def test_chaos_drops_one_constraint():
    """In chaos mode, either timeliness or emotional_hook becomes permissive."""
    permissive_keywords = ["any timeliness", "any emotion"]
    chaotic = sample(seed=42, chaos=True)
    dropped = (
        "any" in chaotic.timeliness.lower()
        or "any" in chaotic.emotional_hook.lower()
    )
    assert dropped


def test_to_dict_includes_all_fields():
    result = sample(seed=1)
    d = result.to_dict()
    for key in ("angle", "format", "timeliness", "emotional_hook", "pillar_blend", "wildcards", "seed"):
        assert key in d


def test_wildcards_are_subset_of_known():
    result = sample(seed=5)
    for wc in result.wildcards:
        assert wc in WILDCARDS


def test_combinatorial_coverage():
    """Rough check that the axis sizes give at least 100K combinations."""
    combos = len(ANGLES) * len(FORMATS) * len(TIMELINESS) * len(EMOTIONAL_HOOKS) * len(PILLAR_BLENDS) * len(WILDCARDS)
    assert combos >= 100_000
