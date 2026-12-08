## US-04 : Saisir un devis reçu

> **En tant que** membre du foyer, **je veux** enregistrer un devis reçu d'un entrepreneur dans un lot, avec ses postes tels qu'ils figurent sur le document, **afin de** disposer de chiffres réels à rapprocher de mes estimations et à charger plus tard dans les scénarios.

**Critères de fin**

- [ ] Depuis un lot, j'ajoute un **devis**.
- [ ] Je saisis obligatoirement : l'**entrepreneur** (texte libre), l'**identifiant du devis** donné par l'entrepreneur, et la **date de réception**.
- [ ] Je peux saisir optionnellement la **date d'émission** figurant sur le document.
- [ ] La date de réception ne peut pas être dans le futur.
- [ ] L'identifiant doit être **unique pour un même entrepreneur** dans le projet : un doublon est refusé.
- [ ] Je renseigne les **postes** du devis, en reprenant ce qui est écrit sur le document. Un devis contient **au moins un poste**.
- [ ] Chaque poste a un **libellé**, une **quantité**, un **prix unitaire HT** et un **taux de TVA**.
- [ ] Je saisis à l'en-tête un **taux de TVA par défaut** qui pré-remplit chaque poste. Je peux le modifier poste par poste.
- [ ] Chaque poste a un **type** : `prestation` (par défaut), `option`, `remise` ou `frais`. Je marque ici les postes optionnels.
- [ ] Un poste peut avoir un **montant négatif** (remise), quel que soit son type.
- [ ] Le **montant de chaque ligne**, ainsi que le **HT et le TTC du devis**, sont affichés et calculés à partir des postes (RG-04).
- [ ] La **date et l'heure de saisie** sont enregistrées automatiquement.
- [ ] Les devis d'un lot sont listés dans le lot.
- [ ] Je peux **corriger** le devis (postes, montants, en-tête) tant qu'il n'a que l'événement « reçu » et qu'aucun scénario ne le charge (RG-06).
- [ ] Je peux **supprimer** le devis dans les mêmes conditions.
- [ ] Au-delà, la modification est **bloquée** et l'app m'explique pourquoi.

**Notes**

- Un devis se rattache à **un seul lot**. Si un entrepreneur couvre deux lots, je saisis deux devis.
- La **réception** est un événement `reçu` créé en même temps que le devis : `date_effet` = la date de réception saisie, `saisi_le` = la saisie automatique. La date d'émission, elle, est une simple information du document.
- Une **remise** est un poste de montant négatif : la quantité reste strictement positive et le prix unitaire est signé.
- Le statut du devis (accepté, refusé, annulé) fera l'objet d'une story dédiée. Pour l'instant, un devis saisi est simplement « reçu ».
- Une **révision envoyée par l'entrepreneur** (version 2) fera l'objet d'une story dédiée.
- **Règle d'arrondi à trancher** : le TTC se calcule par ligne, puisque les taux de TVA diffèrent. Il faut décider si l'on arrondit au centime ligne par ligne ou sur le total.

**Règles de gestion à ajouter**

| ID | Règle |
|----|-------|
| RG-06 | Un devis est **modifiable ou supprimable** tant que son seul événement est `reçu` et qu'aucun scénario ne le charge. Ensuite, toute correction passe par une nouvelle version. |

**Impacts sur le modèle de données**

- Ajouter **`Devis.id_lot`** (FK, obligatoire). Cela **remplace le `Poste.id_lot`** prévu dans la US-03 : l'estimation, qui est aussi un `Devis`, se rattache au lot par la même colonne.
- Pour un devis de nature `devis`, **`entreprise`** et **`numero_identification`** deviennent obligatoires, avec une contrainte d'unicité sur (projet, entreprise, numéro).
- Dans `Poste`, remplacer `montant_ht` par **`quantite`** et **`prix_unitaire_ht`**. Le montant de ligne est calculé, jamais stocké. Une estimation de la US-03 s'écrit avec une quantité de 1 et un prix unitaire égal au montant.
- Déplacer **`taux_tva` de `Devis` vers `Poste`** (obligatoire).
- `Devis.date_emission` reste optionnelle.
- Création d'un événement `reçu` (`entite_type = 'devis'`) en même temps que le devis.