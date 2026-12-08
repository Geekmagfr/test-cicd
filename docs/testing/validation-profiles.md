# CI validation profiles

## Purpose

Profiles describe the expected depth of automated validation for a change. They are intended to standardize behavior across Blobora repositories while allowing each project to provide language- and framework-specific commands.

Profiles are a policy vocabulary, not a replacement for project-specific test design.

## Profiles

| Profile | Intended changes | Example checks |
|---|---|---|
| P0 — Documentation | Documentation-only changes | Markdown lint, link checks, YAML/JSON syntax, documentation build, executable examples when relevant |
| P1 — Standard | Routine application changes | Formatting/lint, syntax/type checks, unit tests, dependency and secret scanning |
| P2 — Integration | API, persistence, module boundaries, installers, cross-component changes | P1 plus integration tests, contract tests, supported-version matrix, E2E and clean-install/update tests |
| P3 — Release | Release candidates and publication | Full required suite, packaging, artifact integrity, security checks, release metadata and smoke tests |

## Selection rules

- The project declares its supported profile and required checks.
- File-based change detection may optimize execution but must not be the only risk assessment.
- Security-sensitive areas (authentication, authorization, secrets, update mechanisms, dependency resolution, data migration and release workflows) require explicit policy.
- A small diff is not necessarily a low-risk change.
- A maintainer may require a higher profile.
- A workflow must not be able to mark a required check as passed when it was skipped unexpectedly.

## Portable command contract

Each repository should expose stable commands or scripts for the checks it supports. CI-provider workflows should call those commands rather than embed project logic in provider-specific YAML.

Illustrative interface (commands will be defined per project):

```text
ci/check-docs
ci/check-style
ci/test-unit
ci/test-integration
ci/test-e2e
ci/check-security
ci/package
ci/verify-artifact
```

The exact implementation may use shell scripts, language-native task runners or a pipeline SDK after evaluation. Do not introduce Dagger solely to satisfy this naming convention.

## Result contract

Each check should:
- return a non-zero exit code on failure;
- write useful, non-secret logs;
- produce machine-readable reports where practical;
- distinguish failed, skipped and not-applicable checks;
- avoid mutating source files unexpectedly;
- declare required tools and environment variables;
- be runnable locally with documented prerequisites.

## Resource-aware execution

- Run independent checks in parallel only when runner capacity permits.
- Start the Mac mini pilot with two concurrent jobs.
- Use dependency and container caches only as performance optimizations; a cold-cache run must still work.
- Keep caches bounded and disposable.
- Avoid running the full expensive matrix for documentation-only changes unless documentation examples or generated artifacts require it.

## Security requirements

- Never expose publication secrets to untrusted pull-request code.
- Do not treat successful lint or unit tests as a security approval.
- Pin actions and container images to reviewed versions or immutable digests where supported.
- Keep release signing and publishing in a separate, restricted workflow.
- Preserve required human review for high-risk changes.

## Initial adoption

This profile model must be validated against representative Blobora repositories before being declared mandatory. Existing repository-specific checks must not be removed until equivalent coverage is demonstrated.
