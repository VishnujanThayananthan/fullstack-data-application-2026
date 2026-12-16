# Review de la verticale `reservations`

Je travaille seul : pas de binôme pour l'échange. J'ai relu la verticale moi-même,
avec la grille ci-dessous.

| Point de contrôle | OK / KO | Ce que j'ai corrigé |
|---|---|---|
| Aucun SQL ni requête SQLAlchemy dans le router | OK | |
| Aucune `HTTPException` dans le service (uniquement les exceptions métier) | OK | Le service lève `RessourceIntrouvable` et `ConflitMetier`, traduites en 404 et 409 par le gestionnaire global |
| Aucun `commit()` dans le repository | OK | Seulement des `flush()` ; le commit est fait par `get_db` |
| `response_model` sur les 4 routes | OK | |
| Schéma de lecture construit depuis l'objet SQLAlchemy, sans champ interne | KO → OK | L'ancien `ReservationRead` (version en mémoire) avait `extra="forbid"` : remplacé par `from_attributes=True` |
| La requête de chevauchement couvre les cinq cas, y compris l'englobant | OK | Vérifié avec le script `test-reservations.ps1` (voir `cas-tests-chevauchement.md`) |
| Pas de f-string dans une requête SQL | OK | |
| Pas de N+1 sur `GET /reservations` | OK | La relation `item` n'est pas chargée par le schéma de lecture, donc il n'y a pas de N+1 |
| Migration relue, `downgrade()` testé | OK | Le modèle `Reservation` n'a pas changé depuis le schéma initial : aucune nouvelle migration |
| Aucune dépendance ajoutée sans justification | OK | |

## Erreur rencontrée pendant l'écriture
Le premier code proposé par l'IA pour le repository plantait au démarrage avec
`TypeError: 'function' object is not subscriptable` : la méthode `list` masquait le
type `list` de Python dans les annotations des méthodes suivantes. Corrigé avec
`from __future__ import annotations`.