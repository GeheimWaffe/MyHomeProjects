# App budget travaux : Architecture

> Documents de référence : `user_stories/` (besoins et règles de gestion, source unique dans `transverse.md`) et `data_model/DataModel.puml` (modèle de données).

## 1. Objectifs et contraintes

| Objectif | Conséquence d'architecture |
|----------|---------------------------|
| **Séparer strictement** la base de données, la logique fonctionnelle et l'interface | Trois blocs étanches : adaptateurs de données, cœur fonctionnel, IHM. |
| **Changer d'IHM** sans toucher à la logique | L'IHM n'appelle que des services qui échangent des données simples. Aucune règle métier dans l'écran. |
| **Changer de base** sans toucher à la logique | Le cœur ne connaît que des interfaces (« ports »), jamais de SQL ni d'ORM. |
| Local d'abord (Streamlit, SQLite), **déployable en ligne** plus tard | Configuration externalisée, services indépendants de Streamlit, rattachement à l'utilisateur dès le départ. |
| **Lancement depuis le bureau** (Ubuntu, mode web local) | Lanceur fin autour de Streamlit, serveur accessible uniquement depuis le poste (US-12). |
| **Réinstallation simple** après une panne | Sauvegarde et export passent par les ports, copies datées, script d'installation unique (US-11, US-12). |
| Statuts **calculés** depuis des événements append-only | La logique est faite de **fonctions pures** testables sans base ni écran. |

Périmètre retenu pour « changer d'IHM » : remplacer ou ajouter une interface **dans le même programme Python** (un autre framework, une ligne de commande). Un front séparé qui parlerait à une API n'est pas prévu en v1, mais l'architecture ne l'empêche pas (§12).

## 2. Vue d'ensemble

```
   IHM (Streamlit)  ───►  Services applicatifs  ───►  Domaine
                               │                      (règles pures,
                               │ utilisent             calculs, statuts)
                               ▼
                             Ports  ◄───  Adaptateurs
                          (interfaces)    (SQLAlchemy, horloge, ...)
```

**Règle de dépendance : tout pointe vers le centre.**

| Bloc | Peut importer | Ne doit jamais importer |
|------|---------------|-------------------------|
| `domain` | la bibliothèque standard uniquement | tout le reste |
| `ports` | `domain` | `services`, `adapters`, `ui` |
| `services` | `domain`, `ports` | `adapters`, `ui` |
| `adapters` | `domain`, `ports` | `services`, `ui` |
| `ui` | `services` (commandes et vues) | `domain` des règles, `ports`, `adapters` |
| `bootstrap` | tout | (seul endroit qui assemble les blocs) |

Cette règle est **vérifiée automatiquement** par un contrôle d'imports dans les tests (outil `import-linter`) : une violation fait échouer la construction.

## 3. Domaine (l'intelligence fonctionnelle)

Python pur : aucune entrée-sortie, aucun SQL, aucune bibliothèque d'interface, aucune lecture de l'heure. Entités et valeurs sont des `dataclass` figées. Tous les montants sont des `Decimal`.

| Module | Contenu | Règles couvertes |
|--------|---------|------------------|
| `dates_floues` | Date à précision variable (année, trimestre, mois, jour) : validation, fin de période, affichage tel que saisi | RG-01, RG-02 |
| `argent` | Arrondi et opérations sur montants. **Seul endroit** qui décide de la politique d'arrondi : au centime, demi-centime éloigné de zéro, TVA ligne par ligne | RG-04, RG-11, RG-15 |
| `devis` | Montant de ligne, HT et TTC d'un devis, conditions de modification et de suppression | RG-04, RG-05, RG-06, RG-15 |
| `plan_paiement` | Validation d'un plan, calcul des montants d'échéance, solde absorbant l'arrondi, plan par défaut | RG-10, RG-11 |
| `scenario` | Couverture par lot, totaux HT et TTC, caractère partiel | RG-04, RG-07 |
| `statuts` | Statuts déduits des événements (projet, scénario préférentiel, devis, échéance) | principe transverse |
| `synthese` | Fonction pure : scénario résolu + plans + versements + fin des travaux → courbe mensuelle, feu, découvert, chiffres clés | RG-03, RG-08, RG-12, RG-13, RG-14 |
| `evenements` | États autorisés par type d'entité, tri du dernier événement (date d'effet, saisie, identifiant) | principe transverse |
| `erreurs` | Erreurs métier typées avec un code, un message et des éléments de contexte | tous |

Le domaine **ne décide pas qui l'appelle** : il reçoit des faits (entités, événements, montants) et rend des résultats. Les statuts sont toujours déduits des événements, jamais lus quelque part.

