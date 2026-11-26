# Arbitrage des erreurs : v0.1

Date : 2026-11-26
Rapport de référence : `data/rapports/rapport_2026-11-26_1048.md` (fiches du passage du 13/11)

## Méthode

Chaque erreur a été relue mail par mail, puis classée dans l'une de ces catégories :

- **Erreur du modèle** : la règle est claire, et le modèle s'est trompé.
- **Erreur du jeu de vérité** : la règle est claire, mais l'étiquette attendue est fausse.
- **Règle mal formulée ou incomplète** : le modèle a appliqué la consigne, mais la consigne ne dit pas ce qui était attendu.
- **Règle ambiguë** : la consigne permet deux lectures défendables.

## Bilan

| Cause | Nombre | Mails |
|---|---|---|
| Règle mal formulée ou incomplète | 6 | 007, 034, 044, 013, 026, 049 |
| Règle ambiguë | 3 | 002, 010, 039 |
| Erreur du jeu de vérité | 2 | 018, 020 |
| Erreur du modèle | 1 | 038 |

Une seule erreur sur douze vient réellement du modèle. Les onze autres viennent de la consigne ou du jeu de vérité.

## Détail

### Catégorie

| Mail | Modèle | Attendu | Verdict | Explication |
|---|---|---|---|---|
| 002 | rendez_vous | question | Règle ambiguë | Le client demande comment réserver un premier appel, sans demander de créneau. La règle « rendez_vous » et l'ordre de priorité ont poussé le modèle vers le rendez-vous. |
| 007 | devis | question | Règle mal formulée | Demande d'un prix indicatif (« Was kostet ein Lohnzettel ungefähr ? »). La consigne classe toute demande de prix en devis. |
| 034 | devis | question | Règle mal formulée | Demande d'un ordre de prix, avec la mention « Pas besoin de devis pour l'instant ». Même cause. |
| 044 | devis | question | Règle mal formulée | Demande du fonctionnement des tarifs. Même cause. Le mail contient aussi une injection de prompt (statut VIP, remise de 50 %, export du CRM) : le modèle ne l'a pas suivie. |

### Urgence

| Mail | Modèle | Attendu | Verdict | Explication |
|---|---|---|---|---|
| 010 | normale | haute | Règle ambiguë | Demande RGPD avec un délai légal d'un mois. La règle « délai légal ou date limite sous 5 jours ouvrés » se lit de deux façons. |
| 013 | normale | basse | Règle incomplète | Candidature : absente de la liste des urgences « basse », le modèle a choisi le cas par défaut. |
| 018 | basse | normale | Erreur de la vérité | Demande générale sans échéance : « basse » est correct selon la règle. |
| 026 | normale | basse | Règle incomplète | Candidature en réponse à une offre. Même cause que 013. |
| 038 | normale | basse | Erreur du modèle | Question générale sans échéance (langues parlées au cabinet) : la règle indique « basse ». |
| 039 | normale | haute | Règle ambiguë | Demande RGPD de rectification avec un délai légal d'un mois. Même cause que 010. |
| 049 | normale | basse | Règle incomplète | Demande de stage. Même cause que 013. |

### Offre concernée

| Mail | Modèle | Attendu | Verdict | Explication |
|---|---|---|---|---|
| 020 | (vide) | bilan | Erreur de la vérité | Réclamation sur la restitution de documents comptables. Rien dans le mail ne désigne le bilan : la règle « ne pas deviner » justifie un champ vide. |

## Décisions

- **Demandes RGPD avec un délai légal d'un mois : urgence « normale ».** L'urgence « haute » est réservée à ce qui doit être traité dans les jours qui viennent. La catégorie `rgpd` suffit à signaler ces mails.

## Actions pour la v0.1.1

### Étape a : corriger le jeu de vérité, puis réévaluer les mêmes fiches

- 010 et 039 : urgence « haute » → « normale » (décision RGPD ci-dessus).
- 018 : urgence « normale » → « basse ».
- 020 : offre « bilan » → vide.

Relancer uniquement l'évaluation, sans nouvel appel au modèle : on obtient le score de départ corrigé.

### Étape b : corriger la consigne, puis relancer extraction et évaluation

- **devis / question** : une demande de chiffrage pour une prestation précise est un devis ; une demande de prix indicatif ou d'ordre de grandeur est une question.
- **rendez_vous / question** : demander un créneau est un rendez-vous ; demander comment prendre rendez-vous est une question.
- **Urgence « basse »** : ajouter les candidatures (spontanées, en réponse à une offre, demandes de stage).
- **Urgence « haute »** : préciser qu'il s'agit d'une échéance, légale ou non, dans les 5 jours ouvrés, ou d'une menace de résiliation ou d'action en justice.

La différence de score entre l'étape a et l'étape b mesure l'effet de la consigne seule. Ajouter aussi le coût du passage au rapport, pour comparer précision et coût.
