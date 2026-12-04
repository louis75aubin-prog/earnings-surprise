# Earnings Surprise

[![Tests](https://github.com/louis75aubin-prog/earnings-surprise/actions/workflows/tests.yml/badge.svg)](https://github.com/louis75aubin-prog/earnings-surprise/actions/workflows/tests.yml)

**Quand une entreprise annonce des bénéfices meilleurs (ou pires) que prévu, comment réagit son action en bourse ?**

Ce projet compare, résultat par résultat :

- le **bénéfice par action (BPA) prévu** par les analystes,
- le **BPA réellement publié**,
- la **surprise** en % (écart entre les deux),
- la **réaction de l'action** à la première séance qui suit l'annonce, **par rapport au marché** (variation de l'action moins celle de son indice).

👉 **[Essayer l'application en ligne](https://earnings-surprise.streamlit.app)**

Une bonne surprise fait-elle vraiment monter l'action ? Pas toujours : les marchés anticipent souvent, et d'autres éléments (chiffre d'affaires, prévisions de la direction) pèsent aussi.

## Exemple

```
$ python main.py AMZN

AMZN — 8 derniers résultats (réaction = action − ^GSPC)

                   Moment  BPA prévu  BPA réel  Surprise (%)  Action (%)  Marché (%)  Réaction (%)
Date
2026-07-30  après clôture       1.83      5.75        214.89       15.32        0.70         14.62
2026-04-29  après clôture       1.65      2.78         68.18        0.77        1.02         -0.26
2026-02-05  après clôture       1.95      1.95          0.22       -5.55        1.97         -7.52
2025-10-30  après clôture       1.56      1.95         25.20        9.58        0.26          9.32
2025-07-31  après clôture       1.32      1.68         27.19       -8.27       -1.60         -6.67
...

Bonnes surprises : 8/8, dont 3 suivies d'une hausse de l'action par rapport au marché.
```

## Plusieurs actions

`python multi.py` applique l'analyse à **54 grandes entreprises** (35 américaines, 19 européennes dont 11 du CAC 40), soit **432 résultats trimestriels**, puis `python scatter.py` trace le nuage de points :

![Surprise de BPA vs réaction de l'action](scatter.png)

Ce qui en ressort :

- **Une mauvaise surprise est punie** : l'action fait moins bien que son indice dans 69 % des cas (intervalle de confiance à 95 % : 60–79 %), −2,3 % en moyenne (−4,0 à −0,6 %).
- **Une bonne surprise n'est guère récompensée** : l'action bat son indice dans 52 % des cas seulement (47–58 %), pour +0,15 % en moyenne (−0,4 à +0,6 %). Ni l'un ni l'autre ne se distingue du hasard : battre le consensus est déjà attendu par le marché.
- **Il faut une très grosse surprise pour faire bouger l'action** : la réaction moyenne reste sous +0,5 % jusqu'à 20 % de surprise, et n'atteint que +1,3 % au-delà.
- La corrélation (de rangs) entre surprise et réaction est faible (+0,19, intervalle +0,10 à +0,29) mais bien positive, et varie beaucoup d'une entreprise à l'autre : très forte pour Bank of America (+0,95) ou Allianz (+0,93), négative pour Adobe (−0,62) ou AstraZeneca (−0,52).

Ces conclusions ne viennent pas des mouvements du marché : sans l'ajustement par l'indice, on obtient presque les mêmes chiffres (53 % et 69 %).

### Les résultats sont-ils solides ?

`python stats.py` ajoute des intervalles de confiance à 95 % à partir de `data/reactions.csv`, sans appel à Yahoo Finance :

| | Valeur | Intervalle à 95 % |
|---|---|---|
| Bonne surprise : l'action bat son indice | 52,3 % | 47,0 – 57,5 % |
| Bonne surprise : réaction moyenne | +0,15 % | −0,38 à +0,64 % |
| Mauvaise surprise : l'action fait moins bien que son indice | 69,0 % | 59,8 – 78,6 % |
| Mauvaise surprise : réaction moyenne | −2,25 % | −3,96 à −0,61 % |
| Corrélation (rangs) surprise / réaction | +0,19 | +0,10 à +0,29 |

Les 8 résultats d'une même entreprise ne sont pas indépendants (une action volatile réagit fort à chaque publication). Les intervalles sont donc calculés par **bootstrap par entreprise** : on tire au hasard, avec remise, 54 entreprises parmi les 54, on garde tous leurs résultats et on recalcule la statistique, 5 000 fois.

Conclusion : la punition des mauvaises surprises est nette, l'intervalle reste loin de 50 % et de 0. Pour les bonnes surprises, 50 % et 0 sont dans l'intervalle : on ne peut pas dire que le marché les récompense. Seules 84 mauvaises surprises (36 entreprises) sont observées, d'où un intervalle plus large.

**Pourquoi seulement 11 valeurs du CAC 40 ?** Yahoo Finance n'a pas d'historique trimestriel de BPA prévu/réel pour la plupart des autres (LVMH, L'Oréal, Hermès, Safran, Schneider…), souvent parce qu'elles ne publient leurs bénéfices que deux fois par an. Elles sont donc absentes de l'échantillon.

## Comment la réaction est calculée

**Réaction = variation de l'action − variation de son indice de référence** sur la même fenêtre (rendement « anormal »). Si Amazon perd 5,5 % un jour où le S&P 500 gagne 2 %, la réaction aux résultats est de −7,5 %. Indices utilisés : S&P 500 (États-Unis), CAC 40 (Paris), AEX (Amsterdam), DAX (Francfort), FTSE 100 (Londres), OMX C25 (Copenhague)…

La fenêtre dépend de l'heure de l'annonce :

- Annonce **avant l'ouverture** : clôture du jour de l'annonce vs clôture de la veille.
- Annonce **après la clôture** : clôture du lendemain vs clôture du jour de l'annonce.
- **Heure incertaine** (Yahoo indique une heure en pleine séance, souvent approximative pour les valeurs européennes) : clôture du lendemain vs clôture de la veille.

Yahoo donne les heures d'annonce en heure de New York ; elles sont converties dans le fuseau de la place de cotation (Paris, Londres, Francfort, Copenhague…), dont on utilise les horaires d'ouverture et de clôture.

Les cours sont ajustés des dividendes et divisions d'actions.

## Application web

En ligne : **[earnings-surprise.streamlit.app](https://earnings-surprise.streamlit.app)**. En local :

```bash
streamlit run app.py
```

On tape le nom d'une entreprise (« Amazon », « Airbus », « TotalEnergies »…) ou un ticker, on choisit la cotation, et l'analyse s'affiche : tableau des derniers résultats, nuage de points, comparaison GAAP / normalisé. Un second onglet reprend l'analyse des 54 entreprises.

## Bonus : BPA GAAP ou normalisé ?

Le BPA **GAAP** est le chiffre comptable, éléments exceptionnels compris (plus-values sur participations, dépréciations, restructurations). Le BPA **normalisé** (non-GAAP) les retire. Les deux surprises peuvent raconter des histoires opposées :

| Trimestre | Surprise GAAP | Surprise normalisée | Réaction |
|---|---|---|---|
| Amazon, T2 2026 | +214,9 % | +7,3 % | +14,6 % |
| Amazon, T1 2026 | +68,2 % | −2,2 % | −0,3 % |
| Alphabet, T2 2026 | +214,2 % | −2,2 % | −5,9 % |
| Sanofi, T4 2025 | −173,2 % | +4,4 % | −0,7 % |

`python gaap.py` compare les deux sur les 4 derniers trimestres des 54 entreprises (208 résultats ; Bouygues n'a pas de données GAAP/normalisé). Les deux surprises diffèrent de plus de 10 points dans 79 cas et sont **de signe opposé dans 71 cas**, soit un tiers des résultats. Pourtant, aucune des deux ne suit nettement mieux la bourse :

| | Corrélation (rangs) avec la réaction | Même sens que la réaction |
|---|---|---|
| GAAP | +0,10 | 56 % |
| Normalisé | +0,14 | 54 % |

La surprise normalisée est un peu plus corrélée à la réaction, la surprise GAAP un peu plus souvent dans le même sens : les deux mesures ne désignent pas le même gagnant, et les écarts ne sont pas significatifs sur 208 résultats. Les deux surprises restent de mauvais prédicteurs : le marché réagit surtout à ce que le BPA ne mesure pas (chiffre d'affaires, marges, prévisions de la direction).

Cette comparaison utilise le paramètre `methodology` de `Ticker.get_earnings_history()`, que j'ai ajouté à yfinance ([ranaroussi/yfinance#2999](https://github.com/ranaroussi/yfinance/pull/2999), publié dans yfinance 1.8.0). `python gaap.py AMZN` affiche le détail pour une entreprise.

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py          # Amazon par défaut
python main.py AAPL     # ou n'importe quel ticker Yahoo Finance
python multi.py         # 54 entreprises, enregistre data/reactions.csv
python scatter.py       # nuage de points -> scatter.png
python stats.py         # intervalles de confiance, à partir de data/reactions.csv
python gaap.py          # bonus GAAP vs normalisé
streamlit run app.py    # application web
```

Tests (hors ligne, lancés aussi à chaque push par GitHub Actions) :

```bash
pip install -r requirements-dev.txt
pytest
```

`requirements.txt` demande yfinance 1.8.0 ou plus récent, première version qui inclut le paramètre `methodology` (nécessaire pour le bonus seulement).

## Déployer l'application sur Streamlit Community Cloud

1. Se connecter sur [share.streamlit.io](https://share.streamlit.io) avec son compte GitHub.
2. **Create app** → *Deploy a public app from GitHub* : dépôt `louis75aubin-prog/earnings-surprise`, branche `main`, fichier `app.py`.
3. Dans *Advanced settings*, choisir Python 3.12, puis **Deploy**. Les dépendances de `requirements.txt` s'installent toutes seules.

L'onglet « Toutes les entreprises » lit les fichiers de `data/`, il fonctionne donc toujours. L'onglet « Une action » interroge Yahoo Finance en direct : si Yahoo limite les requêtes venant des serveurs de Streamlit, l'appli affiche un message et il suffit de réessayer plus tard.

## Feuille de route

1. ✅ Une seule action : les 8 derniers résultats
2. ✅ Plusieurs actions : une bonne surprise fait-elle monter l'action ?
3. ✅ Graphique : nuage de points surprise vs réaction
4. ✅ Application web Streamlit : on tape le nom d'une entreprise, l'analyse s'affiche
5. ✅ Bonus : comparer les BPA GAAP et normalisés (non-GAAP), via le paramètre `methodology` ajouté à yfinance
6. ✅ Réaction mesurée par rapport au marché (action − indice)
7. ✅ Application en ligne sur Streamlit Community Cloud
8. ✅ Intervalles de confiance par bootstrap par entreprise
9. ✅ Tests hors ligne et intégration continue

## Données

Données issues de Yahoo Finance via [yfinance](https://github.com/ranaroussi/yfinance). Projet pédagogique, pas un conseil en investissement.
