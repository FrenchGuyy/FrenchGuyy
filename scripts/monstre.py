#!/usr/bin/env python3
"""Choisit le boss (ou le monstre) du jour et le place dans le README, entre ses deux repères."""
import datetime as dt, html, json, pathlib, re, sys
from zoneinfo import ZoneInfo

MODE = "boss"  # "boss" : un boss par jour · "melange" : monstres en semaine, boss le week-end · "monstres"
RACINE = pathlib.Path(__file__).resolve().parent.parent
lire = lambda nom: json.loads((RACINE / "assets/monstres" / nom).read_text("utf8"))


def du_jour(jour, mode=MODE):
    boss = mode == "boss" or (mode == "melange" and jour.weekday() >= 5)
    liste, n = lire("boss.json" if boss else "liste.json"), jour.toordinal()
    if mode == "melange" and boss:
        n = n // 7 * 2 + jour.weekday() % 5  # on ne compte que les week-ends
    # le pas n'a aucun diviseur commun avec la longueur : tous passent avant qu'un seul revienne
    return liste[(n * 4 + 6) % len(liste) if boss else n * 17 % len(liste)], boss


if __name__ == "__main__":
    f = RACINE / "README.md"
    m, boss = du_jour(dt.datetime.now(ZoneInfo("Europe/Paris")).date())
    alt = html.escape(f"{'Boss' if boss else 'Monstre'} du jour : {m['nom']}. {m['phrase']}")
    bloc = ('<!-- monstre:debut -->\n<p align="center"><a href="https://brumeria.noxrynstudio.com/brumeria.html">'
            f'<img src="assets/monstres/{m["fichier"]}.webp" alt="{alt}" width="100%"></a></p>\n<!-- monstre:fin -->')
    s, n = re.subn(r"<!-- monstre:debut -->.*?<!-- monstre:fin -->", lambda _: bloc, f.read_text("utf8"), flags=re.S)
    if n != 1:
        sys.exit("Repères « monstre » introuvables dans le README")
    f.write_text(s, "utf8")
    print("Du jour :", m["nom"])
