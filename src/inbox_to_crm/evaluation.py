"""Évaluation des fiches extraites, comparées au jeu de vérité."""

import csv
from pathlib import Path

from pydantic import BaseModel

from inbox_to_crm.models import Fiche

CHAMPS_TEXTE = ["categorie", "urgence", "langue", "offre_concernee", "nom", "societe"]
CHAMPS_EVALUES = CHAMPS_TEXTE + ["telephone"]


class ErreurEvaluation(BaseModel):
    """Un champ d'une fiche qui ne correspond pas à la vérité."""

    mail: str
    champ: str
    obtenu: str | None
    attendu: str | None


class ResultatEvaluation(BaseModel):
    """Résultat d'une évaluation : scores par champ, fiches parfaites et erreurs."""

    total: int
    corrects_par_champ: dict[str, int]
    fiches_parfaites: int
    erreurs: list[ErreurEvaluation]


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


def evaluer_fiches(dossier_fiches: Path, verite: dict[str, dict]) -> ResultatEvaluation:
    """Compare chaque fiche du dossier au jeu de vérité et calcule les scores et les erreurs."""
    corrects = {}
    for champ in CHAMPS_EVALUES:
        corrects[champ] = 0

    erreurs = []
    fiches_parfaites = 0
    fichiers = sorted(dossier_fiches.glob("*.json"))

    for chemin in fichiers:
        cle = chemin.stem
        fiche = Fiche.model_validate_json(chemin.read_text(encoding="utf-8"))
        resultats = comparer(fiche, verite[cle])
        fiche_parfaite = True
        for champ, correct in resultats.items():
            if correct:
                corrects[champ] += 1
            else:
                fiche_parfaite = False
                erreur = ErreurEvaluation(
                    mail=cle,
                    champ=champ,
                    obtenu=getattr(fiche, champ),
                    attendu=verite[cle][champ] or None,
                )
                erreurs.append(erreur)
        if fiche_parfaite:
            fiches_parfaites += 1

    return ResultatEvaluation(
        total=len(fichiers),
        corrects_par_champ=corrects,
        fiches_parfaites=fiches_parfaites,
        erreurs=erreurs,
    )
