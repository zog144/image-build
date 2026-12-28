# Portable compiler generation transfer v1 (draft)

This is a source-level transport contract, not an install, activation, adoption
or protected shared-opening authority. See issue #47 and draft PR48. The
existing Host-install export schema is unchanged.

## Metadata and stream

The producer holds the existing Image-build Project lock while exporting the
explicit generation ID from the canonical published generation directory. It
copies only the unchanged manifest bytes, canonical record closure and included
digest-named evidence to a new metadata directory outside the source Project.
The root TAR is a separate caller-provided binary stream, not a required
retained file. The caller must keep that stream separate from source state and
must deliver its transfer ID through an independently trusted channel after
the export completes. A partial stream or metadata staging directory is not
an accepted transfer.

* transfer.json: schema, kind, original Host/Project scope, architecture,
  generation ID, historical policy, raw and canonical manifest digests,
  canonical graph digest, graph root, root stream descriptor, archive inclusion
  policy, sorted artifact catalog, transfer ID.
* manifest.json: exact original generation manifest bytes.
* records.json: exact canonical representation of the reachable Build Record
  bundle. No unrelated records or dangling graph edges; declared historical
  gaps remain.
* artifacts/: only included content-addressed regular files.

The ID is the existing Image-build canonical JSON identity of transfer.json
without transfer_id. The root descriptor binds format, stream size and SHA256,
original inventory identity, source numeric owner and root mode/time.
Only full, development and development-final-sha256 historical policies
are understood. The root writer checks any original captured SHA256 inline.
A transport checksum is not an original production verification execution.

## Artifact coverage

For the transfer only, use the existing role-aware development exemption
calculation, regardless of the original production policy. Every digest with
at least one mandatory reference is required; archive-only references are
omitted by default or all included by explicit option. Omitted-unavailable is
a transfer availability statement, not a claim of verified external storage
or a Build Record schema change. The canonical Build Record report continues
to say not-provided for each omitted digest and not-verified for authenticity.
Preserve the original records and gaps, including archive identities. No fake
archive or placeholder. Historical full-policy verification is not re-run by
metadata inspection, and full consumption cannot silently bypass the existing
full-policy checks. Approval of external/unavailable archive semantics for
adopted ancestry is a separate Build Record review gate.

## Source APIs and restrictions

portable_generation.export(builder, generation, directory, root_stream,
source_owner=..., include_archives=False) verifies canonical origin scope,
assembly and installed package bindings, mandatory artifacts and root stream.
inspect(directory, expected_id=..., expected_source=..., architecture=...)
checks envelope, original manifest and graph, artifact catalog and bytes,
but not root stream bytes. receive(directory, root_stream, destination,
expected_id=..., expected_source=..., architecture=..., destination_owner=...)
adds verified extraction into a new private unpublished root only. Returned
adoption remains not-adopted. These APIs require trusted local owner-controlled
source and staging paths, not concurrent hostile local writers. A single-origin export retains format v1. The v2 descendant format below retains
explicit historical and local predecessor roots; arbitrary foreign ancestry
and second-hop adoption remain refused.

The root codec uses explicit single-owner mapping, refuses hard links, xattrs,
set-id bits, special types and known live/credential paths. No generic TAR
extractall, no following symbolic link parents, no live controller state files,
no source active pointer. Actual Fonts filesystem compatibility and complete
state exclusion require review; no claim that arbitrary file bytes are
credential-free. Scope/architecture are independently selected arguments;
destination architecture must be obtained from actual destination configuration,
not the artifact alone. The source owner and destination owner are explicit
numeric selections, not derived or assigned by the transport.

## Destination publication and recovery (implemented, adoption held)

portable_import.import_generation(builder, directory, root_stream,
expected_id=..., expected_source=..., destination_owner=...) checks the
destination machine architecture, canonical STATE and explicitly configured
local provenance scope. It uses the existing Image-build lock and generation
capacity limit. Source and destination scopes must differ. The operation is
bound to state/image-build/imports/<generation>/intent.json and retains the
exact transfer.json. A private candidate named <generation> is created in
that journal directory, not in the ordinary producer publication directory.
No collision with a prior generation or ordinary build candidate is accepted.

Receive the root into the candidate, retain original manifest bytes, publish
included immutable evidence via the existing provenance artifact and record
stores, and reopen the canonical graph. The candidate contains only root/,
manifest.json and import-receipt.json. The receipt binds the original
generation, source scope, independently authorized transfer ID, historical
policy, manifest/graph/catalog identities, local Host/Project, canonical STATE
path and inode, explicit numeric owner, local architecture and candidate/root
inodes. The receipt records transfer-verified, not-adopted. The full local
installation/STATE mount/peer authority is deliberately not asserted by this
custody receipt; those are separate adoption and controller-grant inputs.

