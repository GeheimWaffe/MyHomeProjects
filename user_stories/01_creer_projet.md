# US-01 : Créer un projet

> **En tant que** membre du foyer, **je veux** créer un projet avec un nom, un contexte et une date cible de fin des travaux, **afin de** démarrer un dossier et de retrouver au même endroit tout ce qui s'y rattache (estimations, devis, financements).

**Critères de fin**

- [ ] Le **nom** est obligatoire (ex. « Rénovation Cuisine »).
- [ ] La **description** est libre et optionnelle (le pourquoi du projet).
- [ ] L'**année cible de fin des travaux** est obligatoire.
- [ ] Je peux l'affiner par un trimestre, un mois ou un jour, sans trou possible (RG-02).
- [ ] L'app refuse un trimestre incompatible avec le mois saisi.
- [ ] Une fois créé, le projet apparaît dans ma liste et je peux l'ouvrir.
- [ ] Un projet vide (sans lot ni financement) est valide.

**Notes**

- L'échéance du projet = **date de fin des travaux** (et non la date du dernier paiement).
- Statut du projet : rien à stocker à la création. Projet « ouvert » tant qu'aucun événement `clos` ou `archive` n'existe. La suite de sa vie (clore, rouvrir, archiver) est traitée en US-10.
- Calculs sur date floue : fin de période (RG-01). L'affichage reste tel que saisi.
- La **date et l'heure de création** sont enregistrées automatiquement.
- Le projet est rattaché à l'utilisateur courant. En v1, il n'y a qu'un utilisateur, mais le rattachement existe dès le départ pour ne pas imposer de migration le jour où l'app sera partagée.