## 4. Ports (les contrats vers la base)

Les ports sont des interfaces (`typing.Protocol`) définies **dans le cœur**. La base les implémente, pas l'inverse. Ils lisent et écrivent des **entités du domaine**, jamais des objets de base de données.

Principe : **un port ne porte aucune règle métier.** Il renvoie des faits, par exemple des événements ; c'est le domaine qui en déduit les statuts.

| Port | Rôle | Requêtes d'intention notables |
|------|------|-------------------------------|
| `ProjetRepository` | Projets d'un utilisateur | lister par utilisateur |
| `LotRepository` | Lots d'un projet | lister par projet, tester l'existence de devis rattachés |
| `DevisRepository` | Devis et estimations, avec leurs postes | lister par lot, retrouver (entreprise, identifiant) dans un projet |
| `EcheanceRepository` | Plan de paiement d'un devis | lister par devis, remplacer le plan |
| `ScenarioRepository` | Scénarios et leur sélection par lot | lister par projet, lister les scénarios chargeant un devis |
| `FinancementRepository` | Financements et versements | lister par projet |
| `EvenementRepository` | **Append-only** : `ajouter` et lectures uniquement | lister pour une entité, lister pour plusieurs entités |
| `SauvegardeRepository` | Lecture et remplacement complets pour l'export et l'import | exporter tout, remplacer tout |
| `UnitOfWork` | Une transaction par cas d'usage, qui donne accès aux ports ci-dessus | valider, annuler |
| `Horloge` | Heure et date courantes (aucun `now()` ailleurs) | maintenant, aujourd'hui |
| `GenerateurId` | Identifiants (UUID) | nouveau |

Exemple de forme d'un port :

```python
class ScenarioRepository(Protocol):
    def obtenir(self, id_scenario: UUID) -> Scenario | None: ...
    def lister_par_projet(self, id_projet: UUID) -> list[Scenario]: ...
    def lister_chargeant_devis(self, id_devis: UUID) -> list[Scenario]: ...
    def enregistrer(self, scenario: Scenario) -> None: ...
    def supprimer(self, id_scenario: UUID) -> None: ...
```

`EvenementRepository` n'a **ni modification ni suppression** : l'interface elle-même rend le principe append-only impossible à violer depuis le cœur.

## 5. Services applicatifs (un par groupe de cas d'usage)

Un service orchestre : il ouvre une transaction, charge ce qu'il faut par les ports, appelle le domaine pour décider et calculer, enregistre, ajoute les événements, valide, puis renvoie une **vue**. Il ne contient pas de règle métier en propre.

| Service | Cas d'usage | Stories |
|---------|-------------|---------|
| `ServiceProjets` | créer, modifier, lister, clore, rouvrir, archiver, supprimer | US-01, 09, 10 |
| `ServiceLots` | ajouter, renommer, supprimer, lister | US-02 |
| `ServiceEstimations` | ajouter, renseigner le montant, supprimer, lister | US-03 |
| `ServiceDevis` | saisir, corriger, supprimer, lister | US-04 |
| `ServiceScenarios` | créer, charger un devis par lot, déclarer ou annuler le statut préférentiel, supprimer, lister | US-05 |
| `ServiceEcheancier` | définir le plan, appliquer un modèle, modifier ou supprimer une échéance | US-06 |
| `ServiceFinancements` | ajouter, ajouter des versements, répéter chaque mois, supprimer | US-07 |
| `ServiceSynthese` | calculer la synthèse d'un projet pour un scénario | US-08 |
| `ServiceSauvegarde` | exporter, importer | US-11 |

Conventions communes :

- **Entrées : des objets de commande** (données simples, par exemple « créer un projet : nom, description, date de fin »).
- **Sorties : des vues** (données simples), avec tout ce que l'écran affiche déjà **calculé** : totaux, statuts, mentions « non couvert » ou « non chiffrée », caractère partiel.
- **Droits d'action calculés par le domaine** : une vue porte, par exemple, `modifiable`, `supprimable` et la **raison du blocage** avec les scénarios concernés. L'écran affiche, il ne décide pas.
- **Contexte d'appel** : chaque méthode reçoit un contexte contenant l'utilisateur courant. En v1 il n'y en a qu'un, mais les signatures n'auront pas à changer le jour où l'app sera partagée.
- **Erreurs** : une violation de règle lève une erreur métier typée (code, message, éléments liés). L'écran l'affiche, il ne la retraduit pas.
- **Aucune entité du domaine ne sort d'un service** : l'IHM ne voit que des commandes et des vues.

