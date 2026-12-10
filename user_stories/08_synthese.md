## US-08 : Consulter la synthèse de trésorerie d'un projet

> **En tant que** membre du foyer, **je veux** voir, mois par mois, l'argent qui sort selon un scénario et l'argent disponible grâce aux financements, **afin de** savoir si je peux payer les travaux et à quel moment je risque d'être à découvert.

**Critères de fin**

- [ ] Depuis un projet, j'ouvre la **synthèse**. Rien ne s'y saisit : elle est en lecture seule et se recalcule à chaque ouverture (RG-04).
- [ ] Par défaut, elle affiche le **scénario préférentiel** du projet. Un bandeau indique son nom et sa date de validation.
- [ ] S'il n'y a **aucun scénario préférentiel**, la synthèse m'invite à en choisir un. Elle ne prend aucun scénario à ma place.
- [ ] Un **sélecteur** me permet de regarder n'importe quel autre scénario. Un bandeau « **Hypothèse** » s'affiche alors, car il n'est pas préférentiel (RG-08).
- [ ] Les **sorties** sont les échéances des devis chargés dans le scénario : pourcentage × TTC du devis, à la date prévue. Un devis sans plan est compté à 100 % à la fin des travaux (RG-10).
- [ ] Les **entrées** sont les versements de tous les financements du projet (RG-12).
- [ ] La **courbe cumulée** montre, mois par mois, le solde disponible : cumul des entrées moins cumul des sorties.
- [ ] La courbe s'étend jusqu'à la **dernière date connue**, paiement ou versement (RG-03). La **fin des travaux** est un repère vertical, pas une limite.
- [ ] Un **feu** résume la situation : **vert** si le solde cumulé n'est jamais négatif, **rouge** sinon.
- [ ] Si le feu est rouge, l'app indique le **premier mois à découvert**, le **creux maximal** et sa date, avec le montant qui manque.
- [ ] Les mois à découvert sont visibles en **rouge** sur la courbe et dans le tableau.
- [ ] Un **tableau mensuel** détaille : mois, entrées, sorties, solde cumulé.
- [ ] Quatre **chiffres clés** sont affichés : total à payer TTC, total financé, solde final, creux maximal.
- [ ] Si des lots sont « non couverts » ou des estimations « non chiffrées », la synthèse est signalée **partielle**, avec la liste de ce qui manque. Un feu vert sur données partielles n'est jamais présenté comme définitif.
- [ ] Sans financement, la courbe est rouge dès le premier paiement, avec un message qui m'invite à déclarer mes financements.
- [ ] Sans aucun paiement dans le scénario, la synthèse l'indique et n'affiche aucun feu.

**Notes**

- Tous les flux sont en **TTC** : c'est l'argent qui sort réellement (RG-14).
- Le calcul se fait **par mois** : à l'intérieur d'un même mois, entrées et sorties se compensent. Les dates précises au jour sont ramenées à leur mois (RG-13).
- Les chiffres d'un scénario non préférentiel sont une **hypothèse** : ils ne se mélangent jamais avec l'argent engagé ni décaissé (RG-08).
- Aucune donnée n'est stockée : la synthèse est une pure fonction du scénario, des échéances et des versements.
- Hors périmètre : suivi de l'argent réellement versé ou payé, comparaison de plusieurs scénarios côte à côte, remboursements de prêt, marge pour imprévus, export.

**Règles de gestion à ajouter**

| ID | Règle |
|----|-------|
| RG-13 | Les entrées et sorties sont agrégées **par mois**, à la fin de la période (RG-01). Un **découvert** est un solde cumulé négatif à la fin d'un mois. |
| RG-14 | Les flux de trésorerie sont exprimés en **TTC**. |

**Impacts sur le modèle de données**

- **Aucune nouvelle table.** La synthèse s'appuie sur `ScenarioLot`, `Echeance`, `Versement` et `Evenement` (pour retrouver le scénario préférentiel).
- Le calcul vit dans la couche logique (fonction pure, sans accès à la base ni à l'interface), ce qui la rend testable seule : scénario sans financement, découvert en milieu de projet, versement postérieur au dernier paiement, devis sans plan.