Only after root, evidence and manifest durability is the exact receipt
checkpointed as imports/<generation>/verified.json. The normal atomic
generation-publication rename moves the candidate into generations/<generation>.
The journal remains and no active pointer is changed. The generation is
inspectable, but ImageBuild selection and activation refuse its receipt or
journal until adoption exists, even with an unconfigured provenance owner.
This is not a controller authority mechanism.

recover_import(builder, generation, expected_id=..., destination_owner=...)
requires the same destination binding and transfer identity, reopens the exact
immutable graph/evidence, checks generation and root inode and original manifest
bytes and re-establishes publication durability. It reconciles either a
verified candidate or a published target, not both. No root stream is replayed
and no root content hashes are repeated in recovery; ordinary metadata
inventory validation still occurs. Explicit recovery checks included evidence
bytes; this is not the subsequent development compilation path.

An incomplete, unverified candidate must be explicitly retired before the
same exact import can be retried. retire_import(builder, generation,
expected_id=..., destination_owner=...) binds retirement to its staging inode,
renames it into a private retired location, then discards only that tree.
Durable retirement history remains; interrupted retirement can be reconciled.
Published or verified imports cannot be retired by this incomplete-staging
operation. Immutable provenance objects already published during a failed
import are retained, never deleted by retirement. A conflicting or redirected
journal, receipt, target or candidate is refused rather than repaired by
guessing. Any orphan initial metadata scratch directory before intent rename
has no accepted receipt or root; automated orphan collection is not provided.
Candidate directory remains private (0700); destination peer traversal and
mount/installation bindings must be reviewed before adoption.

## Explicit adoption receipt and lineage verifier (review candidate)

portable_adoption.inspect_adoption(builder, generation, expected_transfer_id=...,
destination_owner=..., controller_peer=..., installation=...) reobserves the
verified import and produces a selection subject, not an approval. The
installation descriptor contains identity, canonical evidence_path and
evidence_sha256; its JSON readback must identify the selected destination
host_id and installation_id. This is an input from the independent installed
identity verifier, not an installation attestation produced by Image-build.
The production Host-install readback/approval distribution procedure still
requires independent review. No trust is conferred by arbitrary evidence bytes.

The subject freezes the import receipt and transfer identity, original
manifest and graph, historical root and exact record IDs, omitted artifact
occurrences (record ID + occurrence index + digest), destination scope and
explicit numeric owner/peer, selected installation evidence, Project/STATE/
generation/root backing (kernel mount ID, inode, mountinfo, boot ID). Checks
mode-bit access for the selected peer and refuses nested generation mounts;
no ACL inference, account assignment or permission change. Only ordinary image
or promoted stage-2 toolchain and explicit development consumption are admitted
to this review path; diagnostic/seed images and full consumption refuse.

The independent destination authority selects the exact observed subject in
a schema-1 portable-generation-adoption-approval-v1 document with authority
reference. Its canonical approval ID must be conveyed independently; a hash
alone is not authentication. adopt(..., approval=..., expected_approval_id=...)
reobserves the subject under the Project lock and persists adoption.json in
the local import journal. Exact repeat is idempotent; conflicting approval
refuses. Status is accepted-custody-for-compiler-review, not execution
authority. No mutation of the original generation or its import receipt.

verify_lineage(builder, local_roots, adopted_generation=...,
expected_approval_id=...) reopens that exact approval and receipt, reobserves
backing, original graph and manifest, and combines the exact original root
with strictly local ordinary attempt/generation roots. The existing local
Provenance.verify_scope is unchanged. Any mandatory artifact occurrence in
the combined graph wins over all omissions; any occurrence reached from the
local roots requires normal local availability, even when the record is shared
with the historical graph. This first implementation is deliberately
conservative: local typed dependency graphs containing foreign attempts are
not admitted. Previously included bytes cannot be newly classified omitted.
Ordinary artifact role precedence is unchanged. No root content hashing is
added to this verifier; mandatory provenance bytes are verified, historical
archive-only availability reported separately. Explicit full consumption
remains unsupported by this adoption path.

## Ordinary compiler integration (source review candidate)

The ImageBuild constructor accepts an explicit compiler_adoption selection
with exactly generation and approval_id. The expected approval identity is
independently selected, not inferred from adoption.json. Canonical provenance and explicit development policy are required. Default
builders refuse imported and lineage-bearing descendant generations. The
remote submission/continuation/retry lane remains closed for adopted compilers;
shared plans use the producer-only envelope described below. No controller
wire or grant changes.

Ordinary image pipeline preparation freezes the exact adoption selection in
policy and compiler_lineage in the durable intent. Continuation revalidates
the actual selection and exact lineage, including the completed-pipeline
shortcut. Package inputs and assembly owner inputs include compiler_lineage;
the immutable compiler-adoption.json provenance material captures the same
receipt and binding. New package attempts and assembly remain strictly local;
foreign retry is refused, and cross-attempt cache reuse is disabled for this
initial adopted-compiler lane. Retained package preparation checks its exact
local producing attempt and adoption material before continuation.

