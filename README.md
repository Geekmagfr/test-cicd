# Blobora CI/CD — Test Lab

> Laboratoire de validation et de prototypage du futur socle CI/CD de Blobora.

Ce dépôt sert à expérimenter, mesurer et documenter les choix techniques du socle CI/CD Blobora avant leur généralisation aux autres dépôts.

## Orientation retenue

- **Forge de référence cible :** Forgejo auto-hébergé.
- **Miroir distant :** GitHub, en synchronisation unidirectionnelle depuis Forgejo.
- **Orchestration initiale envisagée :** Forgejo Actions.
- **Exécution cible :** runners isolés, en priorité Linux ARM64 sur le Mac mini M4.
- **Priorités :** équilibre entre rapidité, sécurité et coût.
- **Principe :** réutiliser les outils existants et rendre les contrôles portables entre forges.

## Matériel de référence

- Apple Mac mini M4
- 16 Go de mémoire unifiée
- Stockage persistant principal : disque dur mécanique USB
- Stockage rapide de travail : SSD interne du Mac

Le disque mécanique est destiné aux données persistantes et aux archives. Les espaces de travail CI, caches, images de conteneurs et compilations intensives sont prévus sur le SSD interne.

## État du projet

Ce dépôt est un laboratoire de conception. Les éléments décrits comme « cible », « proposé » ou « à tester » ne doivent pas être considérés comme déployés ou validés.

Voir :
- [Vue d'ensemble de l'architecture](docs/architecture/overview.md)
- [Décision ADR-0001 — Forge et stratégie CI](docs/architecture/decisions/ADR-0001-forge-and-ci.md)
- [Stockage sur Mac mini M4](docs/operations/mac-mini-storage.md)
- [Profils de validation](docs/testing/validation-profiles.md)
- [Annexe — Inventaire des composants et projets évoqués](docs/architecture/annex-open-source-components.md)
- [Laboratoire de preuve du checkout CI-04.5](docs/testing/checkout-evidence-lab.md)
- [Prototype Forgejo CI-04.6 et préflight Mac](docs/operations/forgejo-pilot.md)

## Principes de travail

1. Étudier les solutions open source existantes avant de développer une brique spécifique.
2. Mesurer les performances sur le matériel réel plutôt que supposer des gains.
3. Isoler les exécutions CI et appliquer le moindre privilège.
4. Garder les tests et scripts réutilisables indépendamment de la forge.
5. Migrer progressivement, sans interrompre les CI existantes.
6. Documenter les décisions, alternatives et résultats d'expérimentation.

## Statut

**Phase :** documentation initiale, préparation du prototype Forgejo et essai de preuve de checkout GitHub.  
**Aucun service de production n'est déclaré opérationnel par ce dépôt.**
