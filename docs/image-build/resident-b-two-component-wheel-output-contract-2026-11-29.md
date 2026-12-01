## Explicit BYTECODE removal (review correction)

The real `installer==1.0.1` defaults generated unrecorded `__pycache__` files in CI, even from otherwise valid source wheels. Both exact native `box-control-final` and `root-control-final` installation commands **now include `python3.12 -I -m installer --no-compile-bytecode --destdir`**. The source-stage verifier requires the flag. The exact installed-file observation rejects any subsequently added or unrecorded pyc; there is no whitelist of benign generated code. Host-install's future installed output reader must check the *entire* component namespace against both complete RECORD ownership maps and refuse .pyc imports, not merely compare declared source modules.

# Resident B #44 — explicit two-component installed wheel contract and source-only hold
Date: 2026-11-29

## Producer decision: use the wheels the 29-stage graph actually builds

The [host-install consumer review #6103885758](https://github.com/zog144/image-build/pull/36#pullrequestreview-6103885758) accepted the 78 Git source blobs and Python 3.12/3.15 separation but identified the false `zog==0.1.1.dev20261128` aggregate claim. `box-control-final` and `root-control-final` compile **two distinct original component-development wheels**, and publish **two distinct dist-info directories and script entrypoints**. No aggregate assembly stage exists in the unchanged 29-node source graph.

The corrected, selected contract is `project/host/resident-b-two-component-wheel-selection-v1.json`, referenced by the consolidated source selection as `separate_wheels`. It names these exact two unbuilt component artifacts:

| Artifact | Declared wheel | Installed dist-info | Original entrypoint |
|---|---|---|---|
| box-control | `box-control==0.1.0` | `box_control-0.1.0.dist-info` | `box-control = zog.box_control.cli:main` |
| root-control | `root-control==0.1.0` | `root_control-0.1.0.dist-info` | `root-control = zog.root_control.daemon:main` |

There are 52 box-control + 26 root-control original pinned source members with no overlap. Each installed wheel owns its **own** source bytes, metadata, rights and license notices, `WHEEL`, `entry_points.txt`, `RECORD`, and console script. It does not claim ownership of the other component, shared Python 3.12 interpreter, Host 3.15 tools, external site-packages or systemd unit. Those have distinct package owner/receipt requirements.

**The historical selected-but-unbuilt aggregate v3 and its predecessor v2 and nonresident v1 are retained unchanged as historical selections**. They must not be accepted as the new v4/two-component product. No installed aggregate or native wheel is produced by source CI; no `zog` wheel, aggregate `RECORD` or old component wheel receipt can substitute for the exact two component artifacts.

## Exact producer/consumer contract and source verification

`tools/verify_resident_b_two_component_wheels.py` requires exact source revisions box-control `b5903779e72ea852a125a268dcd35189339dc4ae`, root-control `4d1e3c0e18f9474f328d13fadb0688d8a63898a4`, original measured archive sources, and all 78 pinned source Git blob/mode hashes. The output observation schema `zog-resident-b-two-component-installed-observation-v1` reports separate `wheel_components` (each with RECORD SHA-256, count, dependency METADATA SHA-256, exact entrypoint) and `installed_member_owners` (unique full installed path → owning component).

The verifier enforces the following source-level negative gates before claiming **even an unsigned byte-coherent observation**: every `METADATA`, `WHEEL`, `entry_points.txt`, `RECORD`, licensing/notice member and launcher must appear **in its owning component RECORD** with correct hash/size; a malformed/doubled/foreign RECORD path fails; metadata Name/Version, wheel purelib tag and exact optional/base dependency metadata must match the reviewed upstream `pyproject.toml`. The root wheel depends on `box-control==0.1.0` and both depend on **`image-build==0.2.0.dev5`** and **`dbus-next==0.2.3`**. Their wheel build metadata also declares the test extra. Independent output receipts for image-build and dbus-next are **required in the production native closure but not included in these two component RECORDs**. No `pip` resolver event or inherited system site-packages grants those dependencies.

The executable launcher is exactly the pinned `installer==1.0.1` distlib wrapper with **`#!/usr/bin/python3.12` as the entire shebang interpreter token**, its component-specific import and `main()` invocation, and executable 0755 mode. A prefix match such as `#!/usr/bin/python3.12-other`, a comment-only wrapper, unreviewed code, changed entrypoint or rehashed wrong wrapper fails. All controller import files must be owned by exactly one RECORD and exactly match the selected Git blob/mode; unexpected shadow files, bytecode and `zog/__init__.py` namespace shadowing are refused, even if they are unrecorded. Dist-info ownership is likewise complete, with source-attested primary LICENSE and THIRD-PARTY-NOTICES SHA-256. Ordinary separate output manifests still own the component's non-wheel licence paths and root-control systemd unit; the unit remains disabled pending separate signer/STATE/service admission.

**Native evidence not supplied by this producer:** actual SHA-256 of either selected wheel file, accepted immutable generation, signer/Host/installation/STATE/APPLICATIONS identity, pinned installation slot/receipts, effective isolated import origins, Python 3.12 ELF loader/SONAME/DT_NEEDED/SSL/SQLite/hashlib closure, exact complete dependency wheel receipts, kernel-enforced rootfs mounts, root-owned package files or authorized root-control unit activation. Those remain **null/unaccepted**, not inferred from source or mutable checked-out wheel installs.

## Corrected configure and actual wheel CI

Both source recipe `configure` phases now derive the **resolved current working directory** using `pathlib.Path.cwd().resolve(strict=True)` and assert its exact selected original extracted archive/root ancestry before SHA-checking original `pyproject.toml`, `LICENSE`, notices, source metadata and build/backend version constraints. Previous `Path(".").name` was always empty and was a guaranteed native configure failure.

GitHub Actions `.github/workflows/resident-b-two-component-wheel-source.yml` checks out exactly both pinned upstream source revisions, tests synthetic fixtures and **builds genuine wheel archives from both selected original source trees** with pinned source tooling. It executes actual source configure scripts with only the runner interpreter/site-packages path substituted, not a production Zog interpreter. The runner's real `installer` produces runner-specific `#!/opt/hostedtoolcache/...` shebangs, which the strict consumer **must refuse**. CI keeps that rejection as a negative acceptance check and then generates an explicitly **non-native** output surrogate, changing the shebang/wrapper and rehashing its own local RECORD to prove the source contract; the surrogate **is not** an independently attested installed Zog wheel or a real native receipt. All original source bytes and native authority remain unchanged.

## Next owner — host-install Regular implementation 2

The image-build owner correction is B1/B3/B4. Host-install owns **B2**, a *new independent successor evidence reader* rather than modifying/reinterpreting the historical host-install PR25 `resident_b_evidence_handoff.py`. Read this exact output schema and the two separate wheel/RECORD/owner maps. Bind actual separately measured wheel hashes and dependency archives, imported code hashes, installed packages and exact effective launchers to the **same** canonical immutable generation and exact Host identity, installation ID, STATE and APPLICATIONS devices, selected slot, authorized signer and signed installer receipt. Refuse a missing/duplicate/foreign component RECORD, stale v1/v2/v3 aggregate, source-only map, wrong Python ABI, shadow imports, native library mismatch, unsigned receipt or incomplete graph closure; do not authorize service simply because the inert systemd unit is present.

A successful Regular/source CI run is **not** approval to build or install. Native Work acceptance remains conditioned on the corrected Boot A generation and installed stage receipts, original compiler Project/operation authority, separately authorized missing-stage builds, kernel-enforced read-only root, safe rollback/STATE continuity and independent privileged service/daemon verification. R5 and Fonts #63 cannot be replayed.
