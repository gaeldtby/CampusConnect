# CampusConnect

Plateforme web permettant aux étudiants de découvrir les événements du campus et de s'y inscrire, et aux organisateurs de les publier et de les modifier.

Projet réalisé dans le cadre du module « Conduire et documenter un projet en mode Agile » (EFREI, 2026-2027), Groupe 6.

## État du projet

**Prototype en cours de développement.** Les fonctionnalités ci-dessous sont implémentées dans le prototype Flask ; les autres sont seulement planifiées.

| Fonctionnalité | Ticket Jira | État |
|---|---|---|
| Créer un compte, se connecter | CCG6-5, CCG6-6 | Implémenté |
| Consulter la liste des événements | CCG6-7 | Implémenté |
| Rechercher un événement par nom | CCG6-9 | Implémenté |
| S'inscrire à un événement | CCG6-10 | Implémenté |
| Publier / modifier un événement | CCG6-12, CCG6-13 | Implémenté |
| Centres d'intérêt et recommandations | CCG6-8 | Planifié |
| Notification en cas de modification | CCG6-11 | Planifié |
| Chat d'événement | CCG6-14 | Planifié |

## Règles métier

- Une adresse e-mail ne peut servir qu'à un seul compte.
- Un étudiant ne peut pas s'inscrire deux fois au même événement.
- L'inscription est refusée lorsque l'événement est complet.
- Seul l'organisateur d'un événement peut le modifier.

## Lancer le projet

Prérequis : Python 3.

```bash
git clone https://github.com/gaeldtby/GAK-CS07.git
cd campusconnect
python -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Ouvrir ensuite http://127.0.0.1:5000. La base SQLite est créée au premier lancement.

## Structure

```
campusconnect/
├── app.py              # routes et règles métier (Flask)
├── requirements.txt
├── static/style.css
├── templates/          # pages HTML (Jinja2)
└── docs/uml/           # sources PlantUML
```

## Outils

- **Jira** : Product Backlog, Sprints, suivi (projet CCG6) : https://gael-tambaye.atlassian.net/jira/software/projects/CCG6/summary?atlOrigin=eyJpIjoiMDg0NDUzYTE0NzAyNDEwOWI5MGNmMmVmNDk5NmIyZDQiLCJwIjoiaiJ9
- **Confluence** : documentation fonctionnelle, technique et utilisateur : https://gael-tambaye.atlassian.net/wiki/spaces/CampusConn
- **GitHub** : code source, branches, Pull Requests

## Documentation

- Diagramme de cas d'utilisation : [UML/Schéma de cas d'utilisation.png](UML/Schéma%20de%20cas%20d'utilisation.png)
- Diagramme de classes : [UML/Diagramme de classes.png](UML/Diagramme%20de%20classes.png)
- Diagramme de séquence : [UML/Diagramme de séquence.png](UML/Diagramme%20de%20s%C3%A9quence.png)
- Spécifications et guide utilisateur : voir l'espace Confluence ci-dessus.

## Contribuer

1. Créer une branche par User Story, nommée avec la clé Jira : `feature/CCG6-10-inscription`.
2. Faire des commits courts avec la clé Jira : `CCG6-10: refuse l'inscription si l'événement est complet`.
3. Ouvrir une Pull Request vers `main` avec la clé Jira dans le titre et une description des tests effectués.
4. Obtenir une revue d'un autre membre avant de fusionner.
5. Ne jamais pousser directement sur `main`, ni de mot de passe ou de secret.

## Équipe

Kerem Uslu, Aleksandrs Dementjevs, Gael Tambaye et Martin Beauchaine
