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
source and staging paths, not concurrent hostile local writers. The exporter
currently refuses foreign/mixed ancestry even if it was previously imported;
re-export of descendants is deferred until exact adoption-bound scope review.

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

## Pending actual compiler integration

The current receipt and verifier are independently callable review-only APIs.
The engine import-receipt/journal fence remains unconditional. Ordinary
selection, pipeline/plan/resume identity, package and assembly receipt
materials, generation lineage freezing, activation and descendant re-export
are not enabled. The next implementation must freeze the independently
approved adoption identity in pipeline and compiler selection and package/
assembly materials before dispatch; preserve explicit lineage root sets in
destination generation metadata, check recovery and no foreign retry/reuse,
and verify a real ordinary build using the adopted image. Re-export mixed
lineage or fail closed. No public CLI or native compilation acceptance yet.
Controller plan/grant remains independently authorized and capability stays
off. No live Host operations.
