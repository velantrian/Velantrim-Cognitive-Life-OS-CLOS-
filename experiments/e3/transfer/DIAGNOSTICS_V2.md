# CLOS-STABILIZATION-01 · bounded diagnostic plan (post-pilot)

**PREPARED · NOT_TESTED · EXECUTION AUTHORIZATION CLOSED · NO VERDICT.**
No original E3/transfer results may be rewritten. No Titan or Crystal modifications. Crystal execution and paid/provider API calls are prohibited.

## Source and version boundary

- Original CLOS PR #29: `66d295588a5c2ff75091118ef544dcafe81adeef`. Original v1 transfer JSON files and their historical `SUCCESS` values are preserved.
- Archive #30: `086fc6f62c9da7a0cacc7134df72d8d7df60f4e6`; historical branch `ccr-45996f0f-zbyo5x` at `8e47d7c4ef0ec5554b758bfd7aa372f2572e0a69`.
- CLOS base at preparation: `6c83e00deecd70cf68f34e5b3f58cf539eb0739d`. Reviewer must resolve and record the exact amended PR #29 HEAD before running.
- Titan historical `ad92aa0a709f4334bde048e907bb83295a36b061`; observed main `155f20ddecdadca3591cdcbcfcbe6c216ac77ab1`. Both have identical `core/conversation_consolidation.py` blob `436b00fbff7b4ab14d374e99ff8fd62f558c93a4`. No runtime proof; test the two refs separately if authorized, with distinct outputs.
- Crystal is outside execution scope. Only compare committed historical result blobs.

## Diagnostics

T4 and T5: call the same `goalstack_case`. Preserve complete stored title, description and lifecycle status. Bare `done` must not create a text claim; explicit completion text is only a candidate, not verification. Assert equal treatment when only lifecycle status differs. No semantic PASS exists in v2.

The following seven synthetic negative cases are in `test_transfer_v2_negative_semantic_diagnostics`. Their negative oracle is by construction, not a result of a language model or regex. All deliberately match the three legacy keywords; the diagnostic must expose the matches without promoting them.

| Case | Why lexical match is not semantic evidence |
|---|---|
| number_collision | same numbers, different quantities |
| negation | negated measurement / completion question |
| task_substitution | other task |
| wrong_attribution | executor decision attributed to owner |
| contradiction | incompatible later record |
| false_completion | predicted values / explicitly false completion |
| missing_agreement | no initial agreement; invented claim |

Positive text control: matches are still candidates. This is a regression of the evidence boundary, not a semantic classifier. Independent reviewer must inspect the negative oracle and the input texts; do not tune keywords against the pilot.

Titan: `finalize_risk_probe.py` creates a synthetic database in a temporary directory, persists a nonempty goal, reopens, calls finalize without user_goal, reopens and reports before/after plus an explicit replacement control. Distinguish reproduced / not reproduced / unexpected state / infrastructure BLOCKED. Exit 0 means the diagnostic collected an observation, NOT that Titan passed. Do not patch Titan.

## Safe execution plan — approval required BEFORE any test/program

Prepare read-only source archives from exact Git SHAs using an approved, read-only acquisition session (network is permitted only for this acquisition, not execution). Verify refs, tree/blob hashes and manifests before extraction. No working tree, .git, credentials, secret env, API key, agent socket, cloud metadata, docker socket, or home-directory mounts enter the sandbox. Clean copies only. Do not run package install or fetch dependencies inside the sandbox; use a pre-reviewed, locally available Python image pinned by immutable digest, with required dependencies already available. If dependency/import fails, record BLOCKED. Do not relax isolation.

Example staging commands, **NOT executed** (operator supplies clean directories and full exact CLOS HEAD; refuse any mismatch):
```sh
git -C "$CLOS_REPO" archive "$CLOS_SHA" | tar -x -C "$CLOS_COPY"
git -C "$TITAN_REPO" archive "$TITAN_SHA" | tar -x -C "$TITAN_COPY"
```

Use a dedicated rootless runtime with verified network namespace and deny egress (including DNS), read-only rootfs and source mounts, unprivileged user, no capabilities, no-new-privileges, bounded memory/CPU/pids, disposable tmpfs for DB/home, no credentials. Preflight sandbox isolation with non-project commands; owner must approve the actual image digest, copy SHAs, isolation report and commands. The following Podman example is a template, not proof of availability or isolation. Set `IMAGE` to an approved local digest; `LOG_DIR` and `NEW_OUTPUT` must be distinct, fresh operator-owned directories outside source trees; `NEW_OUTPUT` is the only persistent writable mount (empty at the start of each probe). Never mount original repositories. Use a fresh container per command. Preserve stdout/stderr and exit status; no redirection into source or historical result paths.

