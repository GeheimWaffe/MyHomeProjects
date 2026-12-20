# US-09 : Retrouver mes projets

> **En tant que** membre du foyer, **je veux** voir la liste de mes projets dès l'ouverture de l'app, **afin de** reprendre un dossier ou d'en démarrer un nouveau.

**Critères de fin**

- [ ] L'écran d'accueil liste mes projets avec, pour chacun : le **nom**, la **date de fin des travaux** (telle que saisie), le **statut** (ouvert, clos, archivé) et le **nom du scénario préférentiel** (ou « aucun »).
- [ ] Les projets sont triés par **date de fin des travaux**, la plus proche en premier (calculée à la fin de la période, RG-01).
- [ ] Les projets **archivés** sont masqués par défaut, et un filtre permet de les afficher.
- [ ] Je peux **ouvrir** un projet, ou en **créer** un (US-01).
- [ ] Sans projet, l'écran m'invite à en créer un.

**Notes**

- Le statut n'est pas stocké : il est calculé à partir des événements du projet (US-10). Un projet sans événement est « ouvert ».
- Le scénario préférentiel est lui aussi calculé à partir des événements des scénarios (US-05).
- L'écran est en **lecture seule** : rien ne se saisit ici, hormis le lancement de la création d'un projet.
- Hors périmètre : indicateurs de trésorerie dans la liste (feu vert ou rouge, totaux), recherche, tri personnalisé.