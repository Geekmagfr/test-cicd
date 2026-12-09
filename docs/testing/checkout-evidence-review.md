# Revue indépendante — expérience du 9 décembre 2026

La PR 3 fusionnée a produit le run 48334777365, tentative 1, job unique
148412669689, sur le commit approuvé `124ff679f5cf513086b1f167b98dffcfcac3d14c`.
Le job a duré 18 s, dont 2 s de signature, 10 s d'autocontrôle et 1 s de
publication d'artifact (horodatages API arrondis). Aucun gain ou surcoût net
par rapport à un témoin n'est mesuré.

Le vérificateur de laboratoire reconstruit les octets attendus à partir de la
politique fixée après fusion, vérifie leur digest puis demande à gh de récupérer
et vérifier l'attestation publiée. Il ne télécharge pas l'archive conservée
(artifact 16298404548, 7208 octets). Il vérifie certificat, prédicat, sujet,
horodatage, tentative API et unicité du job. Aucun droit de signature.
La CI de la PR exécute ce vérificateur sur un runner distinct et ne constitue
pas à elle seule une approbation de son code : revue du vérificateur requise.
Pas de validation applicative ni de passage automatique au statut passed dans
Local Manager. Ce contrôle est volontairement ponctuel, sans généralisation
aux workflows multi-jobs ni dépendance envers la conservation de l'archive.
