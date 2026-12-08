## US-07 : Déclarer les financements d'un projet

> **En tant que** membre du foyer, **je veux** déclarer les sources d'argent que je mets dans un projet, chacune avec un ou plusieurs versements datés, **afin de** savoir quand l'argent est disponible et de le comparer aux paiements prévus.

**Critères de fin**

- [ ] Depuis un projet, j'ajoute un **financement** : libellé obligatoire (ex. « Livret A », « PEE »), description optionnelle.
- [ ] Je lui ajoute un ou plusieurs **versements** : un **montant** strictement positif et une **date de disponibilité**.
- [ ] Je saisis la date au **mois** ou au **jour**. L'affichage reste tel que saisi, et le calcul prend la fin de la période (RG-01).
- [ ] Une date **passée** est acceptée : l'argent peut déjà être disponible.
- [ ] Pour un apport immédiat, la date proposée par défaut est celle du jour, modifiable.
- [ ] Un bouton **« répéter chaque mois »** génère une série de versements à partir d'un montant, d'un mois de départ et d'un nombre de mois (ex. 500 € × 6). Je peux ensuite modifier chaque versement individuellement.
- [ ] Le **montant total** d'un financement et le **total des financements du projet** sont affichés et calculés à partir des versements (RG-04).
- [ ] Un financement sans versement est valide : il est signalé « sans versement » et compté pour 0.
- [ ] Je peux **modifier ou supprimer** un financement ou un versement à tout moment : ce sont des prévisions. Supprimer un financement supprime ses versements, après confirmation.
- [ ] Les financements d'un projet sont listés, leurs versements triés par date.

**Notes**

- Tout ce que je déclare est **engagé** (RG-12) : pas de plafond ni de priorité entre sources. Si je veux borner un financement, je déclare le montant que je suis prêt à y mettre.
- Il n'y a **pas de type** (apport, prêt, aide) : le libellé libre suffit. Un prêt débloqué par tranches ou une aide versée après coup se saisissent de la même façon.
- Exemples : le livret A est un versement de 6000 € daté d'aujourd'hui ; l'épargne mensuelle est une série de six versements de 500 € ; le PEE est un versement à la date de déblocage.
- Tous les financements d'un projet comptent dans la synthèse, quel que soit le scénario. Lier des financements à un scénario précis reste au backlog.
- Hors périmètre : remboursements de prêt, intérêts, suivi de l'argent réellement reçu (comme `payee` pour les échéances, ce sera une story ultérieure).

**Règles de gestion à ajouter**

| ID | Règle |
|----|-------|
| RG-12 | Tout financement déclaré est **engagé** : la synthèse compte l'intégralité de ses versements, aux dates prévues. |

**Impacts sur le modèle de données**

- Nouvelle table **`Versement`** (`id_versement`, `id_financement`, `montant`, `date_prevue`, `precision_date`) : `montant` en DECIMAL(12,2) strictement positif, `precision_date` vaut `'mois'` ou `'jour'`.
- `Financement` : supprimer `budget`, `horizon` et `date_disponibilite`, désormais portés par les versements.
- `ScenarioFinancement` n'est pas utilisée ici : elle reste réservée à la story qui liera des financements à un scénario.
- L'événement `recu` d'un financement viendra plus tard. Il portera probablement sur le versement et non sur le financement.