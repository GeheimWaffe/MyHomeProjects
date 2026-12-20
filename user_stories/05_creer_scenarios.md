# US-05 : Créer un scénario et y charger un devis par lot

> **En tant que** membre du foyer, **je veux** créer un scénario en choisissant, pour chaque lot, une estimation ou un devis, **afin de** connaître le coût total d'une hypothèse de projet et de désigner celle que je prends comme référence.

**Critères de fin**

- [ ] Depuis un projet, je crée un **scénario** : libellé obligatoire, unique dans le projet (ex. « Scénario 01 - 1st estimate »).
- [ ] Je peux ajouter un **commentaire** libre et optionnel pour donner du contexte.
- [ ] À la création, l'app affiche la **liste des lots du projet**, chacun « non couvert ».
- [ ] Pour chaque lot, je sélectionne **une et une seule** estimation ou un devis de ce lot (RG-07).
- [ ] Je peux **changer** la sélection d'un lot, sauf si le scénario est préférentiel.
- [ ] Le **total HT et TTC** du scénario, avec le détail par lot, se recalcule à chaque changement (RG-04).
- [ ] Un lot sans sélection est signalé « **non couvert** » ; une estimation sans montant est signalée « **non chiffrée** ». Le total est alors affiché comme **partiel**, jamais comptabilisé silencieusement à 0.
- [ ] Un lot ajouté au projet après la création du scénario apparaît dans le scénario, « non couvert ».
- [ ] Un scénario est « **en cours** » par défaut.
- [ ] Je peux le déclarer **préférentiel**. La **date de validation** est enregistrée (par défaut aujourd'hui, modifiable, pas dans le futur), ainsi que l'heure de saisie.
- [ ] L'app **refuse** de déclarer un scénario préférentiel si un autre scénario du même projet l'est déjà, et m'indique lequel (RG-09).
- [ ] Je peux déclarer préférentiel un scénario **incomplet** (lots non couverts, estimations non chiffrées) : l'app affiche un **avertissement visible** qui liste ce qui manque, sans me bloquer.
- [ ] Je peux **annuler** le statut préférentiel : l'opération est réversible et l'historique est conservé.
- [ ] Tant qu'un scénario est préférentiel, le **choix des devis** est **verrouillé**. Il faut d'abord annuler le statut pour le modifier.
- [ ] Je peux **supprimer** un scénario qui n'a jamais été préférentiel.
- [ ] Les scénarios d'un projet sont listés avec leur total HT/TTC et leur statut.

**Notes**

- Le statut n'est **pas stocké** : « préférentiel » = le dernier événement du scénario est `preferentiel` ; sinon il est « en cours ». Annuler le statut crée un événement `non_preferentiel`, il n'efface rien.
- Dans un scénario, un lot est couvert par **un seul** élément (estimation ou devis), ce qui évite tout double comptage (RG-07).
- Tant qu'un scénario n'est pas préférentiel, c'est une **hypothèse** (RG-08).
- Charger un devis dans un scénario le **verrouille** (RG-06). Le libérer, c'est changer la sélection du lot ou supprimer le scénario.
- Le verrouillage d'un scénario préférentiel ne porte que sur **le choix des devis**. Les plans de paiement (US-06) et les financements (US-07) restent modifiables, donc la synthèse d'un scénario préférentiel peut évoluer sans qu'on le touche.
- Quand un devis est révisé, les scénarios existants gardent l'ancienne version : on crée un nouveau scénario.
- Pas de notion de postes optionnels dans cette story : un devis est chargé en bloc.
- Un scénario incomplet peut être préférentiel : c'est un repère de travail, pas une validation finale. La synthèse le signale comme partielle (US-08).