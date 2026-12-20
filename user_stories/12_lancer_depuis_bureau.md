# US-12 : Lancer l'application depuis le bureau

> *Brouillon à valider.*

> **En tant que** membre du foyer, **je veux** lancer l'application depuis un raccourci sur mon bureau Ubuntu, **afin de** l'utiliser comme n'importe quelle application, sans ouvrir de terminal.

**Critères de fin**

- [ ] Un raccourci « Budget travaux » est présent sur le **Bureau** et dans le **menu des applications**. Un clic démarre l'app et ouvre ma page dans le navigateur par défaut.
- [ ] Si l'app tourne déjà, le raccourci **rouvre simplement la page**, sans seconde instance.
- [ ] Le navigateur ne s'ouvre que **quand l'app est prête** : je ne tombe jamais sur une page d'erreur de chargement.
- [ ] Si le démarrage échoue (port occupé, erreur de configuration), une **notification** m'explique le problème et m'indique où lire le journal.
- [ ] Je peux **arrêter** l'app proprement, depuis le menu du raccourci ou par un script.
- [ ] L'app n'est accessible que **depuis mon poste** (adresse locale) : aucune identification n'est demandée, et personne d'autre sur le réseau ne peut la voir.
- [ ] Mes **données et mes sauvegardes** sont rangées hors du dossier du code : supprimer ou re-cloner le code ne les efface pas.
- [ ] Un **script d'installation unique** prépare tout : environnement, raccourci, sauvegarde planifiée. Il restaure la dernière sauvegarde si la base est vide, et on peut le rejouer sans dégât.

**Notes**

- **Fermer l'onglet n'arrête pas l'app** : le serveur continue de tourner jusqu'à l'arrêt explicite.
- Sous Ubuntu, un raccourci déposé sur le Bureau doit être **autorisé une fois** (clic droit, « Autoriser le lancement »). Le script d'installation l'indique.
- Le port est **fixe** et configurable, ce qui permet de reconnaître « mon app » d'un autre programme qui occuperait le même port.
- Mettre à jour l'app : récupérer le code, puis rejouer le script d'installation, qui applique les migrations de base.
- Hors périmètre : démarrage automatique à l'ouverture de session, accès depuis un autre appareil, authentification, autres systèmes que Linux Ubuntu.