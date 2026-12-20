# US-10 : Faire vivre un projet

> **En tant que** membre du foyer, **je veux** modifier un projet, le clore, le rouvrir ou l'archiver, **afin de** garder ma liste à jour sans perdre l'historique.

**Critères de fin**

- [ ] Je peux **modifier** le nom, la description et la date de fin des travaux, avec les mêmes contrôles qu'à la création (RG-02).
- [ ] Je peux **clore** un projet : un événement `clos` est enregistré avec une date d'effet (par défaut aujourd'hui, pas dans le futur) et un commentaire optionnel.
- [ ] Je peux **archiver** un projet : un événement `archive` est enregistré, avec les mêmes informations.
- [ ] Je peux **rouvrir** un projet clos ou archivé : un événement `rouvert` est enregistré.
- [ ] Je peux **supprimer** un projet tant qu'il est **vide** (sans lot, scénario ni financement) et n'a **jamais changé de statut**. Sinon la suppression est bloquée et l'app me propose de l'archiver.
- [ ] Si je me trompe de statut, je corrige par un nouvel événement (par exemple rouvrir un projet clos par erreur) : aucun événement n'est modifié ni supprimé.

**Notes**

- Statut calculé à partir du dernier événement : `archive` donne « archivé », `clos` donne « clos », `rouvert` ou aucun événement donne « ouvert ».
- Clore ou archiver ne **verrouille rien** en v1 : ce sont des repères d'organisation. Les lots, devis, scénarios et financements restent modifiables selon leurs propres règles.
- Les projets archivés disparaissent de la liste par défaut (US-09), mais restent consultables.
- L'historique des changements de statut est conservé, avec la date d'effet et la date de saisie de chaque événement.
- Modifier la date de fin des travaux a des effets calculés : les devis sans plan de paiement suivent la nouvelle date (RG-10). Les dates déjà saisies dans les plans, même pré-remplies depuis la fin des travaux, ne bougent pas.