The initial lineage binding identifies the exact admitted historical root,
original manifest hash, approval/receipt and an initially empty list of local
predecessor roots. Each new destination generation freezes the existing
predecessor list in its immutable inputs. Selecting a descendant validates the
ordinary local generation pointer/inventory/package graph, reopens the
combined historical + local roots, and checks the ordered local assembly
predecessor chain and exact receipt materials of each installed output.
Only an active bound pipeline may verify its unpublished descendant candidate;
the candidate cannot be used as a compiler input. The explicit inspection API
portable_adoption.inspect_compiler_lineage(builder, generation) returns the
complete admitted multi-root report, rather than claiming a local-only
Build Record bundle includes the historical predecessor edges.

Direct activation of the imported generation is still refused; ordinary
successful local descendant publication/activation retains the normal
Image-build behaviour. The original imported generation and its receipt
retain their exact metadata and accepted inode anchors while descendants
depend on their local backing. Physical contents may be explicitly retired
after a verified full additive successor exists (see storage retirement below). Same-custody reboot reapproval is explicit and separately authorized.

Hosted fixture copies a real GCC driver into the source ordinary image,
transfers it and executes that driver from the destination's prepared
compiler root to generate an ELF object. Host cc1/assembler and a synthetic
execution callback are explicit fixture dependencies, not a native controller
or self-hosting proof. Ordinary local generation and descendant compile,
receipt/material lineage, recovery and refusal tests run against the pinned
companion revisions. Existing development compilation does not rehash the
imported root on selection; metadata walks and mandatory evidence checks
remain.

## Shared compilation integration

plan-shared for an adopted compiler returns a producer-only schema-1 envelope:
nonce, compiler_lineage and opening. The existing wire operation is the
opening member only. Its pipeline and attempt identities are deterministically
derived from the nonce, exact approved lineage, compiler identity, policy and
ordered package graph. Root ID retains the existing derivation. This binds the
same protected grant wire to only one approved lineage. The independent
controller authority must still approve the exact opening request and selected
local backing using the existing protocol. Planning itself sends no RPC and
grants nothing.

A shared adopted build requires the complete prospective envelope, not just
its wire opening. The pipeline freezes both the envelope and unchanged wire;
continuation verifies the exact envelope and policy before dispatch, including
the completed-pipeline shortcut. SharedCompilation validates the retained
opening before importing or continuing the protected root. No controller
source, protocol, grant or capability changes. The hosted fixture models one
protected compiler import and executes the transferred GCC driver; this is
not native protected execution evidence.

## Mixed-lineage transfer v2 (custody only on the next Host)

A descendant of a v1 adoption exports the original selected manifest bytes,
selected root stream, canonical multi-root bundle and required immutable
artifacts. The schema-2 image-build-generation-transfer-v2 envelope adds
lineage_roots in exact order: local predecessor generation roots, selected
local generation root, original adopted historical root. It does not carry
old physical predecessor root copies. Inspect walks the local predecessor
chain using the canonical toolchain-manifest and compiler-adoption materials,
checks every root's original scope, package and assembly evidence, original
adopted exact record set/graph digest, and required-reference precedence across
the full bundle. Historical receipt evidence is not current authority.
A v2 import retains the entire closure and explicit root set in the local
intent and custody receipt; recovery reopens the complete graph. A new
destination cannot adopt v2 yet: multi-origin adoption and reapproval rules
require independent review. Do not infer local authority from historical
receipt material. Existing v1 envelopes and receipts retain their original
format.

## Retention contract and destructive ownership

Published compiler generations live in STATE/image-build/generations. They
are not Box-control application rootfs generations (STATE/rootfs/generations
with the .box-control-rootfs.json marker). On the reviewed source tuple,
Image-build owns compiler publication, selection and custody but provides no
supported published-generation deletion operation. Capacity refusal is a
hold, not an instruction to call the unrelated application reclaimer. No
general-purpose compiler reclaimer is added for portability.

Destructive-path audit (selected source revisions):
* Image-build engine publication and direct-publication recovery operate on
  STATE/image-build/publication, not the published generations directory.
  Activation only replaces the selection pointer. Completed and explicitly
  released abandoned-workspace cleanup remove disposable attempt trees
  and unpublished composition roots, retaining outputs/evidence as defined
  by their existing contracts. Pipeline release retires controller resources,
  not the selected compiler. The staging deletion helper and package/work
  cleanup now explicitly refuse published compiler paths, including
  redirected aliases. Completed cleanup also checks the selected STATE
  mount boundary under the Image-build lock.
* Image-build portable_import.retire_import may retire only exact unverified
  private import staging, never a verified/published generation. Its
  journal and immutable evidence remain. No verified-import retirement.
