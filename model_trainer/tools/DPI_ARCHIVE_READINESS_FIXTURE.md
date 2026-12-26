# DPI archive readiness — fictional fixture only

This standalone, standard-library-only utility demonstrates a conservative metadata
ledger and readiness gate using completely fabricated records. The reserved dates in
2040–2041, three fictional identities, .invalid links and hash labels are artificial
test inputs, not real reports, prices, data, scheduled jobs, or future prospective
model origins. The module performs no network, filesystem, PDF, database, ingestion,
model, training, forecast, or publication operation. It does not integrate with the app.

## Run the example tests

From the repository root, using an existing Python 3 installation:

    PYTHONPATH=model_trainer python3 -B -m unittest discover -s model_trainer/tests -p 'test_dpi_archive_readiness_fixture.py' -v

The tests construct the one exact listing JSON in memory. There is no downloaded
inventory or extra fixture asset. The guarded private review can run these tests with
network/process/DB/model access denied; the module itself requires only the standard
library. The repository's normal CI configuration is unchanged.

## Pure API

`build_readiness(index_bytes, expected_index_sha256, projection_bytes,
expected_projection_sha256, split=None)` (from the fixture module).
See the test helpers `make_index()`, `projection()` and `add()` for the artificial
inputs, using the exact pinned fixture. JSON must be UTF-8, the raw SHA-256 must match,
and unknown keys, duplicate keys, values, floats, malformed timestamps, arbitrary
URLs, unknown fixture schemas, mismatched source/identity/date/hash and authority
flags are rejected. Only reserved `fixtures.invalid` paths and the exact fictional
namespace are accepted. There is no actual-projection or external-admission mode.

For each fictional report day and identity, the output describes a listing/held
diagnostic stage, blockers, nonexecuting suggested actions, and retained reference
lineage. Incompatible or contradictory versions/diagnostics are held. Synthetic
addendum lineage requires the independently labeled same-version predecessor;
it keeps both rows and cannot grant authority. UTC/+08 clock pairs and source-version
receipt bindings are exact. The public fixture accepts only deterministic role/day/label
hashes from a closed artificial namespace, never arbitrary 64-hex source digests.
The helper `fixture_digest(role, date, label)` supports PDF/capture labels
`a`, `one`, `two`; geometry/review labels `a`, `addendum`, `new`,
`first`, `one`, `two`, `unrelated`. A non-null reviewer hash must match
the exact geometry label and fictional day. Other receipt digests, cross-role/date
substitutions, and arbitrary hashes are rejected; pending/capture-only nulls remain
explicit. These are artificial placeholders, not proof of authenticity or availability.

The fixed fictional calendar has 666 dates and three identities (1,998 day rows and
1,935 origin rows). The independent listing-only oracle counts 235 complete artificial
windows per identity, and 216 after a deliberately planted synthetic unit hold.
Neither count indicates actual observations or readiness. Windows use 14 prior
calendar days and seven future days, exclude the origin, and never impute absence.
The precommitted split contract retains fixed minimum history and origin/gap thresholds;
even a fully supported synthetic window has zero admitted and prospective/PIT windows.

Every actual-source, feature, model, training, forecast, issue and publication
readiness flag remains false or absent: admitted/PIT counts are zero. The output
holds, never initiates a capture, review, model or release. This fixture says
nothing about current or historical real prices or forecasting performance.
