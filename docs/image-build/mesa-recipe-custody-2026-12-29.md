# Mesa/LLVM recipe-only custody: Image-build Work procedure

Source-only successor of PR52 036bfb2bbcbed35586da105cbc25faaec60d150b.
Use the installed PR61 5668970053b71702a9d0aecd91e5ddcacd175dfb producer and
the existing independent Host-deploy protected authority and grant procedure.
This helper neither grants execution nor replaces the exclusive writer fence.
No installation aggregate repin is intended.

This selection is specifically the combined 11-stage Mesa/LLVM additive
workload (not the separate LLVM checkpoint, TurboVNC, xterm or i3).
Use the actual independently selected published 66-package compiler manifest,
not the hosted fixture or an inferred manifest. Check that the current
compiler generation and its custody remain approved and that the predecessor
has all required inherited paths. The graphical preparer will refuse missing
dependencies; if the exact order differs, stop for reconciliation rather than
change the helper's scope.

## Prepare two independently selected snapshots

All paths below must be canonical absolute paths, under the existing Project
owner's exclusive custody; use fresh directories. Keep reports outside recipe
trees. No other writer from pre-plan verification through the producer snapshot
or during continuation. Use the accepted installed Python with -I -B; do not
install the recipe checkout into the runtime.

- GRAPHICS_TREE: exact PR57 41ca26de598959221f980008dedbaa26e5811663 (verify
  detached revision and clean tracked recipe/preparer contents before use).
- OCT_TREE: exact ff2d274b63e8ea631b1b538634d7e2adb6848309.
- CUSTODY_TREE: exact independently accepted successor revision of this PR.
- GEN, MANIFEST: actual selected compiler generation and its immutable
  manifest.json. Independently select the raw SHA256 M of that manifest.
  Work reported the selected generation
  `a3f08e68c6de42e8c401f1337e518ff65ff3f25751f2e19a36a3f5a8ad3d7092`,
  16,258,212 bytes, SHA256
  `ce81652e74e64eb669dab042a370ef7f306fc62adec891c4d150eb8d505c935c`.
  Verify these against the actual retained manifest; the bytes are not
  available in the source-side fixture. Do not recreate or substitute it.
- REF, SELECTED: distinct new independently prepared recipe directories;
  SELECTED must be the exact package_dir in the protected configuration.
- PREP_REPORT, SELECTED_PREP: independent and selected preparation reports.
- REPORT, PLAN_INPUT, ASSOCIATION: separate fresh evidence paths.

Inspect observed effective processors, not the number inferred from a recipe.
The current compiler Host is selected for two jobs; stop if the capacity
readback differs. Use the existing protected reapproval/selection procedure if
the selected package directory or original provenance pin needs to change.

```bash
set -euo pipefail
umask 022
PIN="$OCT_TREE/project/pins/2026-10-01/commit-pin.py"
PIN_SHA=64b3ad0d5b9e0ade2dc62f566d6aae67ea71e68225b2c6b3cc12ed225d8eb61e
CUSTODY="$CUSTODY_TREE/project/bootstrap/verify-recipe-custody.py"
test "$(git -C "$GRAPHICS_TREE" rev-parse HEAD)" = 41ca26de598959221f980008dedbaa26e5811663
test "$(git -C "$OCT_TREE" rev-parse HEAD)" = ff2d274b63e8ea631b1b538634d7e2adb6848309
test "$(sha256sum "$PIN" | cut -d' ' -f1)" = "$PIN_SHA"
test "$(sha256sum "$MANIFEST" | cut -d' ' -f1)" = "$M"
test "$(nproc)" = 2
prepare() {
  "$PY" -I -B "$GRAPHICS_TREE/project/bootstrap/prepare-graphical-recipes.py" \
    --project "$GRAPHICS_TREE/project" --predecessor-manifest "$MANIFEST" \
    --generation "$GEN" --monthly-pin "$PIN" --pin-sha256 "$PIN_SHA" \
    --destination "$1" --groups mesa --effective-processors 2 --jobs-limit 2
}
prepare "$REF" > "$PREP_REPORT"
prepare "$SELECTED" > "$SELECTED_PREP"
cmp "$PREP_REPORT" "$SELECTED_PREP"
TARGETS=(xtrans-final libX11-final libXext-final libXfixes-final libXxf86vm-final libdrm-final libxshmfence-final llvm-final mako-final pyyaml-final mesa-final)
```

