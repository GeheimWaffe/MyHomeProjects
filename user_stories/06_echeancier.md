## US-06 : Planifier les paiements d'un devis

> **En tant que** membre du foyer, **je veux** décrire le plan de paiement d'un devis ou d'une estimation en jalons, chacun avec un pourcentage et une date prévue, **afin de** savoir quand l'argent sort et d'alimenter la courbe de trésorerie.

**Critères de fin**

- [ ] Depuis un devis ou une estimation, j'ajoute des **échéances** : un **libellé** (le jalon, ex. « Acompte à la commande »), un **pourcentage** et une **date prévue**.
- [ ] Je saisis la date au **mois** ou au **jour**. L'affichage reste tel que saisi, et le calcul prend la fin de la période (RG-01).
- [ ] Le jalon « **fin des travaux** » pré-remplit la date avec celle du projet.
- [ ] Un plan compte **exactement une ligne « solde »**, dont le pourcentage n'est pas saisi : c'est 100 % moins la somme des autres (RG-11).
- [ ] L'app refuse un plan dont les pourcentages saisis dépassent 100 %. Chaque pourcentage est strictement positif.
- [ ] Des **modèles** pré-remplissent le plan : « 100 % à la fin des travaux », « 30 % / solde », « 30 % / 40 % / solde ». Je n'ai plus qu'à ajuster les dates.
- [ ] Pour chaque échéance, le **montant TTC calculé** s'affiche : pourcentage × TTC du devis. Le solde absorbe l'écart d'arrondi, de sorte que la somme des échéances égale toujours le TTC.
- [ ] Un devis **sans plan** est affiché « paiement non planifié : 100 % à la fin des travaux (par défaut) » (RG-10).
- [ ] Je peux **modifier ou supprimer** une échéance à tout moment : c'est une prévision (voir la note).
- [ ] Les échéances d'un devis sont listées par date.

**Notes**

- Le plan est une **hypothèse de calendrier**, pas une donnée du document : il reste modifiable même quand le devis est verrouillé (RG-06). Il se verrouillera le jour où l'on pourra marquer une échéance « payée » (story ultérieure).
- Le plan se rattache au **devis**. Le scénario préférentiel ne fait que reprendre le plan du devis qu'il charge pour chaque lot.
- Si le devis est supprimé, ses échéances le sont aussi.
- La TVA n'est pas portée par l'échéance : elle suit celle des postes du devis.
- Hors périmètre : dates relatives à des jalons de chantier, retenue de garantie, pénalités, suivi du payé et des retards.

**Règles de gestion à ajouter**

| ID | Règle |
|----|-------|
| RG-10 | Un devis (ou une estimation) sans échéance est réputé payé à **100 % à la fin des travaux** du projet. Ce plan par défaut est calculé, jamais stocké. |
| RG-11 | Dans un plan, la somme des pourcentages saisis est strictement inférieure à 100 %, et le **solde** est le reste. Les montants d'échéance sont calculés, jamais stockés (RG-04). |

**Impacts sur le modèle de données**

- `Echeance` : remplacer `montant_ht` par **`pourcentage`** (DECIMAL(5,2), nullable : `null` = ligne « solde »). Au plus une ligne `null` par devis.
- Ajouter **`Echeance.precision_date`** (`'mois'` | `'jour'`) pour restituer l'affichage tel que saisi. `date_prevue` reste une vraie DATE, ramenée à la fin de la période.
- `Echeance.id_devis` pointe indifféremment vers une estimation ou un devis.
- Aucun statut stocké : l'événement `payee` viendra plus tard.