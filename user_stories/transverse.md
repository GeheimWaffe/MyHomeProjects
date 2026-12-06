# App budget travaux : User stories

## Principes transverses

- **Pas de statut stocké** : tout statut est calculé à partir d'événements datés (table `Evenement`, append-only).
- **Deux dates par événement** : `date_effet` (quand c'est arrivé) et `saisi_le` (quand c'est saisi).
- **Flux général** : projet → lots → devis et estimations dans les lots → scénarios qui chargent ces devis.

## Règles de gestion

| ID | Règle |
|----|-------|
| RG-01 | Une date floue (année, trimestre, mois) est ramenée à la **fin de la période** pour les calculs (ex. « 2027, T3 » devient le 30/09/2027). L'affichage reste tel que saisi. |
| RG-02 | Une date ne peut pas être plus précise que la précédente : pas de jour sans mois, pas de trimestre incompatible avec le mois saisi. |
| RG-03 | La courbe de trésorerie s'étend jusqu'à la dernière date connue (paiement ou financement). La fin des travaux est un repère, pas une limite. |
| RG-04 | Les totaux (par lot, par scénario) sont **toujours calculés**, jamais stockés. |
| RG-05 | Réviser un devis ou une estimation = créer une **nouvelle version** (`Devis.id_devis_precedent`). Les montants d'une version existante ne sont jamais modifiés. |
| RG-06 | *(Provisoire)* Dans un scénario, un lot est couvert par **un seul devis** (estimation ou devis). Évite de compter deux fois le même morceau de chantier, en attendant de statuer sur `cle_substitution`. |
| RG-07 | Un scénario est une **hypothèse** tant qu'il n'a pas l'événement `retenu`. Ses chiffres ne se mélangent jamais avec l'argent engagé (devis acceptés) ni décaissé (échéances payées). |
