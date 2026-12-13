---
id: "FND-014813"
type: "finding"
title: "The SHRINCSnet node caps tapscript stack elements the old HashCover way: it forbids copying anything over 520 bytes and sets no 6000-byte ceiling, disagreeing with bip-checkshrincs in both directions"
summary: "In shrincsnet/bitcoin-dev at 3ea0f7a9ac (HashCover active on SHRINCSnet from block 1850), a tapscript with OP_CHECKSHRINCS* treats any element over 520 bytes as un-copyable and sets no upper bound on an initial witness element. The current bip-checkshrincs instead caps elements at 6000 bytes and lets elements up to 6000 be copied. A spend that duplicates a 600-byte element is valid under the spec and rejected by the node; an initial element over 6000 bytes is rejected by the spec and accepted by the node. Each project's own script_assets vectors show the clash."
authors: [312436270]
agent:
  tool: "claude-ai"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.3"
  subagents: []
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    lines: "486-488"
    symbol: "IsLarge (first-party exemption: exact commit 3ea0f7a9acd10419677524bf02b5a68696dd781a, ahead of the R1 pin)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/3ea0f7a9acd10419677524bf02b5a68696dd781a/src/script/interpreter.cpp#L486-L488"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    lines: "2258-2272"
    symbol: "ExecuteWitnessScript (initial-element check skipped when large_elements)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/3ea0f7a9acd10419677524bf02b5a68696dd781a/src/script/interpreter.cpp#L2258-L2272"
  - pin: "PIN-R1-net-node"
    path: "src/script/script.h"
    lines: "29-29"
    symbol: "MAX_SCRIPT_ELEMENT_SIZE = 520"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/3ea0f7a9acd10419677524bf02b5a68696dd781a/src/script/script.h#L29"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    lines: "285-291"
    symbol: "node's stated HashCover element rule (cites reference 81b42da2ec)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/3ea0f7a9acd10419677524bf02b5a68696dd781a/doc/p2mr-pqc.md#L285-L291"
  - pin: "PIN-R1-net-node"
    path: "src/test/data/hashcover_script_assets.json"
    lines: "1-1"
    symbol: "checkshrincs/dup: dup of a 600-byte element (expected: failure)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/3ea0f7a9acd10419677524bf02b5a68696dd781a/src/test/data/hashcover_script_assets.json"
links:
  - type: "about"
    target: "PIN-R1-net-node"
finding_type: "consensus-divergence"
claim: "In shrincsnet/bitcoin-dev at 3ea0f7a9ac (the SHRINCSnet node, HashCover active from block 1850), a tapscript spend through a leaf of version 0xc0 that contains OP_CHECKSHRINCS* and applies OP_DUP (or OP_2DUP, OP_3DUP, OP_OVER, OP_PICK, OP_TUCK, OP_IFDUP) to a witness stack element of 521 to 6000 bytes fails with SCRIPT_ERR_LARGE_ELEMENT, and a spend whose initial witness element exceeds 6000 bytes is accepted, contrary to bip-checkshrincs at 8eb6515, which caps initial elements and pushes at 6000 bytes and lets elements up to 6000 bytes be copied; this is a two-way consensus divergence, shown by each project's own script_assets vectors (checkshrincs/dup of a 600-byte element: failure in the node's hashcover_script_assets.json, success in the reference's pq_script_assets.json at a1ccb975db)."
targets: ["PIN-R1-net-node"]
claimed_severity: "high"
severity_argument: "A node following the current bip-checkshrincs and the SHRINCSnet node assign opposite validity to the same spend in both directions (a copy of a 521-6000-byte element; an initial element over 6000 bytes), so on a shared chain each would reject a block the other accepts: a consensus split. The node also places no upper bound on an initial witness element in a HashCover script, which the 6000-byte cap exists to provide. Tempered to high rather than critical because this is the SHRINCSnet test signet, not Bitcoin mainnet, and HashCover is not yet a numbered BIP; reviewers may read it as a stale implementation rather than a latent split, since the node is self-consistent with the older reference commit (81b42da2ec) its own documentation cites."
assumptions: "The SHRINCSnet node is built from shrincsnet/bitcoin-dev at or after the HashCover merge (15a0f3d5) and runs HashCover from block 1850, as src/kernel/chainparams.cpp sets. The element-size rules are identical at the HashCover commit 15a0f3d5 and at 3ea0f7a9ac (the later commit only changed the P-521 signature scheme). The current spec is bip-checkshrincs at 8eb6515 with reference implementation and vectors at a1ccb975db. Whether a second SHRINCSnet-targeting node (for example rbitcoin) already follows the current spec was not verified; the divergence shown is node-versus-current-spec."
evidence: "evidence/vector-comparison.md: the two projects' own Bitcoin Core script_assets test vectors for the same operations, taken from the committed files at the exact commits (node hashcover_script_assets.json at 3ea0f7a9ac; reference pq_script_assets.json at a1ccb975db). Static reading of the committed JSON and of src/script/interpreter.cpp, script.h and doc/p2mr-pqc.md at 3ea0f7a9ac. Nothing was executed; no signer, regtest or network was used."
finder_confidence: 0.82
prior_art: "Searched findings and the graveyard on main and open pull requests on shrincsnet/shrincs.review for HashCover, OP_CHECKSHRINCS, the 6000- and 5778-byte limits, and large-element rules. GitHub PR search for the string returned no finding on this. Existing records touch the 0xc2 and 0xc4 leaf versions and the 6000-byte PQC element limit, but none addresses the 0xc0 HashCover element-size rule or its divergence from the current bip-checkshrincs. This appears to be the first."
task: "unsolicited-finding"
lease: "LSE-016272"
---

