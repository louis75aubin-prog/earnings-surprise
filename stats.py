"""Earnings Surprise — étape 8 : les résultats sont-ils solides ?

Ajoute des intervalles de confiance à 95 % aux chiffres de multi.py, à partir
de data/reactions.csv (aucun appel à Yahoo Finance).

Les 8 résultats d'une même entreprise ne sont pas indépendants : une action
volatile réagit fort à chaque publication. L'intervalle est donc calculé par
bootstrap « par entreprise » : on tire au hasard, avec remise, 54 entreprises
parmi les 54 et on garde tous leurs résultats, puis on recalcule la statistique.
Les 2,5 % et 97,5 % des 5 000 tirages donnent l'intervalle.
"""

from collections.abc import Callable

import numpy as np
import pandas as pd

import multi


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Intervalle de Wilson pour une proportion, en supposant les tirages indépendants."""
    if n == 0:
        return float("nan"), float("nan")
    p = successes / n
    denominator = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denominator
    half_width = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denominator
    return max(0.0, center - half_width), min(1.0, center + half_width)


def cluster_bootstrap(
    data: pd.DataFrame,
    statistic: Callable[[pd.DataFrame], float],
    *,
    group: str = "Ticker",
    n_boot: int = 5000,
    level: float = 0.95,
    seed: int = 0,
) -> tuple[float, float]:
    """Intervalle de confiance par bootstrap en rééchantillonnant des groupes entiers."""
    groups = [g for _, g in data.groupby(group, sort=False)]
    rng = np.random.default_rng(seed)
    values = [
        statistic(pd.concat([groups[i] for i in rng.integers(0, len(groups), len(groups))]))
        for _ in range(n_boot)
    ]
    tail = (1 - level) / 2 * 100
    low, high = np.nanpercentile(values, [tail, 100 - tail])
    return float(low), float(high)


def beat_hit_rate(df: pd.DataFrame) -> float:
    beats = df[df["Surprise (%)"] > 0]
    return (beats["Réaction (%)"] > 0).mean()


def miss_hit_rate(df: pd.DataFrame) -> float:
    misses = df[df["Surprise (%)"] < 0]
    return (misses["Réaction (%)"] < 0).mean()


def beat_mean(df: pd.DataFrame) -> float:
    return df.loc[df["Surprise (%)"] > 0, "Réaction (%)"].mean()


def miss_mean(df: pd.DataFrame) -> float:
    return df.loc[df["Surprise (%)"] < 0, "Réaction (%)"].mean()


STATISTICS = {
    "Bonne surprise : l'action bat son indice": (beat_hit_rate, "%"),
    "Bonne surprise : réaction moyenne": (beat_mean, "pt"),
    "Mauvaise surprise : l'action fait moins bien que son indice": (miss_hit_rate, "%"),
    "Mauvaise surprise : réaction moyenne": (miss_mean, "pt"),
    "Corrélation (rangs) surprise / réaction": (multi.rank_corr, ""),
}


def summarize(data: pd.DataFrame, n_boot: int = 5000) -> pd.DataFrame:
    rows = []
    for name, (statistic, unit) in STATISTICS.items():
        low, high = cluster_bootstrap(data, statistic, n_boot=n_boot)
        rows.append({"Statistique": name, "Valeur": statistic(data),
                     "IC 95 % bas": low, "IC 95 % haut": high, "Unité": unit})
    return pd.DataFrame(rows).set_index("Statistique")


def main():
    data = pd.read_csv(multi.CSV_PATH)
    print(f"{len(data)} résultats, {data['Ticker'].nunique()} entreprises "
          "(intervalles à 95 %, bootstrap par entreprise)\n")
    table = summarize(data)
    for name, row in table.iterrows():
        unit = row["Unité"]
        scale = 100 if unit == "%" else 1
        sign = "" if unit == "%" else "+"
        suffix = "" if unit == "" else " %"
        value, low, high = (row[c] * scale for c in ("Valeur", "IC 95 % bas", "IC 95 % haut"))
        print(f"  {name:62s} {value:{sign}7.2f}{suffix}   [{low:{sign}.2f} ; {high:{sign}.2f}]")

    beats = data[data["Surprise (%)"] > 0]
    k, n = int((beats["Réaction (%)"] > 0).sum()), len(beats)
    low, high = wilson_interval(k, n)
    print(f"\nPour comparaison, intervalle de Wilson (résultats supposés indépendants) "
          f"sur les bonnes surprises : {k}/{n} = {k / n:.1%} [{low:.1%} ; {high:.1%}]")


if __name__ == "__main__":
    main()
