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

## Native failed-pipeline boundary — HOLD

The corrected PR57 selection is new custody, not an amendment to the
already approved failed pipeline. Retain its original PR62
fc4de271ec0f583c2d5d3d157b57940bea082f48 and PR57
029feb3fc10d7c26f24f6031a22e7272f87574d7 snapshots, plan, report,
seven integrated packages, LLVM source/build tree and original receipts.
Do not change its selected recipe snapshot, rewrite checkpoints or run
the corrected install manually. Ordinary PR61 resume reads that exact
snapshot and refuses a terminal failed canonical package result.
A fresh pipeline is refused while the original is unfinished; explicit
release forfeits continuation and makes the abandoned workspace eligible
for reclamation. Neither route is a supported corrected-recipe recovery
preserving those integrations and compiled objects. No native execution,
release or cleanup is authorized by this source-only procedure. The fresh
preparation below may be performed in separate directories without changing
the active protected selection; submit/resume only after independent review
and an authorized supported continuation/retry procedure.

Corrected two-job inventory:
`f7892da2267f060d3fc1f8dd858fcb6a7cea2bdac687f6b55fe7a411b5bb8b38`.
LLVM resolved fingerprint:
`36e2117c5188f7c1c9374b87860d21b6aac2c568cb9a1a771ad4af8bf009dcf6`.
Original LLVM recipe fingerprint:
`13fb4dfad73ca3e6d4a3c18a9e63a9ab244554da7de95f1aa2e13118cd7f74bb`.
The ten other stages, 17 source inputs, October pin, LLVM configure/build
and capacity remain unchanged. Strict shared-linkage checks now execute
on the staged installation; pre-install still verifies ELF/SONAME/link.

## Prepare two independently selected snapshots

All paths below must be canonical absolute paths, under the existing Project
owner's exclusive custody; use fresh directories. Keep reports outside recipe
trees. No other writer from pre-plan verification through the producer snapshot
or during continuation. Use the accepted installed Python with -I -B; do not
install the recipe checkout into the runtime.

- GRAPHICS_TREE: exact PR57 c6fe8623a2e8f1dc42af9abc1bd849d35419d823 (verify
  detached revision and clean tracked recipe/preparer contents before use).
- OCT_TREE: exact ff2d274b63e8ea631b1b538634d7e2adb6848309.
- CUSTODY_TREE: exact independently accepted successor revision of this PR.
- GEN, MANIFEST: actual selected compiler generation and its immutable
  manifest.json. Independently select the raw SHA256 M of that manifest.
  Work reported the selected generation
  `a3f08e68c6de42e8c401f1337e518ff65ff3f25751f2e19a36a3f5a8ad3d7092`,
  16,258,212 bytes, SHA256
  `ce81652e74e64eb669dab042a370ef7f306fc62adec891c4d150eb8d505c935c`.
  The exact privately supplied bytes were verified offline, including manifest
  identity `b12800854b9d27644e224b88e6729a3374fd32bacd08392bb008c2218cac835f`
  and 66 actual members. Recheck the actual retained Work-side bytes under
  exclusive custody; no private manifest is committed to source or CI.
  Do not recreate or substitute it.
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
test "$(git -C "$GRAPHICS_TREE" rev-parse HEAD)" = c6fe8623a2e8f1dc42af9abc1bd849d35419d823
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
Confirm the report's complete 16-entry `inherited_dependencies` and
`inherited_dependency_suppliers` map. On the actual 66-package compiler,
the following five logical dependencies are supplied by `accepted-python-base`,
not additional standalone package memberships:

| Logical dependency | Actual inherited supplier |
|---|---|
| bison-native-environment | accepted-python-base |
| flex-final | accepted-python-base |
| python-final | accepted-python-base |
| expat-final | accepted-python-base |
| zlib-native-environment | accepted-python-base |

The other eleven inherited logical dependencies map to themselves (cmake-final,
libxcb-final, meson-final, ninja-final, pkgconf-final, python-installer-final,
python-markupsafe-final, python-packaging-final, python-setuptools-final,
python-wheel-final, xorgproto-final). The custody helper derives the expected
map from the selected manifest and independently checks matching supplier/root
output rows, symlink targets and executable tool modes for the five historical
capabilities. This is manifest evidence, not a claim of native execution.
The supplier map and logical dependencies are retained in REPORT. Do not
materialize aliases as package records or rebuild these inherited packages.
If any differ, stop; the hosted fixtures have different membership counts.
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
two disposable filesystem-only baselines with synthetic file bytes: 28
standalone inherited package names and 24 with the five historical dependencies
represented by accepted-python-base, actual transfer/adoption, protected plan creation
and producer pipeline preparation (no execution). It compares independent
snapshots, refuses the valid one-job alternative (also when both directories
are substituted against the selected independent preparation report),
wrong manifest digest, missing or inconsistent selector report fields and
supplier maps (even with reselected report digests), unowned/changed/dangling/
non-executable supplier paths, duplicate owner rows, missing standalone
dependency, and wrong predecessor identity in the plan;
compares old and corrected exact fixture inventories and source pin identities,
refuses re-labelling the old reference/report pair and substitution of the old
selected or retained recipe snapshot; then
checks the retained producer snapshot, including refusal when both snapshot
and stored inventory are changed. Historical PR52 tests remain unchanged.
The actual private 66-package manifest passed independent offline supplier
verification; the graphical reconciliation diagnostic matched the existing
11-stage fingerprints and inventory. Work still independently selects the
actual retained manifest and reference/selected snapshots; the hosted fixtures
are not a substitute for native authority, selection or compilation.
