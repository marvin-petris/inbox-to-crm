"""Génération du rapport d'évaluation au format Markdown."""

from datetime import date, datetime
from pathlib import Path

from inbox_to_crm.evaluation import CHAMPS_EVALUES, ResultatEvaluation


def _cellule(valeur: str | None) -> str:
    """Met une valeur sous une forme sûre pour une cellule de tableau Markdown."""
    if valeur is None or valeur == "":
        return "(vide)"
    valeur = valeur.replace("|", "\\|")
    valeur = valeur.replace("\n", " ")
    return valeur


def _synthese(resultat: ResultatEvaluation) -> list[str]:
    """Construit les lignes de la synthèse : nombre de fiches et fiches 100 % correctes."""
    lignes = []
    lignes.append("## Synthèse")
    lignes.append("")
    lignes.append(f"- Fiches évaluées : {resultat.total}")
    lignes.append(
        f"- Fiches 100 % correctes : {resultat.fiches_parfaites}/{resultat.total}"
    )
    lignes.append(f"- Nombre d'erreurs : {len(resultat.erreurs)}")
    return lignes


def _tableau_precision(resultat: ResultatEvaluation) -> list[str]:
    """Construit le tableau de précision par champ."""
    lignes = []
    lignes.append("## Précision par champ")
    lignes.append("")
    lignes.append("| Champ | Corrects | Total | Précision |")
    lignes.append("|---|---|---|---|")
    for champ in CHAMPS_EVALUES:
        nb = resultat.corrects_par_champ[champ]
        precision = 0
        if resultat.total > 0:
            precision = nb / resultat.total
        lignes.append(f"| {champ} | {nb} | {resultat.total} | {precision:.0%} |")
    return lignes


def _erreurs_par_champ(resultat: ResultatEvaluation) -> list[str]:
    """Construit la liste des erreurs regroupées par champ, dans l'ordre des mails."""
    lignes = []
    lignes.append("## Erreurs par champ")
    for champ in CHAMPS_EVALUES:
        erreurs_du_champ = []
        for erreur in resultat.erreurs:
            if erreur.champ == champ:
                erreurs_du_champ.append(erreur)

        lignes.append("")
        lignes.append(f"### {champ} ({len(erreurs_du_champ)} erreur(s))")
        lignes.append("")
        if len(erreurs_du_champ) == 0:
            lignes.append("Aucune erreur.")
        else:
            lignes.append("| Mail | Réponse de Claude | Réponse attendue |")
            lignes.append("|---|---|---|")
            for erreur in erreurs_du_champ:
                obtenu = _cellule(erreur.obtenu)
                attendu = _cellule(erreur.attendu)
                lignes.append(f"| {erreur.mail} | {obtenu} | {attendu} |")
    return lignes


def construire_rapport(resultat: ResultatEvaluation, jour: date) -> str:
    """Assemble le rapport Markdown complet, avec toujours la même structure."""
    lignes = []
    lignes.append("# Rapport d'évaluation")
    lignes.append("")
    lignes.append(f"Date : {jour.isoformat()}")
    lignes.append("")
    lignes.extend(_synthese(resultat))
    lignes.append("")
    lignes.extend(_tableau_precision(resultat))
    lignes.append("")
    lignes.extend(_erreurs_par_champ(resultat))
    return "\n".join(lignes) + "\n"


def ecrire_rapport(texte: str, dossier: Path, maintenant: datetime) -> Path:
    """Écrit le rapport dans le dossier (créé si besoin) et renvoie son chemin."""
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / f"rapport_{maintenant:%Y-%m-%d_%H%M}.md"
    chemin.write_text(texte, encoding="utf-8")
    return chemin
