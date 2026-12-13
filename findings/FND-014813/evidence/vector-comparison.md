# HashCover large-element rule: the two projects' own script_assets vectors disagree

Both the SHRINCSnet node and the HashCover reference implementation ship Bitcoin
Core `script_assets_test` vectors. Each entry has a `comment` and is either a
`success` (valid) or a `failure` (invalid) case. Below, the same operations carry
opposite validity between the two.

Sources (committed files, read statically; nothing executed):
- Node: `shrincsnet/bitcoin-dev` `src/test/data/hashcover_script_assets.json`
  at commit `3ea0f7a9acd10419677524bf02b5a68696dd781a`
- Reference: `bitcoin-hashcover/bitcoin` `src/test/data/pq_script_assets.json`
  at commit `a1ccb975db4e16aa95f54bbc741a4b2460e0c4b8`
  (the commit that bip-checkshrincs @ `8eb6515` cites as its reference implementation)

## Copying a mid-sized element (521-6000 bytes)

| vector comment | reference (current spec) | node (SHRINCSnet) |
|---|---|---|
| dup … a 600-byte element       | **success (valid)**   | **failure (invalid)** |
| 2dup … a 600-byte element      | success               | failure |
| 3dup … a 600-byte element      | success               | failure |
| over … a 600-byte element      | success               | failure |
| pick … a 600-byte element      | success               | failure |
| tuck … a 600-byte element      | success               | failure |
| ifdup … a 600-byte element     | success               | failure |
| dup of a 520-byte element      | (not present)         | success (only <=520 copyable) |

The single cleanest contradiction: `checkshrincs/dup` with a 600-byte element is a
**valid** spend in the reference's vectors and an **invalid** spend in the node's
own vectors.

## The 6000-byte cap on initial elements and pushes

| vector comment | reference (current spec) | node (SHRINCSnet) |
|---|---|---|
| dup of a 6000-byte element     | **success (valid)**   | (not present) |
| a 6000-byte witness element    | success               | (not present) |
| a 6001-byte witness element    | **failure (invalid)** | (not present) |
| a 6000-byte push               | success               | (not present) |
| a 6001-byte push               | failure               | (not present) |

The reference tests that a 6001-byte initial element / push is rejected; the node
has no such test because it enforces no upper cap (the initial-element check is
skipped for HashCover scripts). An initial element on the node is bounded only by
block weight (~4 MB).

## Why the node behaves this way (source)

- `src/script/script.h:29` — `MAX_SCRIPT_ELEMENT_SIZE = 520`.
- `src/script/interpreter.cpp:486-488` — `IsLarge` = `TAPSCRIPT && size > 520`;
  copy/move opcodes and the final-element check fail on "large" elements.
- `src/script/interpreter.cpp:2258-2262` — when `large_elements` (script contains
  OP_CHECKSHRINCS*), the per-initial-element size check is skipped; no 6000 cap.
- `doc/p2mr-pqc.md:285-291` — states the old rule and cites reference `81b42da2ec`.

## Spec (current)

bip-checkshrincs @ `8eb6515`, "Stack element size": the 520-byte limit "is replaced
by 6,000 bytes"; an element up to 6,000 bytes "may be copied, moved, hashed,
compared, and left as the final stack element." Rationale: the earlier no-copy /
unbounded-initial design (which the node still implements) was replaced precisely
because implementations disagree on which opcodes copy.
