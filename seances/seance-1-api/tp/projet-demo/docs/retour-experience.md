# Retour d'expérience — travailler avec un agent

Outils : GitHub Copilot (agent dans PyCharm) et Claude (chat). Projet réalisé seul.

J'ai utilisé Claude (chat) comme assistant tout au long du projet : explications, relecture de mes fiches et plans, code des étapes 1 à 3 de la feature avis et des corrections de la revue finale, et aide à la rédaction des documents. Copilot a produit le reste du code, sous ma validation (diffs relus, tests lancés, recette).

## Où l'agent s'est trompé, et comment je l'ai vu

| Erreur | Comment je l'ai vue | Correction |
|---|---|---|
| Copilot a ajouté `note_moyenne` et `nombre_avis` à `ItemRead` avec des valeurs par défaut : la liste `GET /items` affichait « 0 avis » pour tous les objets. | En relisant le diff de l'étape 4 : tests verts, comportement faux. | Schéma `ItemDetail` réservé au détail. |
| Le skill `fiche-feature` ne s'est pas déclenché seul : Copilot a écrit une spec libre (10 catégories, filtre multiple) sans poser de questions. | La réponse ne suivait pas le template. | Relancé en citant le fichier `SKILL.md` : il a alors posé ses questions. |
| La fiche « catégories » oubliait 3 cas de refus (non connecté ×2, filtre inconnu). | Relecture avec la checklist de la prof. | Ajoutés à la main avant validation. |
| Les plans proposaient une nouvelle infrastructure de tests frontend (`unittest` et des doubles). | Relecture du plan (la porte la plus rentable). | Critères testés côté API, frontend vérifié par la recette. |
| Mon plan corrigé pour « catégories » oubliait la modification de catégorie dans l'interface (US-02). | Trouvé par l'agent relecteur. | Formulaire ajouté sur la page de l'objet. |
| Copilot a inventé l'identifiant de migration `a1b2c3d4e5f6` au lieu de le laisser générer par Alembic. | En listant `alembic/versions`. | Laissé tel quel (il fonctionne), noté ici. |
| Le relecteur a signalé un faux positif (`client_carol`) et n'a pas pu lancer Git ni les tests. | En vérifiant le fichier. | Écarté ; tests et diff vérifiés par moi. |

## Mes propres erreurs

- **La migration des avis manquait**, alors que les tests étaient verts : les tests créent le schéma avec `create_all`, sans passer par Alembic. Je l'ai vu en listant `alembic/versions`. Leçon : vérifier aussi `alembic upgrade`, `downgrade` et `check`.
- **Commits oubliés** : le TP 5 et les étapes 1 à 3 d'avis ont été commités en une fois après coup.
- **Fichier mal nommé** : `7addf6463004_create_avis..py` (deux points), trouvé par le relecteur.
- **Un test cassé exprès oublié dans le code** : le filtre par catégorie était resté désactivé (`pass`). Repéré avec `git status`, puis restauré.
- **Secrets** : j'ai collé le secret JWT sur jwt.io, et après un exercice, il était resté à la valeur `secret`. L'avertissement `InsecureKeyLengthWarning` me l'a signalé. Remplacé par un secret aléatoire de 64 caractères, uniquement dans `.env` (jamais commité).
- **`AGENTS.md` jamais commité** : une ligne de mon `.gitignore` l'ignorait. Je pensais l'avoir rendu ; c'est la relecture finale qui me l'a montré.

## Ce que la revue finale m'a appris

Une relecture complète du dépôt avant le rendu a trouvé ce que je n'avais pas vu (détails dans `revue-finale.md`) :

- **J'avais protégé les écritures, pas les lectures** : n'importe quel utilisateur connecté pouvait lire toutes les réservations. C'est l'oubli d'autorisation vu en séance 5. Corrigé avec 4 tests.
- **Des imports et des routers en double dans `main.py`** : je pensais avoir relu les diffs, mais pas assez attentivement.
- **Une erreur 500 au lieu de 422** quand on envoyait `null` sur un champ obligatoire.

Leçon : relire chaque diff ne suffit pas, il faut aussi relire le projet entier à la fin, avec un regard neuf.

## Ce qui a bien marché

- **Le plan relu avant de coder** : c'est là que j'ai évité le plus de travail inutile.
- **L'agent relecteur dans une conversation neuve** : il a trouvé des défauts que je n'avais pas vus.
- **Casser les règles exprès** : les tests protègent vraiment (ils passent au rouge sans la règle).
- **Copilot s'est arrêté** quand il manquait l'étape 2, au lieu de sortir du périmètre.

## Ce que je ferais autrement

Commiter à chaque étape, ouvrir `projet-demo` comme projet dans PyCharm dès le début, vérifier les migrations et pas seulement les tests, et tester aussi les **lectures** dans la matrice d'autorisation.
