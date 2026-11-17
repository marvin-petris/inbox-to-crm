"""Évalue les fiches extraites par rapport au jeu de vérité."""

from pathlib import Path

from inbox_to_crm.evaluation import (
    CHAMPS_TEXTE,
    charger_verite,
    comparer,
)
from inbox_to_crm.models import Fiche

CHAMPS_EVALUES = CHAMPS_TEXTE + ["telephone"]
verite = charger_verite(Path("data/verite.csv"))
corrects = {}

fichiers = sorted(Path("data/fiches").glob("*.json"))
erreurs = []

for champ in CHAMPS_EVALUES:
    corrects[champ] = 0

for chemin in fichiers:
    cle = chemin.stem
    fiche = Fiche.model_validate_json(chemin.read_text(encoding="utf-8"))
    resultats = comparer(fiche, verite[cle])
    for champ, correct in resultats.items():
        if correct:
            corrects[champ] += 1
        else:
            erreurs.append((cle, champ, getattr(fiche, champ), verite[cle][champ]))
total = len(fichiers)
for champ, nb in corrects.items():
    print(f"{champ} : {nb}/{total} ({nb / total:.0%})")
for cle, champ, obtenu, attendu in erreurs:
    print(f"{cle} | {champ} | claude : {obtenu} | attendu : {attendu}")
