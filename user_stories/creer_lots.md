# US-02 : Créer les lots d'un projet

> **En tant que** membre du foyer, **je veux** découper un projet en lots, chacun correspondant à un intervenant ou à un livrable (ex. « Cuisiniste », « Électricien »), **afin de** structurer le projet et de savoir où rattacher ensuite les estimations et les devis.

**Critères de fin**

- [ ] Depuis un projet existant, j'ajoute un **lot** avec un **nom** obligatoire (ex. « Cuisiniste »).
- [ ] Je peux ajouter une **description** libre et optionnelle.
- [ ] Je peux créer autant de lots que je veux dans un projet.
- [ ] Les lots d'un projet sont listés dans le projet.
- [ ] Je peux **renommer** un lot.
- [ ] Je peux **supprimer** un lot tant qu'aucun devis ou estimation n'y est rattaché.
- [ ] Dès qu'un devis ou une estimation y est rattaché, la suppression est **bloquée** et l'app m'explique pourquoi.
- [ ] Un projet sans lot reste valide.

**Notes**

- Un lot désigne un **rôle** (le cuisiniste), pas une entreprise précise : au départ on ne sait pas qui sera retenu. Plusieurs fournisseurs pourront ensuite proposer un devis pour le même lot.
- Un lot n'a pas de statut ni de montant propre : ses chiffres seront calculés à partir des estimations et devis qui lui seront rattachés.
- La suppression est une vraie suppression, car un lot vide n'a aucun historique à conserver.