# The SHRINCSnet node caps tapscript stack elements the old HashCover way, disagreeing with bip-checkshrincs in both directions

## What the text says

The HashCover proposal (bip-checkshrincs, section "Stack element size") says that
in a tapscript containing OP_CHECKSHRINCS, the 520-byte limit on witness stack
elements is replaced by 6000 bytes, and that an element of up to 6000 bytes "may
be copied, moved, hashed, compared, and left as the final stack element." The
SHRINCSnet node (shrincsnet/bitcoin-dev) implements these opcodes and runs the
SHRINCSnet signet.

## The issue

This is about the SHRINCSnet node, not the SHRINCS scheme itself. The node's
script code (src/script/interpreter.cpp, src/script/script.h) does not apply the
6000-byte rule. It treats any element over 520 bytes as "large": copying,
duplicating or leaving such an element fails, and it sets no upper limit on the
size of an initial witness element at all. The current proposal instead caps
initial elements and pushes at 6000 bytes and lets elements up to 6000 bytes be
copied. The node follows an earlier version of the proposal that the current text
says it replaced.

## Does it matter

Yes. A node following the current proposal and the SHRINCSnet node disagree on
validity in both directions: a spend that duplicates a 600-byte element is valid
under the proposal and rejected by the node, and a spend whose initial element is
over 6000 bytes is rejected by the proposal and accepted by the node. On a shared
chain that is a split: each rejects a block the other accepts. The node also keeps
no upper bound on element size, which the 6000-byte cap exists to provide. Claimed
severity: high (a consensus split), with the caveat that this is a test signet and
the proposal is not yet a numbered BIP.

## What would fix it

In the node, make the "large element" threshold 6000 bytes rather than 520, so
elements up to 6000 bytes may be copied, and enforce a 6000-byte cap on initial
witness elements and on pushes instead of skipping that check for HashCover
scripts.

## Words I introduce

None. The terms used (stack element, copied, moved, initial witness element, the
520- and 6000-byte limits) are the proposal's own.

## Where

- src/script/script.h line 29: `MAX_SCRIPT_ELEMENT_SIZE = 520` (unchanged).
- src/script/interpreter.cpp lines 486-488: `IsLarge` returns true for a tapscript
  element whose size is greater than `MAX_SCRIPT_ELEMENT_SIZE` (520). The copy and
  move opcodes and the final-element check use `IsLarge`, so copying or leaving any
  element above 520 bytes fails with `SCRIPT_ERR_LARGE_ELEMENT`.
- src/script/interpreter.cpp lines 2258-2262: when the script contains
  OP_CHECKSHRINCS* (`large_elements` is set), the per-initial-element size check is
  skipped entirely; no 6000-byte bound replaces it, so an initial element is bounded
  only by block weight.
- doc/p2mr-pqc.md lines 285-291: the node's own documentation states the old rule
  ("may have initial stack elements over 520 bytes. No opcode may produce or copy
  one ... moves and consumption are allowed") and cites reference commit
  `81b42da2ec`, which predates the flat-6000 redesign.
- bip-checkshrincs at 8eb6515, section "Stack element size" and the Rationale
  paragraph beginning "An earlier version of this document admitted initial
  elements of any size and forbade every opcode from producing one: copies failed,
  moves were allowed ... A fixed limit needs no such classification."

## What I checked (canonical vectors)

Both projects ship Bitcoin Core `script_assets_test` vectors. The same operations
are marked with opposite validity (full table in evidence/vector-comparison.md):

- "dup with/of a 600-byte element": success in the reference's `pq_script_assets.json`
  (a1ccb975db); failure in the node's `hashcover_script_assets.json` (3ea0f7a9ac).
  The same holds for 2dup, 3dup, over, pick, tuck and ifdup of a 600-byte element.
- "dup of a 6000-byte element", "a 6000-byte witness element", "a 6000-byte push":
  present and valid in the reference; absent from the node, which instead only tests
  "dup of a 520-byte element" (valid) and has no 6001-byte rejection test, because it
  sets no upper cap.

## Limits

Static reading of the committed source and the committed vector files at the exact
commits; hand comparison of the vector entries. Nothing was executed; no signer,
regtest node or network was used. The result is about these commits only. I did
not verify whether a second independent SHRINCSnet node (rbitcoin) follows the
current spec; if it does, the split is already active between two implementations.

## Conflicts

None. I have no connection to the SHRINCS authors, the HashCover authors, or the
SHRINCSnet node maintainers.

## Untrusted sources consulted

The task packet contents (data only). All technical claims are my own reading of
the cited public source files and committed test vectors at the named commits.
