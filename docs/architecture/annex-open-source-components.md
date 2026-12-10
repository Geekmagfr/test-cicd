# Annexe — Inventaire des composants et projets évoqués

> **Périmètre :** cette annexe recense les composants logiciels, projets open source, protocoles, plateformes et technologies nommés depuis le début de l'étude du socle CI/CD Blobora et de son accès par des agents IA. Elle constitue un inventaire de veille, pas une validation d'adoption.
>
> **Règle de prudence :** la présence dans cette liste ne signifie ni audit de sécurité, ni validation de licence, ni compatibilité garantie avec notre matériel ou notre architecture. Les licences et l'activité doivent être revérifiées sur les dépôts amont avant toute adoption.

## 1. Forge, gestion de code et automatisation CI/CD

| Élément | Nature / rôle évoqué | Référence | Statut dans Blobora |
|---|---|---|---|
| Forgejo | Forge Git auto-hébergée, forge principale cible | [forgejo.org](https://forgejo.org/) · [Codeberg/Forgejo](https://codeberg.org/forgejo/forgejo) | Cible retenue ; déploiement à réaliser |
| Forgejo Actions | Orchestration CI intégrée à Forgejo | [Documentation Actions](https://forgejo.org/docs/latest/user/actions/) | Candidat initial retenu pour expérimentation |
| Forgejo Runner | Exécuteur des workflows Forgejo Actions | [Dépôt officiel](https://code.forgejo.org/forgejo/runner) | À déployer et tester en environnement isolé |
| GitHub | Forge distante et miroir unidirectionnel envisagé ; plateforme propriétaire, pas un composant open source à adopter | [GitHub](https://github.com/) | Miroir aval conservé pendant la transition |
| GitHub Actions | CI de GitHub, utilisée comme point de comparaison de compatibilité | [Documentation](https://docs.github.com/actions) | À maintenir là où elle existe ; compatibilité Forgejo à vérifier workflow par workflow |
| Woodpecker CI | Moteur CI/CD open source alternatif | [Dépôt officiel](https://github.com/woodpecker-ci/woodpecker) · [Site](https://woodpecker-ci.org/) | Alternative à benchmarker, pas retenue par défaut |
| Dagger | Moteur / framework de pipelines exécutables et portables | [Dépôt officiel](https://github.com/dagger/dagger) · [Site](https://dagger.io/) | Expérimentation ciblée ; pas une dépendance obligatoire |
| Git | Système de gestion de versions distribué sous-jacent | [Dépôt officiel](https://github.com/git/git) | Socle technique |
| Docker Engine / Moby | Runtime et composants de conteneurisation évoqués pour isoler les jobs | [Moby](https://github.com/moby/moby) | À utiliser selon le runtime retenu ; ne pas exposer le socket hôte aux jobs non fiables |
| Docker Desktop | Distribution desktop de Docker, notamment pour l'environnement macOS | [Site](https://www.docker.com/products/docker-desktop/) | Option d'environnement ; produit soumis à ses propres conditions de licence |

## 2. Serveurs MCP et connecteurs Forgejo pour agents IA

Le besoin étudié est de permettre à un agent compatible avec le **Model Context Protocol (MCP)** de consulter et, selon les permissions, de modifier les dépôts Forgejo : fichiers, branches, issues, pull requests, revues et résultats CI.

| Projet | Langage / approche indiquée | Référence | Points à examiner |
|---|---|---|---|
| forgejo-mcp-rs | Rust ; serveur MCP pour Forgejo, Codeberg et Gitea | [Dépôt amont Codeberg](https://codeberg.org/brechanbech/forgejo-mcp-rs) · [miroir GitHub](https://github.com/brechanbech/forgejo-mcp-rs) | Lecture par défaut et écritures protégées annoncées ; vérifier licence, maturité, couverture, modèle de jetons et activité amont |
| forgejo-mcp (goern / agentic-forges) | Go ; serveur MCP utilisant l'API REST Forgejo | [Dépôt actuel](https://git.b4mad.industries/agentic-forges/forgejo-mcp) · [miroir GitHub](https://github.com/goern/forgejo-mcp) | Le dépôt GitHub indique être un miroir en lecture seule ; suivre le dépôt amont actuel. Examiner authentification, transports, permissions et compatibilité de version |
| @vbcdx/forgejo-plugin | Node.js ; serveur MCP avec catalogue d'outils et garde-fous d'écriture | [Dépôt GitHub](https://github.com/VBCDX/forgejo-plugin) | Écritures désactivées par défaut, séparation des niveaux d'autorisation et vérification des résultats annoncées ; examiner le code, la licence et la maintenance |

### Protocole et clients associés

| Élément | Nature / rôle | Référence | Statut |
|---|---|---|---|
| Model Context Protocol (MCP) | Protocole ouvert de connexion entre clients IA et serveurs d'outils / ressources ; ce n'est pas à lui seul un connecteur Forgejo | [Spécification](https://modelcontextprotocol.io/specification/) · [Dépôt](https://github.com/modelcontextprotocol) | Standard d'intégration envisagé |
| Claude / Claude Code | Clients et agents IA cités comme consommateurs potentiels d'un serveur MCP | [Claude Code](https://docs.anthropic.com/en/docs/claude-code) | Client potentiel ; non requis par le connecteur |
| ChatGPT | Client IA envisagé dans la méthode de travail ; l'accès à un serveur MCP dépend des capacités et connexions disponibles dans le produit | [Documentation OpenAI](https://platform.openai.com/docs/) | À valider selon le mode d'intégration disponible |
| Gemini | Famille de modèles / clients IA citée comme cible de portabilité | [Documentation Google AI](https://ai.google.dev/) | Compatibilité à valider selon le client MCP choisi |

## 3. Langages, systèmes et environnements mentionnés

Ces éléments sont des technologies ou environnements, et non des solutions CI/CD à comparer comme telles.

| Élément | Usage évoqué | Référence |
|---|---|---|
| Rust | Langage utilisé par forgejo-mcp-rs | [rust-lang.org](https://www.rust-lang.org/) |
| Go | Langage utilisé par le serveur MCP de goern | [go.dev](https://go.dev/) |
| Node.js | Runtime utilisé par VBCDX Forgejo Plugin | [nodejs.org](https://nodejs.org/) |
| Linux | Environnement d'exécution cible des runners isolés | [kernel.org](https://www.kernel.org/) |
| ARM64 / AArch64 | Architecture matérielle du Mac mini M4 et cible prioritaire des premiers runners | [Documentation Arm](https://www.arm.com/architecture) |
| macOS | Système hôte du Mac mini de laboratoire | [Apple](https://www.apple.com/macos/) |
| SSH | Protocole d'accès distant et de transport Git évoqué pour les opérations locales / forge | [OpenSSH](https://www.openssh.com/) |

## 4. Services et briques complémentaires évoqués

| Élément | Nature | Référence | Remarque |
|---|---|---|---|
| API REST Forgejo | Interface d'administration et d'automatisation de Forgejo | [Documentation API](https://forgejo.org/docs/latest/user/api-usage/) | Interface à privilégier derrière des permissions minimales ; vérifier les endpoints selon la version |
| Conteneurs OCI | Format et écosystème de distribution des images d'exécution | [Open Container Initiative](https://opencontainers.org/) | Épingler les images par digest lorsque pertinent et vérifier leur provenance |
| VM Linux | Environnement isolé envisagé sur le Mac mini pour exécuter les jobs Linux | [Documentation Apple Virtualization](https://developer.apple.com/documentation/virtualization) | Technologie / architecture à sélectionner après essais ; pas un produit déjà retenu |

## 5. Première grille d'audit avant adoption

Pour chaque projet candidat, compléter et dater les vérifications suivantes :

1. **Origine et gouvernance :** dépôt amont, mainteneurs identifiés, activité récente, politique de sécurité et processus de publication.
2. **Licence :** fichier LICENSE, SPDX, dépendances transitives et compatibilité avec les règles de distribution Blobora. Ne pas déduire une licence de la seule présence publique du code.
3. **Sécurité :** gestion des jetons, moindre privilège, isolation, protection contre l'injection de prompt, validation des paramètres, opérations destructives et journalisation.
4. **Fonctionnalités :** dépôts, branches, fichiers, issues, PR, revues, statuts CI, workflows, releases et pagination.
5. **Compatibilité :** versions Forgejo supportées, API utilisées, MCP protocol versions, transports stdio / HTTP, clients pris en charge.
6. **Maintenance :** cadence des versions, dépendances, tests, CI, vulnérabilités ouvertes et délai de correction.
7. **Portabilité :** macOS / Linux, ARM64 / x86_64, installation reproductible et conteneurisation.
8. **Coût d'exploitation :** consommation mémoire/CPU, latence, complexité d'installation et maintenance.

## 6. Orientation provisoire

- Ne pas développer un connecteur Forgejo Blobora avant d'avoir comparé les trois serveurs MCP recensés.
- Réaliser un prototype en lecture seule en premier, sur un dépôt de test.
- Séparer strictement les permissions de lecture, d'écriture courante et d'opérations destructives (fusion, suppression, annulation).
- Exiger une confirmation explicite pour les actions sensibles et relire l'état distant après toute écriture.
- Garder l'intégration indépendante du client IA : MCP doit servir d'interface commune, sans enfermer Blobora dans un fournisseur.
- Réexaminer la politique de contribution du projet officiel Forgejo avant toute proposition amont. L'existence d'un connecteur tiers ne signifie pas qu'il est officiellement adopté ou maintenu par Forgejo.

## 7. Historique et limites de cet inventaire

Cette annexe rassemble les noms évoqués au cours de l'étude initiale du socle CI/CD et de l'accès agentique à Forgejo. Les liens servent de points de départ vers les sources amont. Les licences, versions, compatibilités et niveaux de maintenance ne sont pas déclarés validés tant qu'un audit daté n'a pas été effectué.

Dernière mise à jour : 2026-12-08.