* Box-control Project.rootfs_dir and Reconciler's GenerationStore target
  STATE/rootfs; application software and storage deletion are separate
  stores. Compiler images.py resolves published compiler roots read-only.
  BuildJobs and SharedBuilds resource operations/pruning concern registered
  controller copies, jobs and receipts, not compiler-generation deletion.
* Root-control BuildStore release/forget remove protected build resource
  copies/metadata; SharedStore._release removes its own protected root
  and delta after its authoritative cleanup checks. SharedStore._open
  reads the exact compiler selection into a separate protected store.
  These operations must never be used to retire the original compiler.
* Reviewed Host-deploy compiler RPC, gateway execution/dispatch, lanes,
  workspace and graphics-chain paths, Host-install compiler runtime,
  rollback, initialization, layout/migration and STATE initialization
  paths, and Station-access compiler RPC/inventory paths provide no
  compiler generation reclamation operation. Full Host or STATE disposal
  is not per-generation reclamation and remains outside this assignment.

The former PR48 retain-all-published-roots policy is superseded. The staging
API still refuses published-generation paths. Independently stored canonical
records, artifacts, manifests and pipeline metadata remain unchanged.

### Explicit physical storage retirement

Use the existing owner-authorized Project/runtime/grant writer fence. Stop
submission and exclude independent privileged/runtime writers, including
unconsumed protected opening grants that reference a deletion candidate.
Release any actual live jobs, shared roots, mounts or runtime resources
through their existing lifecycle before retrying. No historical attempt
receipt, log or retrospective provenance is required for inactive attempts.
The operations take Image-build then Box-control locks, inspect current
controller custody and refuse mounts, redirected targets and active resources.
Use the actual controller config for a controller-backed Project.

```sh
python -B -m zog.image_build --package-dir "$PACKAGE" --state-dir "$STATE" \
  --controller-config "$CONTROLLER" generation-retention --keep 2
python -B -m zog.image_build --package-dir "$PACKAGE" --state-dir "$STATE" \
  --controller-config "$CONTROLLER" generation-retention --keep 2 --apply
python -B -m zog.image_build --package-dir "$PACKAGE" --state-dir "$STATE" \
  --controller-config "$CONTROLLER" generation-retire "$GENERATION" --published --apply
python -B -m zog.image_build.cleanup --state-dir "$STATE" \
  --controller-config "$CONTROLLER" --delete-attempts
python -B -m zog.image_build.cleanup --state-dir "$STATE" \
  --controller-config "$CONTROLLER" --delete-attempts --apply
```

Without --apply the new storage operations report the selected targets.
Pruning keeps the latest N physical roots (manifest publication timestamp,
identity tie-break), plus selected or unfinished inputs and import custody
that cannot yet be retired. Explicit retirement refuses protected roots.
Local generation directories retain their original manifest; root contents
are removed. For an approved imported generation with a verified surviving
additive successor, retire all root contents but retain its actual empty root
directory inode as a same-custody backing anchor. The local root-retired.json
disposition binds the exact original import receipt; it is **not** a new
Build Record, approval or fabricated release. Neither a retired local root
nor a retired imported anchor is selectable or exportable. Reapproval of an
existing descendant verifies original receipt/manifest/anchor and ordinary
canonical local lineage; it does not pretend the old physical bytes still
exist. Automatic pruning protects pending verified but unadopted import custody;
explicit published retirement can discard that inactive root without adopting it.

The explicit whole-attempt deletion removes entire inactive directories
(successful, failed, incomplete or unowned). It also disposes exact
attempt-owned unpublished direct staging. A nonterminal owning pipeline is
marked released only after current controller quiescence, to prevent
continuation against deleted files; no privileged release receipt is minted.
Terminal pipeline metadata and independently stored Build Records remain.
Completed output replay requires a surviving output filesystem; previously
deleted attempt directories and predecessor roots are not required for a
surviving descendant. Ordinary automatic recovery cleanup retains its
existing proof requirements for workspaces not explicitly deleted. Storage
retirement does not prune package-artifacts, source caches or Build Records.

Review scope: Image-build PR48 (base PR45 9a01131ef5fa9985386ce96e44bc99af451d91a7);
Box-control de44fc95945bb957bc3799f784bdf36679b16117; Root-control
6d75a571bb3cc87d4d7fb026ee7405966f122032; reviewed Host-deploy
09bd7c939a3598c06e1ea6d29718c6c1aae29dae, Host-install
73ea45cdd97786c1c1a6d42cc6dcac627a919397, Station-access
147dd83719d4931851fb6763220eac9d4a570756. This is a supported-interface
audit, not a proof against arbitrary administrator commands or unreviewed
branches. Independent Box-control review: issue #47 comment 7711700202.
No live deletion or Host access.

## CLI (source review candidate)

