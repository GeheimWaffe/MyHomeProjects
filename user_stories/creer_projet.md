# App budget travaux : User stories

## Principes transverses

- **Pas de statut stocké** : tout statut est calculé à partir d'événements datés (table `Evenement`, append-only).
- **Deux dates par événement** : `date_effet` (quand c'est arrivé) et `saisi_le` (quand c'est saisi).
- **Substitution** : un poste d'un devis accepté remplace le poste d'estimation de même `cle_substitution`.

## Règles de gestion

| ID | Règle |
|----|-------|
| RG-01 | Une date floue (année, trimestre, mois) est ramenée à la **fin de la période** pour les calculs (ex. « 2027, T3 » devient le 30/09/2027). L'affichage reste tel que saisi. |
| RG-02 | Une date ne peut pas être plus précise que la précédente : pas de jour sans mois, pas de trimestre incompatible avec le mois saisi. |
| RG-03 | La courbe de trésorerie s'étend jusqu'à la dernière date connue (paiement ou financement). La fin des travaux est un repère, pas une limite. |

---

## US-01 : Créer un projet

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