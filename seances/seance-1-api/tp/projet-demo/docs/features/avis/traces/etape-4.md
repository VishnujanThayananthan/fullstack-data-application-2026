**Défaut trouvé à la revue du diff** : note_moyenne et nombre_avis ajoutés à ItemRead avec des valeurs
par défaut → la liste GET /items affichait 0 avis pour tous les objets. Tests verts car ils ne
testaient que le détail. Corrigé par Copilot sur ma demande : schéma ItemDetail réservé au détail,
plus un test sur la liste.