# App budget travaux : User stories

> Modèle de données de référence : `data_model/DataModel.puml`.
> Ce fichier est la **source unique** des règles de gestion. Les fichiers de stories s'y réfèrent par leur identifiant (RG-xx) sans les redéfinir.

## Principes transverses

- **Pas de statut stocké** : tout statut est calculé à partir d'événements datés (table `Evenement`, append-only).
- **Deux dates par événement** : `date_effet` (quand c'est arrivé) et `saisi_le` (quand c'est saisi).
- **Rien de calculé n'est stocké** : totaux, montants de ligne, montants d'échéance, statuts (RG-04).
- **Flux général** : projet → lots → estimations et devis dans les lots → scénarios qui chargent ces devis. En parallèle, les financements. La synthèse compare les deux.
- **Séparation stricte** : l'interface, la logique fonctionnelle et l'accès aux données sont indépendants et remplaçables chacun sans toucher aux autres (voir le document d'architecture).
- **Montants** en euros, en `DECIMAL`, jamais en nombre flottant.

## Stories

| Fichier | Story |
|---------|-------|
| `01_creer_projet.md` | US-01 : Créer un projet |
| `02_creer_lots.md` | US-02 : Créer les lots d'un projet |
| `03_poser_estimations.md` | US-03 : Estimer un lot |
| `04_saisir_devis.md` | US-04 : Saisir un devis reçu |
| `05_creer_scenarios.md` | US-05 : Créer un scénario et y charger un devis par lot |
| `06_echeancier.md` | US-06 : Planifier les paiements d'un devis |
| `07_financement.md` | US-07 : Déclarer les financements d'un projet |
| `08_synthese.md` | US-08 : Consulter la synthèse de trésorerie d'un projet |
| `09_liste_projets.md` | US-09 : Retrouver mes projets *(brouillon)* |
| `10_vie_du_projet.md` | US-10 : Faire vivre un projet *(brouillon)* |
| `11_sauvegarde_restauration.md` | US-11 : Sauvegarder et restaurer mes données *(brouillon)* |
| `12_lancer_depuis_bureau.md` | US-12 : Lancer l'application depuis le bureau *(brouillon)* |

## Règles de gestion

| ID | Règle | Story |
|----|-------|-------|
| RG-01 | Une date floue (année, trimestre, mois) est ramenée à la **fin de la période** pour les calculs (ex. « 2027, T3 » devient le 30/09/2027). L'affichage reste tel que saisi. | US-01 |
| RG-02 | Une date ne peut pas être plus précise que la précédente : pas de jour sans mois, pas de trimestre incompatible avec le mois saisi. | US-01 |
| RG-03 | La courbe de trésorerie s'étend jusqu'à la dernière date connue (paiement ou versement). La fin des travaux est un repère, pas une limite. | US-08 |
| RG-04 | Les totaux et montants dérivés (par ligne, devis, échéance, scénario, projet) sont **toujours calculés**, jamais stockés. | US-03 |
| RG-05 | Le montant d'une **estimation**, une fois renseigné, ne change plus. Pour changer d'avis, on crée une nouvelle estimation (nouvelle clé). | US-03 |
| RG-06 | Un **devis** (nature `devis`) est modifiable ou supprimable tant que son seul événement est `recu` et qu'aucun scénario ne le charge. Ensuite, toute correction passe par une nouvelle version (`id_devis_precedent`) : les montants d'une version verrouillée ne sont jamais modifiés. | US-04 |
| RG-07 | Dans un scénario, un lot est couvert par **au plus un devis** (estimation ou devis) appartenant à ce lot. Garanti par la clé primaire de `ScenarioLot`. | US-05 |
| RG-08 | Un scénario est une **hypothèse** tant qu'il n'est pas préférentiel. Ses chiffres ne se mélangent jamais avec l'argent engagé (devis acceptés) ni décaissé (échéances payées). | US-05 |
| RG-09 | Un projet a **au plus un scénario préférentiel** à la fois. | US-05 |
| RG-10 | Un devis (ou une estimation) sans échéance est réputé payé à **100 % à la fin des travaux** du projet. Ce plan par défaut est calculé, jamais stocké. | US-06 |
| RG-11 | Dans un plan de paiement, la somme des pourcentages saisis est strictement inférieure à 100 %, et le **solde** est le reste. Le solde absorbe l'écart d'arrondi. | US-06 |
| RG-12 | Tout financement déclaré est **engagé** : la synthèse compte l'intégralité de ses versements, aux dates prévues. | US-07 |
| RG-13 | Les entrées et sorties sont agrégées **par mois**, à la fin de la période (RG-01). Un **découvert** est un solde cumulé négatif à la fin d'un mois. | US-08 |
| RG-14 | Les flux de trésorerie sont exprimés en **TTC**. | US-08 |
| RG-15 | Le TTC se calcule **ligne par ligne** : le HT d'une ligne (quantité × prix unitaire) est arrondi au centime, sa TVA (HT arrondi × taux) est arrondie au centime, et le TTC de la ligne est leur somme. Le TTC d'un devis est la somme des TTC de ses lignes. Arrondi au centime le plus proche, le demi-centime s'arrondissant en s'éloignant de zéro. | US-04 |

## Contrôles hors base de données

Ces règles ne s'expriment pas en contrainte SQL et sont vérifiées dans la couche logique, sous test :

- un seul scénario préférentiel par projet (RG-09) ;
- unicité (entreprise, identifiant) d'un devis dans un projet (US-04) ;
- un seul solde par plan de paiement, pourcentages cumulés inférieurs à 100 % (RG-11) ;
- verrouillage d'un devis ou d'un scénario préférentiel (RG-06, US-05).

## Décisions

- **Arrondi de la TVA** : ligne par ligne, au centime (RG-15).
- **Scénario préférentiel incomplet** : autorisé, avec un avertissement visible (US-05).
- **Coussin de sécurité** : reporté au backlog.
- **Nom de lot** : unique dans le projet (US-02).

## Points ouverts

Aucun point fonctionnel ouvert.

## Backlog

- Faire évoluer le statut d'un devis par événements (accepté, refusé, annulé) et exclure les devis refusés ou annulés des choix possibles dans un scénario.
- **Révision d'un devis** envoyée par l'entrepreneur (nouvelle version, `id_devis_precedent`).
- Trancher l'utilité de **`cle_substitution`** et des champs réservés (`groupe_variante`, `tag_1` à `tag_3`).
- **Postes optionnels** dans un scénario (`ScenarioPoste`).
- **Scénario de référence** calculé : pour chaque lot, le devis accepté s'il existe, sinon la dernière estimation.
- **Copier un scénario**, et statut « abandonné ».
- **Financements propres à un scénario** (`ScenarioFinancement`).
- **Suivi du réel** (v1.1) : échéances payées, versements reçus, retards.
- Contrôle du **total figurant sur le devis** face à la somme des postes, durée de validité d'un devis.
- **Coussin de sécurité** : seuil de marge sous lequel le feu de la synthèse passe au rouge.
- Remboursements de prêt, authentification, déploiement web.