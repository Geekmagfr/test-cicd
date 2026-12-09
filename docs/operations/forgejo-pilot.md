# CI-04.6 — Prototype Forgejo sur Mac mini M4

État : préparation, pas de Forgejo ni runner démarré par cette PR.
Le laboratoire reste privé, sans secrets de publication ni données de production.

## 1. Préflight non destructif

Depuis une copie locale du laboratoire :

```bash
python3 tools/mac_preflight.py --volume /Volumes/Partage
```

Le rapport JSON indique architecture et version macOS, RAM, CPU, montage exact,
type de filesystem, capacité disponible, indicateurs disque et présence des
commandes (pas leur fonctionnement). Il ne divulgue pas de numéros de série,
UUID, liste de fichiers, variables d'environnement, ni jetons. Il ne crée pas
de dossier, ne démarre pas de service, n'installe rien et ne modifie aucun
disque. Les appels diskutil sont des lectures et sont bornés par un timeout.
Le code 0 signifie seulement que les seuils préliminaires sont satisfaits ;
`deployment_authorized` est toujours false. Toute propriété inconnue impose
une revue lorsqu'elle est nécessaire. Le code 1 signale un blocage, une revue
ou un hôte non pris en charge.

Seuils de départ proposés (pas des besoins mesurés) : 40 Gio libres SSD,
20 Gio libres HDD, 16 Gio de RAM, ARM64, APFS pour le volume externe.
Ne jamais reformater un disque existant en réponse au rapport. Si exFAT,
volume absent ou autre incompatibilité, choisir un emplacement distinct après
revue. Ne pas partager les dépôts personnels avec un runner.

La santé SMART, l'identité stable du volume, les droits POSIX, le comportement
des symlinks, la stabilité USB, la compatibilité des images ARM64, et les
permissions en VM restent à mesurer séparément. La présence de la commande
container n'implique pas que Forgejo Runner puisse utiliser son backend.

## 2. Déploiement envisagé après revue du préflight

- Forgejo stable/LTS maintenu, installation Linux ARM64 depuis une distribution
  officielle avec signature vérifiée ou image OCI épinglée. Aucun tag flottant.
- Serveur isolé (VM Linux ARM64, cible initiale 2 Gio/2 vCPU), SQLite sur disque
  virtuel SSD. Dépôts et archives dans un espace dédié HDD, idéalement disque
  virtuel Linux à filesystem natif pour éviter les anomalies des montages
  partagés macOS; sauvegarde cohérente hors VM sur un autre support.
- Runner séparé (VM Linux ARM64, cible 6 Gio/4 vCPU), runtime Docker-compatible
  dans cette VM, caches et espaces de travail SSD. Tester Docker/Podman dans
  la VM; pas de socket du Mac ni de passthrough vers l'hôte. Apple Container
  demeure candidat à évaluer, aucun support Forgejo Runner présumé.
- Le serveur est accessible uniquement depuis le Mac et le réseau privé du
  runner (pas de port public, pas de tunnel externe), inscription publique
  désactivée; compte admin distinct. Accès runner limité au dépôt de test.
- Générer la configuration avec la version de Forgejo Runner retenue, puis
  vérifier explicitement les options : label unique
  `blobora-arm64-lab:docker://IMAGE_EPINGLEE_PAR_DIGEST`, capacité 1 pour le
  smoke test puis 2 après mesure, conteneurs non privilégiés, volumes autorisés
  vides, `container.docker_host: "-"` (ne partage pas le socket avec les jobs).
  Ne pas utiliser un label host, ni automount. Ce texte est une spécification,
  pas une configuration prête à démarrer. Les versions et digests sont choisis
  et vérifiés au moment du déploiement.
- La VM runner ne reçoit que les données du laboratoire. Aucun montage du
  dossier utilisateur, du volume Partage ou des identifiants GitHub.
