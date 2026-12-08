## US-03 : Estimer un lot

> **En tant que** membre du foyer, **je veux** poser dans un lot plusieurs estimations de coût alternatives, chacune avec une clé, un commentaire et un montant, **afin de** chiffrer mes hypothèses avant d'avoir reçu le moindre devis et de les comparer plus tard dans les scénarios.

**Critères de fin**

- [ ] Depuis un lot, j'ajoute une **estimation**. Je peux en ajouter plusieurs, l'une après l'autre : chacune est une alternative distincte.
- [ ] Je saisis une **clé** obligatoire, unique dans le lot (ex. « cuisine-premium »). L'app la nettoie (espaces, casse) et me demande confirmation avant validation. Une fois créée, elle **ne peut plus être modifiée**.
- [ ] La **date et l'heure de création** sont enregistrées automatiquement et ne sont pas modifiables.
- [ ] Je peux ajouter un **commentaire** libre et optionnel pour expliciter mes hypothèses.
- [ ] Je peux saisir un **montant HT** (optionnel) et un **taux de TVA** (valeur par défaut modifiable). Le HT et le TTC de chaque estimation sont affichés.
- [ ] Une estimation sans montant est affichée « **non chiffrée** ».
- [ ] Tant qu'une estimation n'est pas chiffrée, je peux renseigner son montant **une seule fois**. Ensuite il ne change plus (RG-05).
  - [ ] Les estimations d'un lot sont listées par date de création.
- [ ] Je peux **supprimer** une estimation tant qu'elle n'est chargée dans aucun scénario.

**Notes**

- Les estimations d'un lot sont des **alternatives** : on n'en fait **aucun total** à ce niveau. Le coût d'un projet se calcule uniquement dans un scénario, qui choisit quelle estimation retenir pour chaque lot (RG-04).
- Pour changer d'avis sur un montant, on crée une nouvelle estimation avec une nouvelle clé.
- La **date prévue de paiement** n'est pas traitée ici : elle viendra avec l'échéancier.

**Règles de gestion à ajouter**

| ID | Règle |
|----|-------|
| RG-04 | Les totaux (par scénario, par projet) sont **toujours calculés**, jamais stockés. |
| RG-05 | Une estimation n'est jamais modifiée une fois chiffrée. Pour changer un montant, on crée une nouvelle estimation. |

**Impacts sur le modèle de données**

- Une estimation = un `Devis` de nature `estimation` portant **un seul `Poste`**, rattaché au lot via `Poste.id_lot`.
- Ajouter `Devis.commentaire` (TEXT, nullable).
- Rendre `Poste.montant_ht` **nullable** (il est obligatoire aujourd'hui).
- Stockage de la clé à trancher avec la story sur `cle_substitution` : soit `Poste.cle_substitution` rendue obligatoire pour une estimation, soit un champ dédié. Dans les deux cas, contrainte d'unicité sur (lot, clé).
- `Devis.id_devis_precedent` n'est pas utilisé pour les estimations.