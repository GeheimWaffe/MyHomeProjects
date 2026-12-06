# US-01 : Créer un projet

> **En tant que** membre du foyer, **je veux** créer un projet avec un nom, un contexte et une date cible de fin des travaux, **afin de** démarrer un dossier et de retrouver au même endroit tout ce qui s'y rattache (estimations, devis, financements).

**Critères de fin**

- [ ] Le **nom** est obligatoire (ex. « Rénovation Cuisine »).
- [ ] La **description** est libre et optionnelle (le pourquoi du projet).
- [ ] L'**année cible de fin des travaux** est obligatoire.
- [ ] Je peux l'affiner par un trimestre, un mois ou un jour, sans trou possible (RG-02).
- [ ] L'app refuse un trimestre incompatible avec le mois saisi.
- [ ] Une fois créé, le projet apparaît dans ma liste et je peux l'ouvrir.
- [ ] Un projet vide (sans devis ni financement) est valide.

**Notes**

- L'échéance du projet = **date de fin des travaux** (et non la date du dernier paiement).
- Statut du projet : rien à stocker à la création. Projet « ouvert » tant qu'aucun événement `clos` ou `archive` n'existe.
- Calculs sur date floue : fin de période (RG-01).

---

## Impacts sur le modèle de données

- Renommer `Projet.echeance_annee / trimestre / mois / jour` en `fin_travaux_annee / trimestre / mois / jour`, pour éviter la confusion avec la table `Echeance` (échéance de paiement).