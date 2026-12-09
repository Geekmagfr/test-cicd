"""One-shot lab policy: approved values are independent of signed input."""
import hashlib
import json
import pathlib
import subprocess
import tempfile

REPO = "Geekmagfr/test-cicd"
SHA = "124ff679f5cf513086b1f167b98dffcfcac3d14c"
RUN = 48334777365
ATTEMPT = 1
JOB = 148412669689
REPO_ID = 1489013696
WORKFLOW = ".github/workflows/checkout-evidence.yml"
REF = "refs/heads/main"
TYPE = f"https://github.com/{REPO}/blobora-checkout-lab/v1"
DIGEST = "29213e8f90c35905e9116185339c0b7d52254f85514532e948efe944cb0d503a"

def require(condition, label):
    if not condition:
        raise SystemExit("Verification rejected: " + label)

def gh(*args):
    result = subprocess.run(["gh", *args], stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, timeout=60, check=False)
    require(result.returncode == 0, "gh command")
    require(len(result.stdout) <= 2_000_000, "response size")
    return json.loads(result.stdout)

def api(path):
    return gh("api", path)

def verify():
    run = api(f"repos/{REPO}/actions/runs/{RUN}/attempts/{ATTEMPT}")
    for key, value in {"id": RUN, "run_attempt": ATTEMPT, "head_sha": SHA,
                       "event": "push", "head_branch": "main", "path": WORKFLOW,
                       "status": "completed", "conclusion": "success"}.items():
        require(run.get(key) == value, "run " + key)
    require(run["repository"]["id"] == REPO_ID and
            run["head_repository"]["id"] == REPO_ID, "repository IDs")
    jobs = api(f"repos/{REPO}/actions/runs/{RUN}/attempts/{ATTEMPT}/jobs?per_page=100")
    require(jobs["total_count"] == 1 and len(jobs["jobs"]) == 1, "unique job")
    job = jobs["jobs"][0]
    for key, value in {"id": JOB, "run_id": RUN, "run_attempt": ATTEMPT,
                       "head_sha": SHA, "name": "Checkout evidence lab",
                       "status": "completed", "conclusion": "success"}.items():
        require(job.get(key) == value, "job " + key)
    report = {"format": "blobora-checkout-lab-v1", "repository": REPO,
              "repository_id": REPO_ID, "event": "push", "ref": REF,
              "run_id": RUN, "run_attempt": ATTEMPT, "job_key": "checkout-evidence",
              "workflow": WORKFLOW, "workflow_sha": SHA, "expected_sha": SHA,
              "before_sha": SHA, "after_sha": SHA, "control": "git-commit-type-v1",
              "result": "success"}
    data = (json.dumps(report, sort_keys=True, separators=(",", ":")) + "\n").encode()
    require(hashlib.sha256(data).hexdigest() == DIGEST, "canonical report digest")
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / "report.json"
        path.write_bytes(data)
        flags = ["--repo", REPO, "--signer-workflow", f"{REPO}/{WORKFLOW}",
                 "--source-ref", REF, "--source-digest", SHA, "--signer-digest", SHA,
                 "--deny-self-hosted-runners", "--predicate-type", TYPE, "--format", "json"]
        # No --bundle: retrieve the published attestation from GitHub by digest.
        entries = gh("attestation", "verify", str(path), *flags)
        require(isinstance(entries, list) and len(entries) == 1, "unique verified attestation")
        check_result(entries[0], report)
    print("Independent lab verification succeeded: published signature, exact policy, run/attempt and unique job.")

def check_result(entry, report):
    result = entry["verificationResult"]
    cert = result["signature"]["certificate"]
    uri = f"https://github.com/{REPO}/{WORKFLOW}@{REF}"
    expected = {"issuer": "https://token.actions.githubusercontent.com",
                "subjectAlternativeName": uri, "buildSignerURI": uri,
                "buildSignerDigest": SHA, "buildConfigURI": uri,
                "buildConfigDigest": SHA, "runnerEnvironment": "github-hosted",
                "sourceRepositoryURI": f"https://github.com/{REPO}",
                "sourceRepositoryIdentifier": str(REPO_ID),
                "sourceRepositoryDigest": SHA, "sourceRepositoryRef": REF,
                "buildTrigger": "push",
                "runInvocationURI": f"https://github.com/{REPO}/actions/runs/{RUN}/attempts/{ATTEMPT}"}
    for key, value in expected.items():
        require(cert.get(key) == value, "certificate " + key)
    require(bool(result.get("verifiedTimestamps")), "verified timestamp")
    statement = result["statement"]
    require(statement["predicateType"] == TYPE, "predicate type")
    require(statement["predicate"] == report, "predicate")
    require(statement["subject"] == [{"name": "report.json", "digest": {"sha256": DIGEST}}],
            "subject")

if __name__ == "__main__":
    verify()
