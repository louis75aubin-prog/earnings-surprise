"""Tests de stats.py."""

import math

import numpy as np
import pandas as pd
import pytest

import stats


def test_wilson_interval_known_value():
    low, high = stats.wilson_interval(50, 100)
    assert low == pytest.approx(0.4038, abs=1e-4)
    assert high == pytest.approx(0.5962, abs=1e-4)


def test_wilson_interval_stays_in_unit_interval():
    for k, n in [(0, 10), (10, 10), (1, 3)]:
        low, high = stats.wilson_interval(k, n)
        assert 0 <= low <= k / n <= high <= 1


def test_wilson_interval_empty():
    assert all(math.isnan(x) for x in stats.wilson_interval(0, 0))


def _data(reactions_by_ticker):
    rows = [
        {"Ticker": ticker, "Surprise (%)": surprise, "Réaction (%)": reaction}
        for ticker, values in reactions_by_ticker.items()
        for surprise, reaction in values
    ]
    return pd.DataFrame(rows)


def test_cluster_bootstrap_is_degenerate_when_every_firm_is_identical():
    data = _data({t: [(5.0, 1.0), (-5.0, -2.0)] for t in "ABCD"})
    low, high = stats.cluster_bootstrap(data, stats.beat_mean, n_boot=200)
    assert low == pytest.approx(1.0) and high == pytest.approx(1.0)


def test_cluster_bootstrap_resamples_whole_firms():
    # Deux entreprises : l'une réagit toujours +1, l'autre toujours -1. Chaque tirage
    # garde les 8 résultats d'une entreprise ensemble, donc la moyenne ne prend que
    # les valeurs -1, 0 et +1.
    data = _data({"UP": [(5.0, 1.0)] * 8, "DOWN": [(5.0, -1.0)] * 8})
    groups = [g for _, g in data.groupby("Ticker")]
    rng = np.random.default_rng(0)
    means = {
        float(pd.concat([groups[i] for i in rng.integers(0, 2, 2)])["Réaction (%)"].mean())
        for _ in range(100)
    }
    assert means <= {-1.0, 0.0, 1.0}
    low, high = stats.cluster_bootstrap(data, stats.beat_mean, n_boot=500)
    assert low == pytest.approx(-1.0) and high == pytest.approx(1.0)


def test_cluster_bootstrap_is_reproducible():
    rng = np.random.default_rng(1)
    data = _data({f"T{i}": [(rng.normal(), rng.normal()) for _ in range(8)] for i in range(10)})
    first = stats.cluster_bootstrap(data, stats.beat_mean, n_boot=300)
    assert stats.cluster_bootstrap(data, stats.beat_mean, n_boot=300) == first


def test_hit_rates_and_means():
    data = _data({"A": [(10.0, 2.0), (5.0, -1.0), (-3.0, -4.0), (-1.0, 1.0)]})
    assert stats.beat_hit_rate(data) == pytest.approx(0.5)
    assert stats.miss_hit_rate(data) == pytest.approx(0.5)
    assert stats.beat_mean(data) == pytest.approx(0.5)
    assert stats.miss_mean(data) == pytest.approx(-1.5)