Use python -m zog.image_build with explicit --package-dir and --state-dir.
Supply --provenance-config with the selected local Provenance configuration
(schema 2, canonical generation contract). For adoption/selection/build
choose --integrity-policy development; --compiler-adoption supplies a
separately authorized JSON configuration containing exactly generation and
approval_id. It must come from the independent owner authority, never the
incoming transfer or a caller reading the journal and approving itself.
Controller execution still needs the separately selected --controller-config.

Commands (use --help for exact argument syntax):
* generation-export GENERATION METADATA ROOT_STREAM --source-owner UID:GID
  [--include-archives]
* generation-inspect METADATA --expected-transfer-id ID --source-host HOST
  --source-project PROJECT --architecture ARCH
* generation-import METADATA ROOT_STREAM --expected-transfer-id ID
  --source-host HOST --source-project PROJECT --destination-owner UID:GID
* generation-recover / generation-retire GENERATION --expected-transfer-id ID
  --destination-owner UID:GID
* generation-adoption-inspect GENERATION --expected-transfer-id ID
  --destination-owner UID:GID --controller-peer UID:GID
  --installation-evidence DESCRIPTOR_JSON
* generation-adopt GENERATION --approval APPROVAL_JSON --expected-approval-id ID
* generation-select GENERATION (verification only, no activation)
* generation-lineage GENERATION (explicit approved multi-root report)
* generation-retention (protection inventory); --keep N [--apply] prunes physical roots
* generation-retire GENERATION --published [--apply] retires one physical root
* plan-shared GENERATION_PATH TARGETS and build GENERATION_PATH TARGETS
  --shared-open-plan PLAN_JSON use the adopted plan envelope in shared mode.

ROOT_STREAM may be a new binary file outside the source Project or '-' for
stdout on export/stdin on import. Export metadata and independent expected
identity must be available before import starts; if transferring a stream
before its final descriptor is available, the transport needs its own bounded
spool. The CLI does not retain an automatic extra TAR. JSON export report
goes to stderr when stdout carries the binary stream. Explicit source and
destination UID:GID and controller peer selections are never inferred or
assigned.

## Production integration candidate: current authority and reapproval

Host-install issues #74/#75 and Host-deploy issue #70 specify independent
installation evidence and protected approval publication. This is a proposed
producer consumption contract, not a live collector, verifier, launcher or
authorization. Native use remains HOLD until these companions review the
exact implementation, produce the real protected evidence and establish
freshness and the complete writer fence. A root-owned JSON file alone
does not establish the actual active installation.

### Protected current selection

portable_authority.CurrentSelection accepts the single canonical current.json
selected independently by the reviewed launcher (no latest-directory discovery,
no copied historical selector and no fallback to the import journal). Host-install
and Host-deploy must agree the root-owned location and reader group; the path is
not inferred by Image-build. The schema-1 kind
zog-compiler-adoption-current-v1 object contains exactly:

* phase: pending or current; boot_id; canonical state_path and package_dir;
* selection: {generation,approval_id} as in the existing adoption configuration;
* approval, provenance_config, controller_config: each {path,sha256}, where
  path is a canonical protected absolute file and sha256 is the bare raw-byte
  lowercase SHA256 (the approval_id separately binds canonical approval JSON);
* installation: existing {identity,evidence_path,evidence_sha256} descriptor.

The selected file and each referenced file have root-owned non-group/other
writable ancestry, no symlink, bounded regular single-link leaf, descriptor
readback and unchanged named inode during read. Recheck selector, config,
approval, summary and actual boot before adoption/reapproval or admitted use.
Compare exact provenance scope, controller Project, actual numeric producer
UID:GID, selected owner/peer, backing and summary purpose. The summary uses
Host-install #74 proposed schema and seven report references. The producer
binds the small summary, not all detailed runtime report bytes per compilation.
Host-deploy independently verifies all report evidence, actual selected
runtime/service/installation/peer and mount state, and invalidates selection
before changes under the external fence. Root custody/mount namespace and
exact current selector path must be verified by that launcher. The producer
does NOT prove live freshness if an administrator replaces runtime bytes
without invalidating the selector. No security boundary against arbitrary
privileged callers or malicious Project-owner Python execution is asserted.

For an actual deployment use --protected-adoption-selection CURRENT_JSON with
explicit --provenance-config and --controller-config matching the protected
paths. Never combine it with --compiler-adoption. The legacy plain
--compiler-adoption source-review config does not authorize CLI build,
plan-shared or resume. Pending permits only explicit generation-adopt or
generation-reapprove; current is required for protected admission. The
producer never publishes, promotes or chooses a protected current selector.
A separate controller grant authorizes only the exact opening member. Remote
adoption, direct imported activation and second-hop adoption stay disabled.

### Explicit stale-approval recovery

Old approval refuses on changed boot/mount evidence, installation evidence or
physical backing. Same-custody reapproval is a separate operation:

