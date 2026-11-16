"""Évaluation des fiches extraites, comparées au jeu de vérité."""

import csv
from pathlib import Path

from inbox_to_crm.models import Fiche

CHAMPS_TEXTE = ["categorie", "urgence", "langue", "offre_concernee", "nom", "societe"]


def charger_verite(chemin: Path) -> dict[str, dict]:
    """Lit le CSV "verite.csv" et range les lignes par identifiant de mail."""
    verite = {}
    with chemin.open(encoding="utf-8-sig", newline="") as fichier:
        lecteur = csv.DictReader(fichier, delimiter=";")
        for ligne in lecteur:
            cle = f"{int(ligne['id']):03d}"
            verite[cle] = ligne
    return verite


def normaliser_texte(texte: str | None) -> str | None:
    """Met un texte sous une forme standard, ou None si il est vide."""
    if not texte:
        return None
    return " ".join(texte.split()).lower()


def normaliser_telephone(tel: str | None) -> str | None:
    """Met un numéro de téléphone sous une forme standard, ou None s'il est vide."""
    standard_tel = ""
    if not tel:
        return None
    for caractere in tel:
        if caractere.isdigit():
            standard_tel = standard_tel + caractere
    return standard_tel


def comparer(fiche: Fiche, attendu: dict) -> dict[str, bool]:
    """Indique, pour chaque champ, si la fiche correspond à la vérité."""
    resultats = {}
    for champ in CHAMPS_TEXTE:
        obtenu = normaliser_texte(getattr(fiche, champ))
        voulu = normaliser_texte(attendu[champ])
        resultats[champ] = obtenu == voulu
    tel_fiche = normaliser_telephone(fiche.telephone)
    tel_verite = normaliser_telephone(attendu["telephone"])
    resultats["telephone"] = tel_fiche == tel_verite
    return resultats
