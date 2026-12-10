# Architecture overview

## 1. Purpose and scope

This repository is the test laboratory for the Blobora CI/CD foundation. Its purpose is to validate an architecture for source hosting, automated checks, runner isolation, artifact handling and GitHub mirroring.

This document describes the **target architecture**, not an assertion that the services have already been installed.

### Goals

- Make Forgejo the authoritative forge for Blobora projects.
- Keep GitHub as a downstream mirror and public distribution point.
- Run routine CI workloads on infrastructure controlled by the project.
- Reuse test commands and profiles across repositories and CI providers.
- Balance execution speed, security and operating cost.
- Introduce the system progressively without disrupting existing GitHub workflows.

### Non-goals

- Reimplement Git, a forge, or a CI execution engine.
- Move every repository before the pilot is measured.
- Expose the Mac mini or its personal data to untrusted CI jobs.
- Treat a Git mirror as a complete backup of forge metadata.

## 2. Target logical architecture

```text
Developers / automation agents
             |
             v
       Forgejo (primary)
       - Git repositories
       - Pull requests / reviews
       - issues and permissions
       - workflow orchestration
             |
             v
      Forgejo Actions
             |
             v
       Isolated runners
       - Linux ARM64 first
       - bounded concurrency
       - temporary workspaces
             |
             v
       Shared CI contracts
       - project profiles
       - test scripts
       - reports / artifacts
             |
             v
    results and required checks
             |
             +------> GitHub mirror
                       (downstream only)
```

Blobora Portal may later consume forge and CI information through documented APIs. It is not part of the initial execution critical path.

## 3. Forge and source-of-truth policy

Forgejo is the intended source of truth once deployed and validated.

