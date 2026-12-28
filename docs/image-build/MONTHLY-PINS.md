# Monthly source pins

Normal builds use a reviewed monthly source set, never a live master/main lookup.
The first set is `project/pins/2026-10-01/commit-pin.py`. Files contain Python
literals parsed with `ast.literal_eval`, not executable modules.
`project/pins/current.py` explicitly selects the default month. Dates name the
first day of a month; creating/correcting a set is a maintainer operation.

The initial set was recorded on October 2 for the October 1 cycle and was corrected
on October 20 after the public-source migration accidentally omitted `project/pins`.
That historical corrected set covered 133 catalogue projects and locked 139
executable stage recipes to exact current source URLs and SHA256 hashes, including
patches, recipe-bundled inputs, supplementary notices and license materials. Seven
graphical catalogue-only source plans are source-pinned with empty `recipes`
mappings; no executable recipe is invented for them.

The October 20 historical file byte digest is
`sha256:d3104eeddbbbe63fe3279c58ce9807f3b5250632ecdca4826abc028bcf923b36`.
Five stage source definitions changed relative to the retained pre-migration pin:
the systemd-test fixture, host-discover, host-identify, host-install and
python-maturin. Those five are rebound to the exact reviewed public recipe inputs;
the remaining 134 stage source-definition files retain their prior source bytes.
Historical materialized pin snapshots and already prepared operations are not
retargeted by this correction.

On December 28 the same October pin was additively amended to include the exact
PR57 graphical source lists from commit
[b772727a](https://github.com/zog144/image-build/commit/b772727a68279b1d2652141fc9497970dc74d363).
The 15 already-pinned graphical stage lists were unchanged. 34 additional projects
and two existing catalogue-only projects (i3 and TurboVNC) gained stage mappings;
all 139 original recipe mappings remain unchanged. The one active October set now
contains 167 projects and 175 stage mappings, with byte digest
`sha256:64b3ad0d5b9e0ade2dc62f566d6aae67ea71e68225b2c6b3cc12ed225d8eb61e`.
The graphical source mappings do not install recipe code or establish native
build or licensing acceptance; the reviewed graphical recipe checkout remains
separately selected until integrated. The former December graphical review
ledger is historical evidence only, not an alternate monthly pin. Use the October
pin for all new additive graphical selections for this root filesystem version.
Already prepared operations continue to use their captured original bytes.

The set preserves reviewed recipe versions; it is not a verified October 1
upstream-master snapshot. Unknown upstream commit identities remain explicit where
the producer does not have an authenticated canonical revision. Final GCC retains
its explicit 15.3 fallback and exact upstream revision. Earlier GCC stages retain
their existing source versions. Non-buildable catalogue entries have provenance but
no invented executable recipe.

Stage materialization uses the current month, or explicit `pin_date="YYYY-MM-01"`
in `stage_recipes`. It saves a `commit-pin.py` snapshot in the materialized recipe
directory. Recipe sources must match the snapshot exactly; drift fails before
download or dispatch. New ImageBuild pipelines also require a lock for custom
recipe directories. The pipeline's `source_pins` digest and recipe inventory bind
the selected set. Resume checks that captured set, not today's default. Historical
pipelines without the new field keep their original recorded recipes. Existing
artifacts are not relabelled or rebuilt.

For the next month:

1. Copy the previous set into `project/pins/YYYY-MM-01/commit-pin.py`.
2. Review upstream revisions, recording exact commits when known, archive URLs,
   hashes, recipe/license changes and any fallback reason. Do not mark untested
   master snapshots as accepted.
3. Update `current.py`, validate the recipes, and run builds/tests.
4. Commit the reviewed set. Corrections within a month change its digest and Git
   commit; prepared operations continue using their original snapshots.

Each project has primary version/source provenance and a `recipes` mapping for
stages; stage-specific versions are explicit exceptions. New stages require new
pins. A source pin is not proof of test acceptance or licensing review.

For a custom materialized directory, create a literal `commit-pin.py` with
`schema: 1`, `date: YYYY-MM-01`, and `packages: {recipe_name: {sources: [...]}}`.
Each sources list must equal that recipe's sources.py, with valid URL, SHA256,
destination and archive fields. No automatic network fallback fills missing pins.

Recipe-bundled plain-text inputs use `recipe:relative/path`, with the same mandatory
SHA256 and pin-set binding as downloaded sources. The path resolves inside the
immutable recipe snapshot, not the process working directory. Missing, escaping,
symlinked or changed bundled files fail even when a cached copy exists. GCC 15's
test-only backports use this mechanism; no authenticated GitHub download is needed.