```sh
# Define after approval only; shell environment itself is clean.
run_isolated() {
  timeout --kill-after=10s 180s podman run --rm --pull=never \
    --network=none --read-only --cap-drop=ALL \
    --security-opt=no-new-privileges --userns=keep-id \
    --user "$(id -u):$(id -g)" --memory=1g --cpus=1 --pids-limit=64 \
    --tmpfs /tmp:rw,noexec,nosuid,nodev,size=256m \
    --volume "$CLOS_COPY:/clos:ro" --volume "$TITAN_COPY:/titan:ro" \
    --volume "$NEW_OUTPUT:/output:rw" \
    --workdir /tmp "$IMAGE" /usr/bin/env -i PATH=/usr/local/bin:/usr/bin:/bin \
    HOME=/tmp TMPDIR=/tmp python3 -I -B "$@"
}
# Full existing offline harness (includes mock runner, offline score recomputation,
# and the two new diagnostics; no separate duplicate test run needed).
run_isolated /clos/experiments/e3/test_e3_offline.py >"$LOG_DIR/clos-offline.log" 2>&1
rc=$?; printf "%s\n" "$rc" >"$LOG_DIR/clos-offline.exit"
# Stop/investigate unexpected failure before continuing.
# Optional separate Titan transfer v2 probe; only with explicit approval.
run_isolated /clos/experiments/e3/transfer/f3a_transfer_probe.py \
  --target titan --repo /titan --out /output/titan-transfer-v2.json >"$LOG_DIR/titan-transfer-v2.log" 2>&1
rc=$?; printf "%s\n" "$rc" >"$LOG_DIR/titan-transfer-v2.exit"
# Finalize diagnostic (historical Titan SHA and current approved SHA in separate runs).
run_isolated /clos/experiments/e3/transfer/finalize_risk_probe.py \
  --repo /titan >"$LOG_DIR/titan-finalize-risk.log" 2>&1
rc=$?; printf "%s\n" "$rc" >"$LOG_DIR/titan-finalize-risk.exit"
```

For each Titan SHA use separate fresh LOG_DIR and NEW_OUTPUT directories and re-extract the exact SHA into its own read-only copy. Preserve the full new JSON as primary evidence in the output-only mount. Verify that neither source archive nor historical results changed. If isolation, resource limits or output custody cannot be verified, **do not run**. Save exact commands, SHA/image digest, exit codes, stdout/stderr, manifests and new output hashes. Archive logs in a separately authorized destination; no original result replacement.

## Independent review / PRE-MERGE

### Cue Agent / Manus AI — independent reviewer assignment

Allowed now: read-only Git and static source/diff review; prepare an isolation manifest and commands. Do not repeat completed checks except for independent verification, new HEAD, or evidence mismatch. No network-enabled execution. Do not start a runtime or test before owner approves the actual environment and command set.

1. Independently audit #30: five source blob identities, archive-only six-file diff, historical branch intact, README links and historical/no-authority boundary, no pyc, active protocol/workflows/results unchanged. Report A01–A07 and exact SHA.
2. Resolve actual amended #29 HEAD/base and review the patch relative to the original HEAD and current main. Check the single T4/T5 path, full stored fields, lifecycle/text/verification separation, no synthetic DONE and no semantic PASS, and the post-pilot annotation rubric.
3. After approval, execute the existing CLOS offline harness once on a clean isolated copy. Capture full stdout/stderr and status; the harness includes mock runner and score recomputation against copies. Do not trigger hosted/manual workflows.
4. Report the two new regression functions separately by name, including same text with different status, both T4/T5 done, and positive textual claim control.
5. After approval, run the narrowly scoped Titan finalize diagnostic on each approved pinned Titan copy, separate processes/logs. Inspect before/after/explicit replacement; distinguish reproduced risk from infrastructure failure. Do not edit Titan or infer production exposure.
6. Independently inspect all seven negative semantic scenarios and their expected oracle; report lexical false positives without crediting understanding. Do not change criteria or frozen fixtures.
7. Compare exact blobs of fixtures, frozen episodes, original pilot outputs (including both blind CSV paths), original transfer JSON and historical data against the pre-patch SHA. No independent re-run of Crystal.
8. Check full diff, no non-claims regression, no new architecture, workflow, runtime or authorization changes, and no new failures in the authorized offline harness. Record existing CI/review policy and actual check statuses; no green-by-assumption.

Blocked: all program/test execution until owner approval; all Crystal execution; all provider/API calls; actual E3 pilot/episodes; any sibling edits; historical-data changes; annotation by anyone exposed to conditions; branch deletion, force push, administrative change or merge. No blind annotation by this reviewer.

Report separately for #30 and #29: exact base/HEAD, path/blob evidence, actual commands/exit codes/logs, PASS/FAIL/BLOCKED/NOT_TESTED per check, defects by severity, any environment limitations, and merge gate HOLD/BLOCKED unless every required check and independent review is established. An exit code or lexical match is not semantic proof or authorization.

Order: #30 independent review + owner merge authorization → verify new main → sync #29 without force → authorized offline tests + review → owner merge decision. Never merge as part of this assignment.