- Pull requests and merges take place on Forgejo.
- GitHub receives a one-way mirror of Git refs and repository content.
- Direct changes on GitHub are not part of the normal workflow.
- Mirror jobs must fail visibly on divergence; they must never overwrite remote history. The [native Forgejo push mirror](https://forgejo.org/docs/latest/user/repo-mirror/) uses force push, so it remains disabled; a separately tested non-forcing push mechanism is required. See [CI-04.6 pilot](../operations/forgejo-pilot.md).
- Issues, pull requests, comments, settings, secrets and workflow metadata are forge data and are not assumed to be mirrored by Git.

Until Forgejo is operational, existing GitHub repositories and their current workflows remain authoritative. Migration is a separate, explicitly approved step.

## 4. CI orchestration and portability

Forgejo Actions is the initial orchestration candidate because it is integrated with the selected forge. Its workflow syntax is similar to GitHub Actions, but compatibility is not assumed to be complete.

To reduce provider lock-in:

- Keep project test logic in repository scripts or reusable, versioned tooling.
- Keep provider-specific workflow files thin: checkout, environment setup, call shared commands, publish results.
- Avoid depending on provider-specific marketplace actions when a small, maintained script or standard tool is sufficient.
- Record every provider-specific exception.
- Validate portability in the pilot before copying workflows across repositories.

Dagger may be evaluated as a way to define portable, reproducible execution pipelines. It is not a mandatory dependency. Woodpecker CI remains an alternative to benchmark, not a second production orchestrator by default.

## 5. Runner topology

### Initial target

- One dedicated Linux ARM64 execution environment hosted by the Mac mini M4.
- Forgejo server and runner responsibilities logically separated.
- CI jobs execute in isolated, disposable environments.
- Start the diagnostic smoke test with one job, then use a concurrency limit of two after measurement.
- Increase concurrency only after measuring memory pressure, queue time and disk throughput.

The Mac mini is an Apple Silicon host. Linux containers run through a Linux virtualization layer on macOS; container architecture and image compatibility must be checked explicitly.

### Trust zones

1. **Forge service zone:** persistent forge data and configuration.
2. **Runner control zone:** runner registration and orchestration.
3. **Job execution zone:** short-lived job containers or VMs with least privilege.
4. **Artifact zone:** explicitly published outputs with retention limits.
5. **Backup zone:** independent copies and recovery material.

Do not expose the host Docker socket or broad host filesystem mounts to untrusted jobs. Do not pass publication credentials to ordinary pull-request workflows.

## 6. CI validation profiles

The initial conceptual profiles are:

| Profile | Intended scope | Typical checks |
|---|---|---|
| P0 Documentation | Documentation-only changes | Markdown, links, YAML/JSON syntax, documentation examples where executable |
| P1 Standard | Routine application changes | Syntax, formatting/lint, unit tests, dependency checks |
| P2 Integration | Cross-module, API, persistence or installer changes | P1 plus integration, compatibility and end-to-end checks |
| P3 Release | Release candidate or publication | Full required suite, packaging, security review and artifact verification |

Profiles are a starting taxonomy, not an automatic permission system. A security-sensitive change must not be downgraded because it touches few files. Required checks are determined by project policy and risk, with human review for sensitive changes.

## 7. Storage architecture

The reference host has:
- Apple Mac mini M4
- 16 GB unified memory
- mechanical USB external drive for persistent storage
- internal SSD for fast temporary work

Proposed allocation:

| Data | Preferred location | Rationale |
|---|---|---|
| Forge repositories and persistent attachments | External USB HDD, subject to filesystem and reliability checks | Capacity and persistence |
| Forge database | Internal SSD initially | Random I/O and latency |
| Runner workspaces | Internal SSD | Clone, checkout and build throughput |
| Dependency/build caches | Internal SSD, bounded | Avoid repeated downloads and HDD random I/O |
| Container VM and image storage | Internal SSD | Image layers and container I/O |
| Long-term archives / backups | External HDD plus independent second destination | Recovery |

The HDD must be mounted and validated before services that depend on it start. A missing volume must cause a clear startup failure, not silently create an empty directory on the system disk.

The external drive is not the only backup. GitHub is not a complete backup of forge metadata or service configuration.

## 8. Security baseline

- Dedicated service accounts and least-privilege tokens.
- No personal files or credentials in runner execution environments.
- Isolated jobs with disposable workspaces.
- No secrets for untrusted pull requests.
- Separate publication/deployment credentials from test credentials.
- Pin container images and third-party actions to reviewed versions or immutable digests where supported.
- Keep runner software and base images patched.
- Restrict network access where practical.
- Retain logs and reports without retaining secrets.
- Test backup restoration, not only backup creation.

The runner threat model and actual isolation guarantees must be reviewed against the selected Forgejo Runner version and execution backend before accepting untrusted contributions.

## 9. Observability and performance

The pilot must measure rather than assume:

- queue wait time;
- runner startup time;
- job duration;
- cold-cache and warm-cache duration;
- CPU and memory peak;
- SSD and HDD throughput / latency;
- cache hit rate and cache size;
- failures, retries and flaky-test rate;
- mirror delay and divergence events.

Run representative workloads at concurrency 1, 2 and (only if safe) 4. The initial configured concurrency remains two until results justify a change.

## 10. Rollout strategy

1. Document and inventory existing repository workflows.
2. Build the isolated Forgejo and runner prototype.
3. Validate storage mount, backup and recovery.
4. Benchmark representative jobs on ARM64.
5. Test provider-neutral project scripts and profiles.
6. Pilot on this repository and one representative application repository.
7. Compare results with existing GitHub Actions.
8. Approve migration repository by repository.
9. Integrate read-only CI status visibility into Blobora Portal later.

## 11. Open questions

- Exact macOS version and available internal SSD capacity.
- External HDD capacity, filesystem, encryption and health.
- Docker/VM runtime and supported ARM64 execution strategy.
- Forgejo deployment method and database choice.
- Backup destination and recovery objectives.
- Artifact retention limits.
- Which existing repositories are suitable pilots.
- Whether Dagger adds measurable value over portable scripts.
- Whether Woodpecker offers a meaningful advantage for any workload.

## 12. References

- [Forgejo Actions overview](https://forgejo.org/docs/latest/user/actions/overview/)
- [Forgejo Actions administration](https://forgejo.org/docs/latest/admin/actions/)
- [Forgejo Actions security](https://forgejo.org/docs/latest/admin/actions/security/)
- [Woodpecker CI documentation](https://woodpecker-ci.org/docs/)
- [Dagger documentation](https://docs.dagger.io/)
- [GitHub Actions documentation](https://docs.github.com/en/actions)
