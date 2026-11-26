"""Évalue les fiches extraites par rapport au jeu de vérité.

Affiche le résultat dans la console et écrit le rapport Markdown dans data/rapports.
Lancement depuis la racine : uv run python scripts/evaluer.py
"""

from datetime import datetime
from pathlib import Path

from inbox_to_crm.evaluation import (
    CHAMPS_EVALUES,
    charger_verite,
    evaluer_fiches,
)
from inbox_to_crm.rapport import construire_rapport, ecrire_rapport

verite = charger_verite(Path("data/verite.csv"))
resultat = evaluer_fiches(Path("data/fiches"), verite)

for champ in CHAMPS_EVALUES:
    nb = resultat.corrects_par_champ[champ]
    print(f"{champ} : {nb}/{resultat.total} ({nb / resultat.total:.0%})")
for erreur in resultat.erreurs:
    print(
        f"{erreur.mail} | {erreur.champ} | claude : {erreur.obtenu}"
        f" | attendu : {erreur.attendu}"
    )

maintenant = datetime.now()
texte = construire_rapport(resultat, maintenant.date())
chemin = ecrire_rapport(texte, Path("data/rapports"), maintenant)
print(f"Rapport écrit : {chemin}")