1. Withdraw stale current selection; independently reconcile all controller
   jobs/roots/grants and prove writer exclusion. No automatic service action
   or regrant. Reconcile/explicitly release unfinished work through supported
   recovery with its retained identity. Missing evidence is HOLD.
2. Confirm original verified import and exact original physical custody,
   including original STATE/device/inodes, source/manifest/graph, owner/peer
   and canonical path. No pending publication or unresolved pipeline/attempt
   may remain. Exact completed adopted pipelines with canonical output and
   release evidence may remain, alongside released attempts. Independently
   reconcile actual controller state under the writer fence. Changed underlying
   device/inodes, source, filesystem/mount root, scope/path or owner/peer
   require separate custody review, not reapproval.
3. Obtain fresh independently verified installed identity and summary;
   generation-adoption-inspect with the original transfer ID and exact
   current evidence. Only boot/mount IDs and independently verified
   installation descriptor may differ. No unchanged observation reapproval.
4. Independent authority selects the new exact subject. Schema-1 approval
   kind portable-generation-adoption-reapproval-v1 has subject, authority,
   predecessor_approval_id and predecessor_receipt (canonical bare SHA256 of
   the exact predecessor receipt), in addition to schema/kind. Convey expected
   canonical approval ID independently. Publish protected pending selector.
5. Run generation-reapprove GENERATION --approval APPROVAL_JSON
   --expected-approval-id APPROVED_ID with matching protected pending config.
   Producer appends immutable receipt under imports/GENERATION/reapprovals/
   PREDECESSOR_APPROVAL_ID.json, exclusive link from fsynced staging, durable
   directory barriers. adoption.json, original import journal, canonical
   graph and manifest unchanged. Retry same exact successor reconciles lost
   publication response; no fork or overwrite. Staging scratch is not
   authority. The previous approval is refused for future selection.
6. Independent custodian verifies receipt bytes and publishes protected
   current selector LAST, under the fence. A pending selector, missing
   receipt, wrong phase, changed snapshot or stale boot refuses. Create fresh
   prospective plan and separate grant. No reuse of old opening/grant.

No automatic reapproval. Existing descendants retain their original producing
approval and canonical receipt materials. Local selection checks their exact
ordered historical receipts against the immutable same-custody chain; current
permission must independently select its tip. New local work captures the new
receipt and predecessor, without changing old manifests or provenance. Old
pipeline execution is not reauthorized. This successor does not extend the
transfer format to mixed-approval-epoch re-export.

### Operator sequence for initial single-origin Fonts migration

This is an operator sequence template, not a live authorization. Use actual
owner-selected canonical paths and numeric IDs; the Project owner and peer
are separate selections. The selected compiler must be a verified ordinary
image/promoted compiler, not a diagnostic seed. Work must use the reviewed
installed aggregate runtime; the component-development wheel smoke test is
not installed native attestation. Keep existing Host, 20 GiB disposable
acceptance first; expansion to 200 GiB and actual Fonts transfer are later
owner-authorized operations. Physical retention is a separate explicit operation.

Use python -m zog.image_build with explicit --package-dir PACKAGE,
--state-dir STATE, --provenance-config PROVENANCE_JSON, and
--integrity-policy development. Add --compilation-environment shared for
prospective plan/build. For protected current/pending operations supply
--controller-config CONTROLLER_JSON and
--protected-adoption-selection CURRENT_JSON (the selected current file).
Paths and IDs are independently selected, not calculated from incoming
metadata as authorization.

* Source under the Project lock: generation-export SOURCE_GEN METADATA
  ROOT_STREAM --source-owner SOURCE_UID:GID. Deliver transfer_id through
  independent authenticated channel; only one selected root stream and
  mandatory evidence. Do not automatically retain another TAR.
* Destination: generation-inspect METADATA --expected-transfer-id TRANSFER_ID
  --source-host SOURCE_HOST --source-project SOURCE_PROJECT --architecture
  DEST_ARCH. Check original policy, generation and closure and unavailable
  archive roles. generation-import METADATA ROOT_STREAM
  --expected-transfer-id TRANSFER_ID --source-host SOURCE_HOST
  --source-project SOURCE_PROJECT --destination-owner DEST_UID:GID.
  Do not select/activate. generation-recover SOURCE_GEN
  --expected-transfer-id TRANSFER_ID --destination-owner DEST_UID:GID for
  verified interrupted publication. Only exact unverified staging may
  generation-retire in incomplete-import mode. Published physical contents
  use the separate --published mode and retention safeguards above.
* Independently authenticated installation/readback and actual peer/mount
  evidence must pass. generation-adoption-inspect SOURCE_GEN
  --expected-transfer-id TRANSFER_ID --destination-owner DEST_UID:GID
  --controller-peer PEER_UID:GID --installation-evidence DESCRIPTOR_JSON.
  Owner compares exact subject and supplies approval and expected ID through
  protected publication. Pending selector, then generation-adopt SOURCE_GEN
  --approval APPROVAL_JSON --expected-approval-id APPROVAL_ID. Read receipt
  back; independent custodian publishes current selector last.
