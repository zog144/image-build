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

## Pending destination integration

Publication, import receipts, exact collision/retry handling and incomplete
staging retirement must use the existing Project lock and generation capacity
limit. The original manifest must remain unchanged. A separate durable
destination adoption receipt must bind exact accepted foreign record IDs and
local generation inode/backing/authority; new builds use actual destination
scope. No general relaxation of provenance validation. Existing selection and
provenance checks are unchanged and still reject foreign origins and unavailable
archives. No public command-line interface, supported activation or native
compilation acceptance yet. Controller plan/grant remains independently
authorized and capability stays off. No live Host operations.
