# CI-04.5 — Laboratoire de preuve du checkout

## Périmètre

Prototype GitHub Actions isolé, conforme à la [proposition ADR-0001 transversale](https://github.com/Geekmagfr/Blobora-Project-Template/blob/b92abab24443d43251757caea6869954cc0f25d5/docs/adr/0001-ci-checkout-evidence.md). Ce n'est pas une preuve de test applicatif, ni le déploiement Forgejo. Le workflow ne lance aucun script du dépôt dans le job signataire : seule la vérification Git fixe est exécutée.

## Exécution

- [Workflow de validation PR](../../.github/workflows/checkout-evidence-validation.yml) : un job hébergé, lecture seule, sans signature, exécute les tests déterministes.
- [Workflow de signature](../../.github/workflows/checkout-evidence.yml) : uniquement push main dans le dépôt exact (identifiant GitHub 1489013696), un seul job, timeout 5 minutes. Aucun secret durable. Les permissions d'attestation sont limitées à ce job ; aucun accès aux données du Mac.
- Checkout explicite de l'événement, comparaison HEAD avant/après, état propre et objet de type commit. Rapport JSON de 2 Kio maximum, artefact et bundle conservés sept jours dans Actions ; l'attestation publique peut rester dans le registre de transparence au-delà de cette durée. Aucun contenu de rapport ni bundle journalisé volontairement.
- Auto-vérification de la signature puis deux cas négatifs sur le runner (octets du rapport modifiés et mauvais digest signataire). Les délais dépassés ne sont pas assimilés à un rejet cryptographique. Le succès du job n'est pas une vérification indépendante.

## Outils utilisés

| Outil | Version / pin | Rôle et licence |
|---|---|---|
| actions/checkout | [v4, 11d5960a326750d5838078e36cf38b85af677262](https://github.com/actions/checkout/tree/11d5960a326750d5838078e36cf38b85af677262) | MIT, checkout exact |
| actions/attest | [v4, 1e69f48acb82d1966a394da916b4c1698aa569d6](https://github.com/actions/attest/tree/1e69f48acb82d1966a394da916b4c1698aa569d6) | MIT, signature Sigstore ; droits id-token:write, attestations:write et artifact-metadata:write documentés pour cette version |
| actions/upload-artifact | [v4, ea165f8d65b6e75b540449e92b4886f43607fa02](https://github.com/actions/upload-artifact/tree/ea165f8d65b6e75b540449e92b4886f43607fa02) | MIT, rétention limitée ; pas de remplacement d'artefact |
| Git, Python 3, Bash, GNU timeout | versions de l'image ubuntu-latest à relever | contrôle standard et tests ; pas de module Python tiers |
| [GitHub CLI](https://github.com/cli/cli) | version préinstallée du runner à relever ; sous-commande attestation verify et flags requis | MIT, vérification cryptographique ; pas de remplacement automatique du binaire |

Versions d'actions résolues et licences/action.yml consultées au commit indiqué. Ce lot ne prétend pas avoir audité exhaustivement toutes les dépendances transitives ; revoir leur provenance et leurs vulnérabilités avant toute adoption hors laboratoire. La dépendance au service public GitHub/Sigstore est expérimentale. Le CLI local 2.46.0 observé dans l'environnement de travail ne dispose pas de la sous-commande attestation.

## Tests locaux sans réseau

```bash
python3 -m unittest discover -s tests -v
```

La suite exécute le même bloc Python que le job, extrait du workflow, sur des dépôts Git temporaires ; elle ne prétend pas tester la cryptographie ni les services GitHub. Les échecs ne créent pas de rapport. Le YAML et la syntaxe Bash ont également été vérifiés localement.

## Revue indépendante après fusion

Ne pas sélectionner le digest attendu depuis l'artefact reçu. Le mainteneur/agent doit d'abord fixer le commit de fusion revu pour le workflow (le SHA provient de la revue Git, hors des données à vérifier) et l'identité du dépôt, puis identifier le run push correspondant. Utiliser un GitHub CLI maintenu disposant de la commande et des options décrites dans le [manuel](https://cli.github.com/manual/gh_attestation_verify).

1. Interroger le run via l'API GitHub, vérifier le dépôt, le SHA, l'événement push, la branche main, la conclusion success et la tentative actuelle ; relever l'identifiant du run et le numéro de tentative. Interroger les jobs de cette tentative (route `/repos/Geekmagfr/test-cicd/actions/runs/{run_id}/attempts/{attempt}/jobs`), vérifier pagination exhaustive, un seul job en tout, nom exact Checkout evidence lab et conclusion success. Relever son identifiant numérique. Ne pas réutiliser le rapport d'une tentative précédente.
2. Examiner l'artefact avec le nom exact `checkout-evidence-RUN-ATTEMPT`, du run attendu, non expiré ; vérifier taille et nombre avant téléchargement, extraire dans un répertoire temporaire isolé sans exécuter son contenu. N'accepter que les deux fichiers attendus, sans liens symboliques, report.json <= 2048 octets et bundle.jsonl <= 1 Mio.
3. Vérifier la signature avec l'identité et le digest indépendamment approuvés. Exemple depuis le répertoire temporaire des deux fichiers, avec APPROVED_SHA fourni indépendamment :

```bash
gh attestation verify report.json \
  --repo Geekmagfr/test-cicd \
  --bundle bundle.jsonl \
  --signer-workflow Geekmagfr/test-cicd/.github/workflows/checkout-evidence.yml \
  --signer-digest "$APPROVED_SHA" \
  --source-digest "$APPROVED_SHA" \
  --source-ref refs/heads/main \
  --deny-self-hosted-runners \
  --predicate-type https://github.com/Geekmagfr/test-cicd/blobora-checkout-lab/v1 \
  --format json > verified.json
```

4. Inspecter le résultat **vérifié** et non le bundle brut comme preuve : identité/certificat du dépôt et identifiant immuable, workflow appelant, signataire, digest source, environnement, invocation run/tentative et prédicat. Comparer le prédicat au rapport strictement (aucune clé inconnue ou dupliquée) ; SHA attendu, mesuré avant et après identiques au SHA approuvé, contrôle git-commit-type-v1, résultat success. Le certificat Fulcio associe l'invocation au run et à la tentative ; seule l'unicité exhaustive du job autorisé permet de lier le job numérique au pilote. La structure effective des métadonnées certifiées de gh est à relever sur le premier bundle réel. Si un attribut manque ou si l'association est ambiguë, le résultat reste inconnu.

5. Rejouer les négatifs (artefact altéré, mauvais digest, run/tentative erronés, job absent/ambigu et checkout incorrect) ; distinguer vérification cryptographique réelle et fixtures. Relever durée du job/étapes, taille de report.json et bundle.jsonl, taille archive, appels réseau observés et version du CLI. Ne pas conclure à une économie de tokens ni de minutes facturées sans mesure.

**Aucun passage automatique à verified_checkout/passed dans Local Manager.** Le prototype doit être réellement exécuté puis revu et la liaison exacte confirmée avant cette intégration. Le contrôle Git seul ne prouve pas l'exécution sûre de tests applicatifs ; le cas des PR, matrices, Forgejo et runners locaux reste hors périmètre.

## État initial

Tests locaux : 11 réussis ; parsing YAML et syntaxe Bash réussis. Signature réelle et vérification cryptographique indépendante non exécutées avant fusion ; aucun résultat distant anticipé.