* With protected current configuration: generation-select SOURCE_GEN,
  generation-lineage SOURCE_GEN, generation-retention. Verify exact local
  compiler root and original graph; selection is read-only, not activation.
* plan-shared CANONICAL_GENERATION_DIRECTORY TARGETS...; retain complete
  producer plan. Independent Root-control authority checks exact opening
  member, actual destination backing/peer and protected grant; no grant
  inferred from receipt. Keep capability off until separate native approval.
* build CANONICAL_GENERATION_DIRECTORY TARGETS...
  --shared-open-plan PLAN_JSON under the same selected config and fence.
  Use resume PIPELINE_ID only with its unchanged approval, policy, plan and
  exact retained output/attempt. Completed readback must bind the actual
  destination pipeline and assembly, not another valid generation. For
  adopted output identity, adopted_pipeline is the exact producing pipeline;
  no cross-pipeline output reuse. Ordinary successful descendant publication
  may activate; imported compiler activation remains refused.
* Native acceptance: actual installed runtime bytes/RECORD/ELF/manager/socket,
  peer UID:GID and exact grant; original manifest/graph readback, no copied
  live controller/credential state, one protected compiler import, zero
  development root content hashing (metadata walks measured separately),
  real small package build and destination-owned generation provenance,
  refusal of wrong/stale approval/grant, interruption/recovery and normal
  cleanup. Verify 20 GiB disposable capacity or HOLD; no eviction. Only after
  reviewed disposable acceptance consider permanent 200 GiB migration.

### Remaining production gates

Current protected-selector consumer is a source review candidate. Host-install
must deliver actual supported collector and compatible aggregate installation
selection; Host-deploy must deliver protected current-selector publication,
freshness and operator launcher/fence; controller owners and Build Record must
review the exact successor, including supersession and completed result binding.
The installed component-wheel fixture is not a complete selected installation
candidate or native acceptance. The exact installed tuple and native execution
require independent disposition and owner authorization. Keep multi-origin
adoption, remote adoption, general artifact GC and direct imported activation
off. No live Host operations or changes to the accepted PR45 tuple.

### Stabilization boundary: return to XCB

Keep the accepted PR45 and PR48 revisions frozen. The stabilization successor
adds only local settled-descendant reapproval, exact package recovery binding,
identified preparation/alias recovery and early adopted capacity refusal. It
reuses adoption observations only within a Project-lock operation and rechecks
current authority, backing and installation evidence. Keep every published root
and verified import. No extra portability features or eviction.

Use the existing XCB profile `project/bootstrap/graphics-xcb.py`. Its October
monthly catalogue is independently pinned at image-build
`1f07e83dbd80dacb9bed0d6494c697375f0e26cd`,
`project/pins/2026-10-01/commit-pin.py`, raw SHA256
`d3104eeddbbbe63fe3279c58ce9807f3b5250632ecdca4826abc028bcf923b36`.
Do not manufacture a pin from the current recipes. A single xcb-proto-final
build is useful but produces only the requested package composition. A libxcb
build also requires Check, libevdev, Python libevdev, xorgproto, libXau,
libXdmcp and xcb-proto in dependency order. A compiler successor must explicitly
retain the actual required compiler base membership and provenance; the ordinary
image build does not implicitly accumulate the compiler input root. The existing
native refresh route needs exact accepted individual package outputs; these are
not automatically available from a selected-root-only transfer. Until exact base
membership and an existing supported composition path are verified, use no
standalone XCB generation as a compiler. No live action authorized here.

For installed admission, prefer the existing administrator-selected protected
selector and installed CLI, actual kernel peer, explicit grant and writer fence.
A proposed additional publisher/verifier bridge is not an end in itself; the
companion owners must establish whether it is needed or can be removed without
weakening those checks. Independently selected owner and peer are not derived or
substituted. No enabled installed tuple has yet been demonstrated by the
component fixture; retain HOLD until that narrow route and real composition are
accepted.

## Owner-trusted filesystem-only compiler baseline (PR56)

This is a distinct, explicitly selected local admission route for a completed
PR54/55 receive. Do **not** run another export, transfer, receive, or historical
record import. Preserve the retained original manifest and transfer descriptor.
Historical production is unverified; package membership is descriptive, not
a statement that those package results were reproduced or verified.

Use the destination Project owner (not a different worker), exclusive local
writer custody, and the independently selected exact source scope, generation,
transfer ID and installed/runtime evidence. Paths below are operator variables.
The already received private staging must be on the same filesystem as STATE.
Do not manually rename the root, edit its manifest, or activate it.

