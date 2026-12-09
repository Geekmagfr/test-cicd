# Mac mini M4: storage and resource layout

## Hardware baseline

| Item | Confirmed configuration |
|---|---|
| Host | Apple Mac mini M4 |
| Unified memory | 16 GB |
| Persistent external storage | Mechanical hard drive over USB |
| Fast local storage | Internal SSD |
| Primary development volume | Existing external volume under `/Volumes/Partage` (where applicable) |

The external drive capacity, filesystem, encryption state, health and internal SSD free capacity have not yet been confirmed. Do not apply final quotas or deployment paths until these facts are collected.

## Placement policy

### External USB HDD — persistent data

Candidate data:
- Forgejo Git repositories and Git LFS objects;
- persistent attachments and archives;
- project documentation;
- backup copies and exported configuration.

The HDD is not the preferred location for high-churn temporary build directories, container layers, dependency caches or databases with frequent random writes.

### Internal SSD — active execution

Candidate data:
- Forgejo database in the initial deployment;
- runner workspaces and checkouts;
- temporary build directories;
- dependency and compilation caches;
- Dedicated Linux runner VM disk and image layers;
- short-lived test artifacts.

All caches must be bounded and disposable. Cache loss must not affect source-of-truth data or reproducibility.

## Resource envelope

The following is an initial planning envelope, not a measured allocation:

- Linux VM memory: start around 6 GB, then tune.
- Runner concurrency: start at 1 for the diagnostic smoke test, then 2 after measurement.
- VM CPU: start around 4 virtual CPUs, subject to macOS responsiveness.
- Preserve adequate memory and CPU headroom for macOS and Forgejo.
- Do not increase concurrency until benchmarks show acceptable latency and memory pressure.

The initial pilot uses a dedicated Linux VM, not the Mac host socket. Container images must support the target architecture. An ARM64 job does not validate x86_64 compatibility. See [pilot preflight](forgejo-pilot.md).

## Mount and startup safety

Before Forgejo starts:
1. Confirm the expected external volume is mounted.
2. Confirm the expected filesystem path resolves to the mounted volume.
3. Confirm required directories are writable by the service account.
4. Fail closed if the volume is missing.
5. Never allow the service to create a replacement empty data directory on the internal system disk.

Use stable volume identifiers and a launch mechanism with explicit dependency checks. Avoid relying only on a user-facing volume name if it can change.

## Filesystem checks

Before selecting the final filesystem, verify:
- case sensitivity requirements;
- POSIX ownership and permissions;
- symlink behavior;
- filesystem health;
- encryption and recovery-key handling;
- compatibility with the chosen container and backup tooling.

APFS is generally the preferred native macOS filesystem for this use case. Avoid placing live Forgejo repositories and service data on exFAT because its permission and filesystem semantics are unsuitable for this role.

## Backup and recovery

The external HDD is primary persistent storage, not a complete backup strategy.

Maintain an independent second copy on another device or remote destination. Back up:
- Forgejo database using a consistent database-aware procedure;
- repositories and LFS data;
- attachments and packages if used;
- configuration and deployment manifests;
- secrets/keys using a separate secure process.

Test a full restore to a clean location. GitHub mirroring does not preserve all forge metadata and is not a substitute for this backup.

## Operational risks

| Risk | Mitigation |
|---|---|
| USB cable or disk disconnect | Mount checks; service stop/fail-closed behavior; independent backup |
| HDD random I/O bottleneck | Keep database, runner workspaces and caches on SSD |
| HDD full | Monitor capacity; retention policy; alerts |
| SSD full from caches/images | Quotas, pruning and bounded caches |
| Memory pressure | Two-job initial limit; monitor before increasing |
| ARM64-only success | Add x86_64 validation where required |
| Sudden power loss | Database-aware backups and tested recovery |

## Measurements to collect

- HDD model, capacity, filesystem and SMART/health status where available.
- USB connection type and negotiated speed.
- Internal SSD capacity and free space.
- Cold and warm checkout/build timings.
- Runner peak memory and CPU.
- Disk I/O during image extraction, dependency install and integration tests.