Exemple de déroulé, « supprimer un lot » (US-02) :
1. L'écran appelle `ServiceLots.supprimer(contexte, id_lot)`.
2. Le service ouvre une transaction, charge le lot et ses devis par les ports.
3. Le domaine vérifie qu'aucun devis ni estimation n'est rattaché ; sinon il lève une erreur métier qui explique pourquoi.
4. Le service supprime le lot et valide la transaction.

## 6. Adaptateurs de persistance

Dossier `adapters/persistence/sqlalchemy/` : tables, correspondance entre entités du domaine et lignes de base, implémentations des ports, transaction, migrations.

L'accès aux données utilise **SQLAlchemy 2.0 en mode ORM déclaratif**, avec **Alembic** pour les migrations. Ce choix est **enfermé dans ce dossier** : aucun autre bloc ne l'importe (contrôlé par le test d'architecture, §10).

- **Les classes de table ne sortent jamais de l'adaptateur.** Chaque implémentation de port convertit : ligne de base vers entité du domaine, et inversement.
- **Une session par transaction** (par cas d'usage, via `UnitOfWork`), et **chargement explicite** des données liées. La conversion en entités du domaine se fait dans l'adaptateur, donc aucun chargement paresseux ne peut se déclencher ailleurs.
- **Deux familles de classes** : les entités du domaine (figées, sans dépendance) et les classes de table (suivies par l'ORM). Le code de correspondance est le prix de la séparation, et il reste confiné ici.
- **Montants et décimaux exacts.** SQLite n'a pas de vrai type décimal : un `Numeric` y serait stocké en nombre flottant, avec perte de précision. L'adaptateur utilise donc un type dédié (stockage exact en texte ou en entier mis à l'échelle sur SQLite, `NUMERIC` sur PostgreSQL). Le domaine ne voit que des `Decimal`.
- **Dates floues.** Le projet stocke ses quatre colonnes de précision. Les échéances et versements stockent `date_prevue` (fin de période) et `precision_date`. La conversion est faite dans la correspondance.
- **Horodatages** en UTC, affichés à l'heure locale par l'IHM.
- **Contraintes de base en filet de sécurité** (clés étrangères, unicités, valeurs strictement positives) : elles **doublent** les règles du cœur sans les remplacer. Les règles qui ne s'expriment pas en SQL (liste du transverse) ne vivent que dans le cœur.
- **Clés étrangères actives** sur SQLite (elles sont désactivées par défaut), et mode de journal adapté à l'écriture concurrente légère.
- **Migrations versionnées** (Alembic) : le schéma évolue par scripts, et la version du modèle sert aussi à l'export (US-11).
- **Changer de base** : changer l'URL de connexion pour une base prise en charge par SQLAlchemy (PostgreSQL), ou écrire un autre adaptateur qui implémente les mêmes ports.

## 7. IHM Streamlit

L'IHM est une **simple couche de présentation**.

- Elle appelle des services, affiche des vues, convertit les saisies en commandes. Rien d'autre.
- Elle ne contient **aucune règle de gestion**, aucun calcul de total ou de statut, et aucun accès à la base.
- Des **présentateurs** formatent ce qui est purement visuel : montants, dates floues « telles que saisies », couleurs du feu, construction des graphiques à partir de la vue de synthèse.
- Streamlit ré-exécute le script à chaque interaction. Les services sont donc construits **une seule fois** (mise en cache de l'assemblage) ; `st.session_state` ne sert qu'à l'état d'écran (projet ou scénario sélectionné), jamais à des données métier.
- Remplacer Streamlit revient à écrire un autre dossier dans `ui/` qui appelle les **mêmes services**.

## 8. Sauvegarde et restauration (US-11)

Deux filets complémentaires :

| Filet | Où il vit | Rôle |
|-------|-----------|------|
| **Copie native datée** (SQLite : copie cohérente, sans arrêter l'app) | Adaptateur de persistance | Sauvegarde rapide et fidèle, restaurée par un script |
| **Export JSON** (toutes les données, tout l'historique, version du modèle) | `ServiceSauvegarde` + `SauvegardeRepository` | Format **portable**, lisible, indépendant de la base (donc utilisable pour migrer vers PostgreSQL) |

- L'import vérifie le fichier avant d'agir (format, version, cohérence des références), fait une copie de sécurité automatique, puis remplace les données **en une seule transaction** : tout ou rien.
- Un test d'**aller-retour** garantit qu'un export suivi d'un import redonne exactement les mêmes données.
- La copie native est propre à la base utilisée (`pg_dump` le jour où l'on passe à PostgreSQL). L'export JSON, lui, est identique quelle que soit la base.

## 9. Configuration, lancement et installation (Ubuntu)

**Exécution native** pour l'usage quotidien, sans conteneur : c'est le choix le plus simple au quotidien. L'environnement est géré par `uv` : `pyproject.toml` et `uv.lock` (versions verrouillées) rendent l'installation reproductible.

- **Configuration par variables d'environnement**, lues à un seul endroit (`config`). Aucun chemin en dur, aucun secret dans le code. Valeurs par défaut hors du dépôt, selon les conventions Linux : données dans `~/.local/share/budget-travaux/`, journaux dans `~/.local/state/budget-travaux/`, dossier des sauvegardes configurable. Un `.env.example` documente les variables : URL de la base (SQLite par défaut), dossier des sauvegardes, nombre de copies conservées, port.
- **Mode web local** : Streamlit est lancé sans ouverture automatique du navigateur, sur l'adresse locale `127.0.0.1` et un port fixe configurable, avec les statistiques d'usage désactivées. Rien n'est accessible depuis le réseau, donc pas d'authentification en v1.
- **Lanceur** (`scripts/lancer.sh`) : il interroge d'abord le point de santé de Streamlit. Si l'app répond, il rouvre simplement la page. Sinon il la démarre en arrière-plan (PID et journal dans le dossier d'état), attend qu'elle réponde, puis ouvre le navigateur (`xdg-open`). En cas d'échec, une notification (`notify-send`) indique le journal à lire.
- **Arrêt** (`scripts/arreter.sh`) : arrêt propre par le PID. Il est aussi proposé comme action dans le menu du raccourci.
- **Raccourci** : un modèle `.desktop` dans `packaging/linux/`, rempli à l'installation avec les chemins absolus, copié sur le Bureau et dans `~/.local/share/applications/`. Sous Ubuntu, le raccourci du Bureau doit être autorisé une fois.
- **Sauvegarde planifiée** : un service et un timer `systemd --user`, quotidiens, avec `Persistent=true` : une exécution manquée parce que le PC était éteint est rattrapée au démarrage suivant (un `cron` simple la perdrait).
- **Installation et réinstallation** (`scripts/installer.sh`) : vérifie les prérequis (`git`, `uv`, installé par sa méthode officielle s'il manque, `notify-send`), installe les dépendances à partir du fichier de verrouillage, crée les dossiers, applique les migrations, installe le raccourci et le timer, puis restaure la dernière sauvegarde si la base est vide. Il est **idempotent** : le rejouer ne casse rien.
- **Mise à jour** : récupérer le code (`git pull`), puis rejouer `installer.sh` (qui applique les migrations).
- **Conteneur différé** : le `Dockerfile` et le `docker-compose.yml` seront ajoutés le jour d'un déploiement en ligne. L'architecture n'en dépend pas.
- **Assemblage unique** : `bootstrap` lit la configuration, construit les adaptateurs, les injecte dans les services et fournit ces services à l'IHM. C'est le seul endroit qui connaît à la fois les adaptateurs et les services.
- Le fichier de base **vivant** n'est jamais placé dans un dossier synchronisé : seules les copies le sont.

## 10. Stratégie de test

| Niveau | Cible | Moyens |
|--------|-------|--------|
| **Domaine** | Règles et calculs (synthèse, plan de paiement, statuts, dates floues, arrondis) | Tests unitaires sans aucune dépendance ; tests par propriétés pour les invariants (la somme des échéances égale toujours le TTC) |
| **Services** | Cas d'usage et règles hors SQL (scénario préférentiel unique, unicité des devis, verrouillages) | Faux ports **en mémoire** : aucune base nécessaire |
| **Contrat des ports** | Garantir que les faux ports et la vraie base se comportent pareil | Une même série de tests jouée contre le faux en mémoire et contre l'adaptateur SQLAlchemy |
| **Adaptateurs** | Mapping, contraintes, migrations depuis zéro, export et import | SQLite en mémoire ou fichier temporaire |
| **Architecture** | Respect de la règle de dépendance (§2) | `import-linter` |
| **IHM** | Parcours principaux sans erreur | Tests de scénarios d'écran Streamlit, volontairement peu nombreux |

Les cas de test de la synthèse sont ceux de la US-08 : scénario sans financement, découvert en milieu de projet, versement postérieur au dernier paiement, devis sans plan, estimation non chiffrée, scénario sans paiement.

## 11. Arborescence

```
renovation-budget/
├── data_model/
│   └── DataModel.puml
├── user_stories/               # un fichier par story + transverse.md
├── docs/
│   └── architecture.md
├── src/budget_travaux/
│   ├── domain/                 # règles pures
│   ├── ports/                  # interfaces vers la base et le système
│   ├── services/               # cas d'usage, commandes, vues
│   ├── adapters/
│   │   ├── persistence/
│   │   │   └── sqlalchemy/     # tables, mapping, dépôts, transaction, migrations
│   │   └── systeme/            # horloge, générateur d'identifiants
│   ├── ui/
│   │   └── streamlit/          # pages, présentateurs
│   ├── config.py
│   └── bootstrap.py
├── scripts/
│   ├── installer.sh            # installation et réinstallation
│   ├── lancer.sh               # démarrer ou rouvrir l'app
│   ├── arreter.sh
│   ├── sauvegarder.py          # copie native datée
│   └── restaurer.py
├── packaging/linux/
│   ├── budget-travaux.desktop.in
│   ├── budget-sauvegarde.service.in
│   ├── budget-sauvegarde.timer
│   └── icone.svg
├── tests/
│   ├── domain/
│   ├── services/               # avec faux ports en mémoire
│   ├── contrat/                # séries de tests communes aux ports
│   ├── adapters/
│   ├── architecture/
│   └── ui/
├── pyproject.toml
├── uv.lock
├── .env.example
└── .gitignore
```

Les données et les sauvegardes ne sont **pas** dans le dépôt : elles vivent dans les dossiers de l'utilisateur (§9).

## 12. Chemins d'évolution

| Évolution | Ce qu'il faut faire | Ce qui ne bouge pas |
|-----------|--------------------|---------------------|
| **Passer à PostgreSQL** | Changer l'URL, utiliser `NUMERIC`, jouer les migrations, utiliser `pg_dump` pour la copie native | Domaine, services, IHM, export JSON |
| **Autre IHM dans le programme** | Ajouter un dossier dans `ui/` qui appelle les mêmes services | Domaine, services, base |
| **Ligne de commande ou scripts** | Même chose : c'est une IHM de plus, utile aussi pour les tests de bout en bout | Tout le reste |
| **Version web partagée** | Ajouter le `Dockerfile` et déployer le conteneur, ajouter l'authentification à la frontière (connexion OIDC de Streamlit ou en amont), passer à une base serveur, activer le multi-utilisateur | Signatures des services (contexte déjà prévu), domaine |
| **Front séparé (option B)** | Ajouter un dossier `api/` qui expose les services : commandes et vues sont déjà des données simples, donc sérialisables | Domaine, services, base |

## 13. Décisions et points ouverts

| Décision | Choix | Raison |
|----------|-------|--------|
| Architecture | Couches avec ports et adaptateurs | Réalise la séparation stricte demandée, et rend le cœur testable seul |
| Langue du code | Vocabulaire **métier en français** (Projet, Devis, Echeance, Scenario), termes **techniques en anglais** usuels (repository, adapter), identifiants sans accent | Cohérence avec les stories et le modèle |
| Domaine | `dataclass` figées, aucune dépendance externe | Domaine totalement indépendant |
| Accès aux données | SQLAlchemy 2.0 en ORM déclaratif, avec Alembic, confiné à l'adaptateur de persistance | Relations décrites une fois, migrations générées à partir des classes, remplaçable sans toucher au cœur |
| Statuts | Jamais stockés, déduits des événements par le domaine | Principe transverse |
| Droits d'action | Calculés par le domaine, portés par les vues | L'IHM n'a aucune règle à dupliquer |
| Utilisateur | Contexte passé à chaque appel de service | Le multi-utilisateur ne changera pas les signatures |
| Décimaux | Type de stockage exact dédié dans l'adaptateur | Éviter la perte de précision de SQLite |
| Arrondi de la TVA | Ligne par ligne, au centime, isolé dans le module `argent` (RG-15) | Colle à la présentation des devis, un seul fichier à modifier si cela change |
| Dépendances | Contrôle automatique des imports | La règle ne dérive pas avec le temps |
| Exécution quotidienne | Native, environnement géré par `uv` avec fichier de verrouillage | Le plus simple au quotidien, démarrage immédiat, aucun démon |
| Mode web | Streamlit local, adresse `127.0.0.1`, port fixe | Accès réservé au poste, sans authentification en v1 |

Points ouverts à trancher :

- **Granularité des vues** : une vue par écran, ou des vues plus fines réutilisées ? À décider avec les premiers écrans.
- **Politique de migration des exports** : refus en cas de version différente en v1 (US-11), migration au backlog.