- Avant démarrage du serveur, vérifier le montage et l'identité stable du
  volume attendu, l'espace et les permissions; ne jamais créer un répertoire
  de substitution en cas de déconnexion.

La limitation réseau des jobs (liste d'hôtes nécessaires) est une étape avant
tout code non approuvé. Le smoke test ne prouve pas une isolation complète.

## 3. Première exécution

Le workflow [Forgejo ARM64 isolation smoke](../../.forgejo/workflows/arm64-smoke.yml)
est manuel et indépendant de GitHub Actions. Il ne clone rien et vérifie
uniquement Linux ARM64 et l'absence du socket Docker standard/export
DOCKER_HOST. Il ne constitue pas une attestation du checkout.

1. Importer une copie privée de test-cicd, sans miroir push et sans secret
   GitHub. Vérifier que les workflows actifs viennent de .forgejo/workflows,
   et non du fallback .github/workflows.
2. Enregistrer un runner dédié à ce dépôt avec l'image ARM64 épinglée.
3. Déclencher manuellement le smoke test; relever SHA déclaré, run/job,
   résultat, temps d'attente et durée. Tester également une exécution qui
   échoue volontairement sur une branche de test, puis vérifier qu'elle
   n'est pas considérée réussie. Ne pas modifier main de production.
4. Tester isolation (pas d'accès aux secrets, volumes, socket ou API
   non nécessaires), suppression des espaces temporaires et restauration
   d'une sauvegarde.
5. Mesurer les mêmes contrôles portables sur GitHub puis Forgejo, à froid
   et à chaud, 3 répétitions minimum par configuration, capacité 1 puis 2.
   Collecter temps d'attente, temps job, RAM, CPU et espace SSD/HDD;
   préciser versions, image, SHA, arch et état du cache. Ne pas comparer
   ARM64 et x86_64 comme des environnements identiques.

## 4. Miroir : décision de sécurité

La documentation officielle du push mirror Forgejo indique que ce mécanisme
force le push. Il est donc **désactivé dans le pilote et non retenu comme
mécanisme de production** tant qu'il ne garantit pas la non-divergence.
Préférer un processus dédié qui récupère les refs distantes, vérifie
l'ascendance et utilise exclusivement des refspecs explicites sans force.
Un push Git normal rejette les divergences apparues entre vérification et
envoi; la vérification préalable seule ne suffit pas. Ne jamais utiliser
`git push --mirror`, `--force`, refspec préfixé par +, suppression de ref
ou écrasement de tags. Aucun push réel à ce stade. Tester sur deux dépôts
jetables, y compris divergence, modification concurrente et panne réseau,
puis autorisation de migration par dépôt. Exclure métadonnées et secrets;
GitHub reste autoritaire en attendant.

## Références officielles (consultées le 9 décembre 2026)

- [Installation Forgejo](https://forgejo.org/docs/latest/admin/installation/)
- [Configuration SQLite](https://forgejo.org/docs/latest/admin/installation/database-preparation/)
- [Configuration Forgejo Runner](https://forgejo.org/docs/latest/admin/actions/configuration/)
- [Sécurité runner](https://forgejo.org/docs/latest/admin/actions/security/)
- [Accès Docker des jobs](https://forgejo.org/docs/latest/admin/actions/docker-access/)
- [Workflows Forgejo](https://forgejo.org/docs/latest/user/actions/overview/)
- [Miroirs et avertissement de force push](https://forgejo.org/docs/latest/user/repo-mirror/)
- [Sauvegardes et restauration](https://forgejo.org/docs/latest/admin/setup/backup/)

## Critères d'acceptation de cette étape

- [x] Architecture et préflight documentés.
- [x] Tests unitaires simulés du préflight.
- [x] Workflow smoke manuel préparé.
- [ ] Préflight sur le Mac réel et revue des résultats.
- [ ] Versions, digests et configuration d'installation validés.
- [ ] Smoke réel, isolation et sauvegarde/restauration.
- [ ] Benchmarks et miroir sans écrasement démontrés.
