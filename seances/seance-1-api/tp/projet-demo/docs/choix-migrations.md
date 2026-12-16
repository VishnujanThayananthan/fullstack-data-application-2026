# Choix : comment appliquer les migrations au démarrage

## Réponses aux questions

**1. Deuxième `docker compose up`, quand la base est déjà à jour ?**
Le service `migrate` lance `alembic upgrade head`, remarque que la base est à jour et
ne fait rien. Il s'arrête sans erreur (`Exited (0)`), et le backend démarre normalement.

**2. Si une migration échoue ?**
`migrate` s'arrête : `docker compose ps -a` affiche `Exited (1)`, et
`docker compose logs migrate` montre l'erreur. Le backend ne démarre pas, car il
attend que `migrate` réussisse.

**3. Trois instances du backend en même temps, en production ?**
Avec un `entrypoint.sh`, les trois lanceraient la migration en même temps sur la même
base : il y a un vrai risque de plantage. Avec un service `migrate`, la migration est
lancée une seule fois, avant le démarrage des instances.

**4. Avec `--reload` en développement ?**
Oui, ça marche. `--reload` redémarre seulement l'API quand le code change. Pour
appliquer une nouvelle migration, je lance `docker compose run --rm migrate`.

## Mon choix : le service `migrate`

- Chaque service a un seul rôle : `migrate` met la base à jour, `backend` sert l'API.
- Si une migration échoue, l'API ne démarre pas sur une mauvaise base.
- La migration n'est faite qu'une fois, même avec plusieurs instances.
- Pas de script shell à écrire.