#!/usr/bin/env python3
"""Remplit la partie « Dernières nouveautés » du README, entre ses deux repères."""
import datetime as dt, html, json, os, re, sys, urllib.request

MOIS = "janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.".split()


def lire(url):
    e = {"User-Agent": "profil-FrenchGuyy"}
    if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):
        e["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=e), timeout=30) as r:
        return json.load(r)


fichier = lambda depot, nom: lire(f"https://raw.githubusercontent.com/{depot}/HEAD/{nom}")


def date(depot):
    d = dt.date.fromisoformat(lire(f"https://api.github.com/repos/{depot}/commits?per_page=1")[0]["commit"]["committer"]["date"][:10])
    return f"{d.day} {MOIS[d.month-1]} {d.year}"


def lignes():
    b, u = fichier("Noxryn-Studio/Brumeria", "version.json"), fichier("Noxryn-Studio/Undercovers", "maj.json")["news"][0]
    txt = lambda s: html.escape(str(s).split(" : ")[0].strip().rstrip("."))[:90]
    yield f"- **Brumeria {html.escape(str(b['v']))}** ({date('Noxryn-Studio/Brumeria')}) : {txt(b['note'])}"
    yield f"- **Undercover {html.escape(str(u['v']))}** ({date('Noxryn-Studio/Undercovers')}) : {txt(u['d'])}"
    yield f"- **PrintHub** : mis à jour le {date('FrenchGuyy/printhub-web')}"


if __name__ == "__main__":
    f = sys.argv[1] if len(sys.argv) > 1 else "README.md"
    s = open(f, encoding="utf8").read()
    bloc = "<!-- nouveautes:debut -->\n" + "\n".join(lignes()) + "\n<!-- nouveautes:fin -->"
    n, k = re.subn(r"<!-- nouveautes:debut -->.*?<!-- nouveautes:fin -->", lambda _: bloc, s, flags=re.S)
    if k != 1:
        sys.exit("Repères « nouveautes » introuvables dans " + f)
    open(f, "w", encoding="utf8").write(n)
    print(bloc)