```sh
# Run as the explicitly selected Project owner; ordinary development config.
python -m zog.image_build --package-dir "$RECIPES" --state-dir "$STATE" \
  --provenance-config "$PROVENANCE" --integrity-policy development \
  generation-stage-filesystem-baseline "$RECEIVED_STAGING" \
  --expected-transfer-id "$TRANSFER_ID" --source-host "$SOURCE_HOST" \
  --source-project "$SOURCE_PROJECT" --destination-owner "$OWNER_UID_GID"

# After a lost response to a custody move, use the exact retained generation.
python -m zog.image_build --package-dir "$RECIPES" --state-dir "$STATE" \
  --provenance-config "$PROVENANCE" --integrity-policy development \
  generation-recover "$SOURCE_GENERATION" --expected-transfer-id "$TRANSFER_ID" \
  --destination-owner "$OWNER_UID_GID"

python -m zog.image_build --package-dir "$RECIPES" --state-dir "$STATE" \
  --provenance-config "$PROVENANCE" --integrity-policy development \
  generation-adoption-inspect "$SOURCE_GENERATION" \
  --expected-transfer-id "$TRANSFER_ID" --destination-owner "$OWNER_UID_GID" \
  --controller-peer "$PEER_UID_GID" --installation-evidence "$INSTALLATION_DESCRIPTOR"
```

The stage operation verifies the original manifest, root inventory and the
exact existing PAX stream digest against the actual received filesystem in
one readback without writing another archive. Destination-assigned SELinux
labels are permitted only in this readback; arbitrary xattrs still refuse.
The root directory moves atomically to the existing import journal and then
to inactive generation custody. Do not retire an incomplete baseline move;
recover its exact inode instead. If the move never occurred, rerun the stage
command with the original private directory. No active pointer is changed.

The subject has mode `filesystem-only`, exact baseline_id and descriptor
instead of any historical canonical root. Independent Host-deploy authority
must confirm the owner-selected ID, verify fresh installation, backing, peer
and writer exclusion, and publish pending with the matching approval using the
existing protected authority route. Pending adoption uses:

```sh
python -m zog.image_build --package-dir "$RECIPES" --state-dir "$STATE" \
  --provenance-config "$PROVENANCE" --controller-config "$CONTROLLER" \
  --protected-adoption-selection "$CURRENT" --integrity-policy development \
  generation-adopt "$SOURCE_GENERATION" --approval "$APPROVAL" \
  --expected-approval-id "$APPROVAL_ID"
```

Adoption rechecks the exact transfer content identity before accepting the
receipt. Independently promote the verified pending selection to current
using Host-deploy. The original manifest and baseline identity remain
immutable; same-custody reapproval follows the existing procedure, binding
the same baseline rather than a historical graph. Routine selection and
compilation do not content-hash the compiler filesystem.

Prepare and independently verify the exact pinned November Fonts recipe
inventory, fingerprints, literal commands and two-job limit using the PR52
recipe custody procedure. Under the same protected selection and writer
fence, use the existing protected launcher with the following producer
arguments (the launcher supplies independently selected configuration and
separately authorizes the exact shared opening plan):

```sh
# All command invocations use development, shared, --extend-compiler.
python -m zog.image_build --package-dir "$RECIPES" --state-dir "$STATE" \
  --provenance-config "$PROVENANCE" --controller-config "$CONTROLLER" \
  --protected-adoption-selection "$CURRENT" --integrity-policy development \
  --compilation-environment shared --extend-compiler \
  plan-shared "$STATE/image-build/generations/$SOURCE_GENERATION" \
  libpng-final freetype-final fontconfig-final
# After independent plan authorization; same exact config and recipe snapshot:
python -m zog.image_build --package-dir "$RECIPES" --state-dir "$STATE" \
  --provenance-config "$PROVENANCE" --controller-config "$CONTROLLER" \
  --protected-adoption-selection "$CURRENT" --integrity-policy development \
  --compilation-environment shared --extend-compiler \
  build "$STATE/image-build/generations/$SOURCE_GENERATION" \
  libpng-final freetype-final fontconfig-final --shared-open-plan "$APPROVED_PLAN"
```

For continuation, verify the exact retained recipe snapshot and protected
plan association and use the same options with `resume "$PIPELINE_ID"`.
Do not substitute a different valid recipe configuration. Verify the completed
generation retains the original 54 descriptive package rows plus the three
Fonts package rows; only the actual new package results are canonical.
Use the resulting complete generation as the next compiler input. Repeat
plan/build/resume with the exact October XCB pin, independently verified
two-job recipes and selected XCB package targets; never use the original
pre-Fonts generation as the XCB compiler. For each additive successor, all
locally produced installed package records accumulate, and ordinary mandatory
local provenance remains required. No historical artifact exception exists.
This implementation does not add a new controller wire, approval service,
historical reconstruction or another transfer format. Protected companion and
installed aggregate acceptance are separate prerequisites for native use.
