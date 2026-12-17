---
name: fiche-feature
description: Rédige la fiche d'une nouvelle fonctionnalité de GearShare dans
  docs/features/<nom>/fiche.md. À utiliser quand on demande de cadrer, spécifier,
  décrire, écrire la spec ou rédiger la PRD d'une feature (ex. « on va ajouter des
  avis, tu peux m'écrire la spec ? »), avant tout plan ou tout code.
---

# Rédiger une fiche feature

1. Ne rédige rien tout de suite. Pose d'abord des questions, une série à la fois, sur :
   le problème, les utilisateurs, les cas de refus, ce qui est hors périmètre.
   Attends mes réponses avant la série suivante.
2. Lis le code concerné (modèles, services, routers) pour remplir l'évaluation technique.
   Signale explicitement tout prérequis absent de l'existant.
3. Remplis docs/templates/fiche-feature.md et écris le résultat dans
   docs/features/<nom>/fiche.md.
4. Dans la section « Options et compromis », propose des options mais laisse la colonne
   « Décision » vide : c'est à moi de trancher.
5. Formule le problème sans solution, et donne à l'hypothèse une métrique mesurable.
6. Chaque user story a au moins un critère d'acceptation de refus.
7. Les critères sont au format Given / When / Then et décrivent un comportement
   observable : ils ne mentionnent ni route, ni code HTTP, ni table, ni nom de fichier.
8. Numérote les stories US-01, US-02… et les critères AC-01.1, AC-01.2… : ces numéros
   servent à nommer les tests (test_ac_01_1_...).
9. La section « Hors périmètre » est obligatoire et liste au moins trois éléments.
10. N'écris aucun code et ne crée aucun autre fichier que la fiche.
    Laisse le statut à « brouillon » : c'est moi qui le passe à « validée ».