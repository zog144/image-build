# Resident B successor — accepted Boot A compiler controller tuple (source-only)

## Source selection and independent archive measurement

This is a *stacked source successor* to the unchanged [image-build PR #24](https://github.com/zog144/image-build/pull/24) at `754dbce9612597cbf126fecc721a1bb696ffdb2c`. Keep PR #24's original compiler provenance selection and the ongoing [PR #34](https://github.com/zog144/image-build/pull/34) read-only historical provenance review separate. **No native compiler/build authorization, no historical request replay, no installed receipts or Host identity migration**.

The matched source pair is exactly:

- box-control `b5903779e72ea852a125a268dcd35189339dc4ae`, original GitHub tarball SHA-256 `19fe76c5620ecdae591a6a2e2ff9395d596cb940fe51c21df8ce95d6f248df51`, 52 `zog.box_control` source modules
- root-control `4d1e3c0e18f9474f328d13fadb0688d8a63898a4`, original GitHub tarball SHA-256 `94393da14a8608b21e7b18f56af90d1febaa46cbf3fc663c7446f73dcd8aab6f`, 26 `zog.root_control` source modules; its selected `build.py` Git blob is `fcc16b5334371c72fdcbd3da496e0899578b5185`

[Archive measurement CI #46197738963](https://github.com/zog144/image-build/actions/runs/46197738963) independently downloaded both exact GitHub original tarballs and rechecked their original `LICENSE`, `THIRD-PARTY-NOTICES.md`, and `pyproject.toml` member hashes. No redistribution approval or native compiler output is implied.

The selected aggregate is **`zog==0.1.1.dev20261128`**, with the complete source-only 78-module `project/host/resident-b-aggregate-installed-source-pins-v3.json`. Native aggregate wheel digest, installed generation and installer receipt remain null, `installed_accepted=false`. The predecessor `...-v2.json` (root `35fc1ea...`, `dev20261127`) and original `...-v1.json` (historical nonresident Certbot `dev20261117`) are retained unchanged. No earlier wheel or its RECORD is reinterpreted.

## Runtime and package boundaries

The controller package sources, `root-control-final` archive/license/build/integration recipes, source stage selector, installed-file/wheel RECORD verifier and consolidated selection are re-pinned to the exact pair. The build stage checks the original `root-control` archive member and isolated `/usr/bin/python3.12 -I` environment; it does not install or activate root-control in this source-only step. The source graph remains **29 stages** because build/runtime dependency edges are unchanged. Exact executable, C helper, root-owned daemon service, package notice and source/RECORD output requirements stay in place.

**Controller runtime:** `python-resident312-final`, CPython **3.12.16**, with source-bound `_ssl`, `_sqlite3`, `_hashlib` and compatible build tools. **Host tools:** `python-final`, CPython **3.15.0rc2**, with `host-install`, `host-identify`, `host-discover` and their cryptography dependencies. The split is enforced by `verify_resident_b_runtime_split.py`, with crossed ABI roots refused. The installed wheel `METADATA`, `entry_points.txt` and `RECORD` are required by source contracts but **not yet built or verified natively**.

The source tests exercise exact root/box upstream trees, the real root-control interrupted-forget recovery regression, original tarball/notice hashes, source stage and aggregate source + synthetic installed-RECORD verifier, and the Python split. This is not a real systemd 252 child test.

## Remaining gates

1. **Boot A Work:** independently attest image-build PR #30's corrected producer revision, exact installed root/box, authenticated kernel peer, systemd 252 child identity and memory enforcement, then authorize and publish a *distinct* Boot A generation with canonical package/EFI/inventory receipts.
2. **Resident B image-build Work:** independently authenticate original compiler Project/operation/Build Record only after build-record Regular accepts the corrected PR #34 trace and protected installed-source readback. Missing original operation remains null; a separately authorized successor is necessary if history cannot establish it.
3. **Resident B + host-install Work:** compare the 29 package stages against *actual* accepted installed output receipts (never a hypothetical package list); compile only a distinctly authorized missing set; validate Python 3.12/3.15 installed ABI, wheel/RECORD/ELF/shebangs and runtime unit requirements. Host-install then owns reboot, STATE/APPLICATIONS, retained Host identity, networking and Command Center-independent local operation.

No old R5, Fonts #63 or Oct 11 compiler request is replayed or assigned a new authority by this source candidate.
