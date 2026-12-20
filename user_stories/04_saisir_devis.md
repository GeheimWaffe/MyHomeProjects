# US-04 : Saisir un devis reçu

> **En tant que** membre du foyer, **je veux** enregistrer un devis reçu d'un entrepreneur dans un lot, avec ses postes tels qu'ils figurent sur le document, **afin de** disposer de chiffres réels à rapprocher de mes estimations et à charger dans les scénarios.

**Critères de fin**

- [ ] Depuis un lot, j'ajoute un **devis**.
- [ ] Je saisis obligatoirement : l'**entrepreneur** (texte libre), l'**identifiant du devis** donné par l'entrepreneur, et la **date de réception**.
- [ ] Je peux saisir optionnellement la **date d'émission** figurant sur le document.
- [ ] La date de réception ne peut pas être dans le futur.
- [ ] L'identifiant doit être **unique pour un même entrepreneur** dans le projet : un doublon est refusé.
- [ ] Je renseigne les **postes** du devis, en reprenant ce qui est écrit sur le document. Un devis contient **au moins un poste**.
- [ ] Chaque poste a un **libellé**, une **quantité** strictement positive, un **prix unitaire HT** et un **taux de TVA**.
- [ ] Je saisis à l'en-tête un **taux de TVA par défaut** qui pré-remplit chaque poste. Je peux le modifier poste par poste.
- [ ] Chaque poste a un **type** : `prestation` (par défaut), `option`, `remise` ou `frais`. Je marque ici les postes optionnels.
- [ ] Un poste peut avoir un **montant négatif** (remise), quel que soit son type.
- [ ] Le **montant de chaque ligne**, ainsi que le **HT et le TTC du devis**, sont affichés et calculés à partir des postes (RG-04, RG-15).
- [ ] La **date et l'heure de saisie** sont enregistrées automatiquement.
- [ ] Les devis d'un lot sont listés dans le lot.
- [ ] Je peux **corriger** le devis (postes, montants, en-tête) tant qu'il n'a que l'événement « reçu » et qu'aucun scénario ne le charge (RG-06).
- [ ] Je peux **supprimer** le devis dans les mêmes conditions.
- [ ] Au-delà, la modification et la suppression sont **bloquées** : l'app m'explique pourquoi et, si c'est à cause d'un scénario, **liste les scénarios** qui chargent le devis.

**Notes**

- Cette story concerne les devis de nature `devis`. Les estimations, qui sont aussi stockées comme des devis, relèvent de la US-03.
- Un devis se rattache à **un seul lot**. Si un entrepreneur couvre deux lots, je saisis deux devis.
- La **réception** est un événement `recu` créé en même temps que le devis : `date_effet` = la date de réception saisie, `saisi_le` = la saisie automatique. La date d'émission, elle, est une simple information du document.
- Une **remise** est un poste de montant négatif : la quantité reste strictement positive et le prix unitaire est signé.
- Le taux de TVA saisi à l'en-tête ne sert qu'à **pré-remplir** les postes : il n'est pas conservé, chaque poste porte le sien.
- Supprimer un devis supprime aussi ses postes et son plan de paiement.
- Le **plan de paiement** (US-06) reste modifiable même quand le devis est verrouillé.
- Le statut du devis (accepté, refusé, annulé) et les révisions envoyées par l'entrepreneur feront l'objet de stories dédiées. Pour l'instant, un devis saisi est simplement « reçu ».
- Le TTC se calcule **ligne par ligne**, chaque montant étant arrondi au centime (RG-15).