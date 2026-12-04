"""Tests hors ligne de main.py : aucun appel à Yahoo Finance."""

import datetime as dt
import math

import pandas as pd
import pytest

from main import (
    MARKET_HOURS,
    announcement_moment,
    benchmark_for,
    event_window,
    surprise_pct,
    window_return,
)

NY_OPEN, NY_CLOSE = MARKET_HOURS["America/New_York"]


def ny(text: str) -> pd.Timestamp:
    return pd.Timestamp(text, tz="America/New_York")


@pytest.mark.parametrize(
    "time, expected",
    [
        ("2026-07-30 07:00", "avant ouverture"),
        ("2026-07-30 09:29", "avant ouverture"),
        ("2026-07-30 09:30", "heure incertaine"),
        ("2026-07-30 12:00", "heure incertaine"),
        ("2026-07-30 16:00", "après clôture"),
        ("2026-07-30 16:05", "après clôture"),
    ],
)
def test_announcement_moment(time, expected):
    assert announcement_moment(ny(time), NY_OPEN, NY_CLOSE) == expected


def test_announcement_moment_uses_local_exchange_time():
    # 16:05 à New York = 22:05 à Paris : après la clôture parisienne (17:30)
    paris = ny("2026-07-30 16:05").tz_convert("Europe/Paris")
    paris_open, paris_close = MARKET_HOURS["default"]
    assert announcement_moment(paris, paris_open, paris_close) == "après clôture"
    # 07:00 à New York = 13:00 à Paris : en pleine séance parisienne
    paris = ny("2026-07-30 07:00").tz_convert("Europe/Paris")
    assert announcement_moment(paris, paris_open, paris_close) == "heure incertaine"


# Lundi 27 juillet au vendredi 31 juillet 2026, puis lundi 3 août
DAYS = [dt.date(2026, 7, d) for d in (27, 28, 29, 30, 31)] + [dt.date(2026, 8, 3)]
THU = dt.date(2026, 7, 30)


@pytest.mark.parametrize(
    "moment, expected",
    [
        ("avant ouverture", (dt.date(2026, 7, 29), THU)),
        ("après clôture", (THU, dt.date(2026, 7, 31))),
        ("heure incertaine", (dt.date(2026, 7, 29), dt.date(2026, 7, 31))),
    ],
)
def test_event_window(moment, expected):
    assert event_window(DAYS, THU, moment) == expected


def test_event_window_on_a_weekend_spans_previous_and_next_sessions():
    saturday = dt.date(2026, 8, 1)
    for moment in ("avant ouverture", "après clôture", "heure incertaine"):
        assert event_window(DAYS, saturday, moment) == (dt.date(2026, 7, 31), dt.date(2026, 8, 3))


def test_event_window_outside_price_history():
    assert event_window(DAYS, dt.date(2026, 7, 27), "avant ouverture") is None
    assert event_window(DAYS, dt.date(2026, 8, 3), "après clôture") is None


def test_window_return():
    prices = pd.Series([100.0, 102.0, 99.0, 110.0], index=DAYS[:4])
    assert window_return(prices, DAYS[0], DAYS[1]) == pytest.approx(2.0)
    assert window_return(prices, DAYS[1], DAYS[3]) == pytest.approx(110 / 102 * 100 - 100)


def test_window_return_falls_back_to_surrounding_sessions():
    # Indice fermé le jeudi : on prend la clôture précédente et la suivante
    prices = pd.Series([100.0, 105.0], index=[dt.date(2026, 7, 29), dt.date(2026, 7, 31)])
    assert window_return(prices, THU, THU) == pytest.approx(5.0)
    assert math.isnan(window_return(prices, dt.date(2026, 7, 28), dt.date(2026, 7, 28)))


@pytest.mark.parametrize(
    "estimate, actual, yahoo, expected",
    [
        (2.0, 2.5, 25.0, 25.0),  # surprise fournie par Yahoo
        (2.0, 2.5, float("nan"), 25.0),
        (-1.0, -0.5, float("nan"), 50.0),  # perte moins forte que prévu : bonne surprise
        (-1.0, -1.5, float("nan"), -50.0),
    ],
)
def test_surprise_pct(estimate, actual, yahoo, expected):
    row = {"EPS Estimate": estimate, "Reported EPS": actual, "Surprise(%)": yahoo}
    assert surprise_pct(row) == pytest.approx(expected)


def test_surprise_pct_undefined_without_estimate():
    for estimate in (0.0, float("nan")):
        row = {"EPS Estimate": estimate, "Reported EPS": 1.0, "Surprise(%)": float("nan")}
        assert math.isnan(surprise_pct(row))


@pytest.mark.parametrize(
    "ticker, expected",
    [("AMZN", "^GSPC"), ("AIR.PA", "^FCHI"), ("AZN.L", "^FTSE"), ("NOVO-B.CO", "^OMXC25"), ("X.XX", None)],
)
def test_benchmark_for(ticker, expected):
    assert benchmark_for(ticker) == expected
