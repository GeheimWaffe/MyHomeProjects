# US-11 : Sauvegarder et restaurer mes données

> *Brouillon à valider. Story transverse : c'est l'exigence non fonctionnelle numéro un du projet.*

> **En tant que** membre du foyer, **je veux** pouvoir sauvegarder mes données et tout restaurer rapidement après une panne, **afin de** ne jamais perdre un dossier de travaux.

**Critères de fin**

- [ ] Un bouton **Exporter** produit un fichier complet et lisible (JSON) : toutes les données et tout l'historique des événements, avec la date d'export et la version du modèle de données.
- [ ] Un export suivi d'un import redonne **exactement les mêmes données** : c'est vérifié par un test.
- [ ] Un bouton **Importer** restaure les données à partir d'un export. L'app valide d'abord le fichier (format, version, cohérence des références), puis demande une **confirmation explicite**.
- [ ] Avant de remplacer les données, l'import fait une **copie de sauvegarde automatique**. S'il échoue en cours de route, les données actuelles restent intactes (tout ou rien).
- [ ] Si la version du modèle de l'export ne correspond pas à celle de l'app, l'import est refusé avec un message clair.
- [ ] Un **script de sauvegarde** réalise une copie cohérente de la base, datée, dans un dossier configurable, et ne garde que les N dernières (30 par défaut). Il est planifié par un **timer systemd utilisateur** qui rattrape une exécution manquée quand le PC était éteint.
- [ ] Un **script de restauration** remet en place une copie datée.
- [ ] Sur une **machine neuve**, je récupère le code (Git) et mes sauvegardes, puis **une seule commande** (`scripts/installer.sh`) prépare l'app, le raccourci et la sauvegarde planifiée, et restaure la dernière copie si la base est vide (US-12).
- [ ] La restauration a été **jouée une fois de bout en bout** sur un environnement vierge, et la procédure est documentée.

**Notes**

- Le fichier de base **vivant** ne doit jamais être placé directement dans un dossier synchronisé (risque de corruption pendant une écriture). Seules les **copies** datées le sont.
- La copie de sauvegarde se fait par un mécanisme prévu pour cela (copie cohérente), jamais en dupliquant le fichier pendant que l'app écrit dedans, et sans avoir à arrêter l'app.
- L'export et l'import passent par la **couche d'accès aux données** : ils fonctionnent à l'identique quelle que soit la base utilisée (SQLite aujourd'hui, une autre demain).
- L'import **remplace** l'ensemble des données, il ne fusionne pas.
- Les exports et copies contiennent des **données financières** du foyer : à ranger dans un espace privé.
- Hors périmètre : migration d'un export ancien vers un modèle plus récent, rappel automatique quand aucune sauvegarde n'a été faite depuis longtemps, chiffrement des sauvegardes.