The reference custodian must independently select raw SHA256 Q of PREP_REPORT
after reviewing the exact predecessor, 17 pinned source inputs, targets,
recipe fingerprints, inventory, literal commands and the two-job bound.
Confirm the new selector's `monthly_date=2026-10-01`,
`predecessor_manifest_sha256=M`, `predecessor_package_count=66` and
`successor_package_count=77`. The custody helper cross-checks these fields
against the independently selected manifest bytes, pin and exact closure.
If any differ, stop; the hosted fixture has different membership counts.
Do not derive Q from an untrusted replacement report or prepare REF from
SELECTED. The preparation revision in the custody report denotes the
independently verified checkout, not an attestation of Git by the helper.
Use separately selected raw SHA256 values R (REPORT), P (PLAN_INPUT), and A
(ASSOCIATION); do not reset them to match changed files after approval.

```bash
"$PY" -I -B "$CUSTODY" report --reference "$REF" --selected "$SELECTED" \
  --monthly-pin "$PIN" --workload mesa --capacity 2 --limit 2 \
  --preparation-report "$PREP_REPORT" --preparation-report-sha256 "$Q" \
  --predecessor-manifest "$MANIFEST" --predecessor-manifest-sha256 "$M" > "$REPORT"
# Independently select R following review of report (including literal argv/env).
"$PY" -I -B "$CUSTODY" verify --report "$REPORT" --report-sha256 "$R"
"$AUTHORITY_PYTHON" -I -B -m zog.host_deploy.compiler_adoption_authority \
  plan-shared "$GEN" "${TARGETS[@]}" --extend-compiler > "$PLAN_INPUT"
# Independently select P and review compiler lineage, generation and plan.
"$PY" -I -B "$CUSTODY" associate --report "$REPORT" --report-sha256 "$R" \
  --plan "$PLAN_INPUT" --plan-sha256 "$P" > "$ASSOCIATION"
# Independently select A and verify R/P/pipeline/targets/SELECTED association.
"$AUTHORITY_PYTHON" -I -B -m zog.host_deploy.compiler_adoption_authority \
  publish-plan "$PLAN_INPUT" --expected-plan-sha256 "$P"
# Complete the existing protected opening-grant procedure, using its exact
# published PROTECTED_PLAN path. Recheck capacity and maintain writer fence.
test "$(nproc)" = 2
"$PY" -I -B "$CUSTODY" submit --report "$REPORT" --report-sha256 "$R" \
  --plan "$PROTECTED_PLAN" --plan-sha256 "$P" \
  --association "$ASSOCIATION" --association-sha256 "$A"
"$AUTHORITY_PYTHON" -I -B -m zog.host_deploy.compiler_adoption_authority \
  build "$GEN" "${TARGETS[@]}" --plan "$PROTECTED_PLAN" --expected-plan-sha256 "$P" --extend-compiler
```

For continuation only (existing grant/authority renewal requirements still
apply), select the actual pipeline ID from the approved association:

```bash
test "$(nproc)" = 2
"$PY" -I -B "$CUSTODY" resume --report "$REPORT" --report-sha256 "$R" \
  --plan "$PROTECTED_PLAN" --plan-sha256 "$P" \
  --association "$ASSOCIATION" --association-sha256 "$A" --state "$STATE"
"$AUTHORITY_PYTHON" -I -B -m zog.host_deploy.compiler_adoption_authority \
  resume "$PIPELINE_ID" --extend-compiler
```

Any nonzero check stops before the corresponding operation. Resume verifies
the original retained pipeline package snapshot, not the potentially changed
selected directory. Keep the same additive/shared/development policy (no
automatic rootfs TAR). Successful native output must have all 66 inherited
package memberships plus the 11 new packages (77 total), actual LLVM/Mesa
libraries/tools and canonical new-local provenance; this procedure is not
native execution or useful renderer acceptance.

Historical Fonts and XCB use unchanged PR52 commands and their original
November 5a147e40f9a2bd5c155ef23a235b87a44b78d53801807ed846605a58104d2369
and October d3104eeddbbbe63fe3279c58ce9807f3b5250632ecdca4826abc028bcf923b36
pin files, respectively. Do not substitute the extended October Mesa pin
in the historical XCB custody procedure.

## Scoped regression

The new CI workflow installs the exact PR61 component wheel and runs the
actual graphical preparer against the exact October pin. It exercises
a disposable filesystem-only baseline with synthetic file bytes and 28
inherited package names, actual transfer/adoption, protected plan creation
and producer pipeline preparation (no execution). It compares independent
snapshots, refuses the valid one-job alternative (also when both directories
are substituted against the selected independent preparation report),
wrong manifest digest, missing or inconsistent new selector report fields
(even with reselected report digests), and wrong predecessor identity in the plan;
confirms unchanged fixture inventory and source pin identities; then
checks the retained producer snapshot, including refusal when both snapshot
and stored inventory are changed. Historical PR52 tests remain unchanged.
The native 66-package manifest and its exact snapshot fingerprints/inventory
must be independently selected by Work; the hosted fixture is not a
substitute for native selection or compilation.
