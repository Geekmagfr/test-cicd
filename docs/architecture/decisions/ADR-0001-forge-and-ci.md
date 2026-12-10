# ADR-0001: Forge, CI orchestration and mirror strategy

- **Status:** Accepted as the project direction; implementation pending.
- **Date:** 2026-12-08
- **Decision owners:** Blobora project maintainers

## Context

Blobora needs a maintainable development foundation that reduces dependence on a single hosted provider, supports local execution, provides reproducible validation and controls operating cost. GitHub remains useful for public visibility and distribution.

The reference hardware is an Apple Mac mini M4 with 16 GB unified memory, an internal SSD and a mechanical USB external drive.

## Decision

1. Adopt self-hosted Forgejo as the intended primary forge.
2. Keep GitHub as a downstream, one-way mirror. Native Forgejo push mirroring uses force push and is not approved; require non-forcing explicit refs and divergence tests (see [pilot](../../operations/forgejo-pilot.md)).
3. Start with Forgejo Actions and Forgejo Runner.
4. Run jobs in isolated, disposable Linux environments, initially targeting ARM64.
5. Keep test logic and validation contracts portable and independent of forge-specific workflow syntax.
6. Start with one job for the diagnostic smoke test, then two concurrent jobs after measurement.
7. Keep Dagger as an experiment and Woodpecker as an alternative to benchmark; neither is a mandatory production dependency at this stage.
8. Require human review for sensitive changes and keep publication credentials outside ordinary CI jobs.

## Rationale

Forgejo provides repository management and integrated Actions orchestration in one self-hosted platform. This minimizes initial operational complexity while meeting the current requirements.

A one-way mirror avoids ambiguous authority and accidental bidirectional history conflicts. Keeping test commands outside provider-specific workflows limits migration cost and preserves the option to change orchestrators later.

The Mac mini is sufficient for a pilot, but 16 GB of memory and the mechanical external drive require conservative concurrency and deliberate storage placement.

## Consequences

### Positive

- Control over forge hosting and CI execution.
- Reduced dependence on hosted runner quotas and pricing.
- Ability to run local checks and CI with shared commands.
- Clear authority boundary between Forgejo and GitHub.
- Incremental adoption without immediate migration of all projects.

### Costs and risks

- The project becomes responsible for patching, monitoring, backups and recovery.
- Local hardware availability becomes part of CI availability.
- ARM64 testing does not prove x86_64 compatibility.
- Forgejo Actions is not fully interchangeable with GitHub Actions.
- A Git mirror does not mirror forge metadata.
- A mechanical USB HDD can limit random I/O and introduces mount/disconnection risks.

## Rejected or deferred alternatives

### GitHub as the only forge with self-hosted runners

Deferred because the selected direction prioritizes Forgejo autonomy and GitHub as a mirror. This remains a fallback during transition.

### Woodpecker CI as the initial orchestrator

Deferred to avoid operating a second CI control plane before a demonstrated need. Benchmark it against Forgejo Actions during the pilot.

### Dagger as a mandatory pipeline engine

Deferred until a representative proof of concept demonstrates portability or caching benefits that justify its added dependency.

### GitLab self-managed

Not selected for the initial pilot because its broader feature set and operational footprint are not currently justified.

## Validation required before production use

- Forgejo backup and full restore test.
- Mirror direction and divergence handling test.
- Runner isolation and secret-exposure tests.
- ARM64 image compatibility tests.
- Cold/warm cache and concurrency benchmarks.
- Comparison against current GitHub Actions on representative repositories.
- Documentation of known Forgejo/GitHub workflow incompatibilities.

## Review triggers

Revisit this ADR if:
- local runner availability becomes a project bottleneck;
- the Mac mini cannot meet throughput or memory requirements;
- ARM64 incompatibility blocks important workloads;
- Forgejo Actions lacks a required capability;
- maintenance costs exceed the benefit of self-hosting.
