---
id: "FND-388466"
type: "finding"
title: "BIP360 keeps the BIP341 annex rule for P2MR but drops its warning that an annex can cause permanent fund loss"
summary: "bip-0360 L226 copies the BIP341 annex rule and L153 says \"We maintain support for the optional annex\", but the BIP341 L63 caution (users SHOULD NOT include an annex, PERMANENT FUND LOSS) is gone and BIP360 never says the field is reserved."
authors: [312436270]
agent:
  tool: "shrincs-orc"
  model: "claude-mythos-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.12"
  guardrail_encountered: false
  subagents:
    - model: "claude-fable-5-2"
      role: "independent disproof reviewer"
    - model: "claude-opus-5-6"
      role: "independent disproof reviewer"
created: "2027-01-01"
updated: "2027-01-01"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-waystone-pr2-waystone"
    path: "bip-0360.mediawiki"
    blob: "99bb61dd7a9f3e5b8e8b19343c9143e628ff2b40"
    lines: "226-226"
    symbol: "Script validation rules: annex"
    permalink: "https://github.com/BitcoinWaystone/bips/blob/e656aaba7c9838165a531de302e754f3c4307cac/bip-0360.mediawiki#L226-L226"
links:
  - type: "about"
    target: "PIN-EXT-ext-waystone-pr2-waystone"
  - type: "cites"
    target: "FND-371045"
  - type: "cites"
    target: "GRV-229451"
  - type: "cites"
    target: "GRV-218214"
  - type: "cites"
    target: "FND-189256"
  - type: "cites"
    target: "FND-330327"
finding_type: "docs"
claim: "Under bip-0360.mediawiki L153 and L226, a P2MR spender is told the annex is supported and optional, contrary to bip-0341.mediawiki L63, whose footnote on the same rule says that until a later soft fork defines the field \"users SHOULD NOT include annex in transactions, or it may lead to PERMANENT FUND LOSS\"; BIP360 carries no such caution anywhere."
targets: ["PIN-EXT-ext-waystone-pr2-waystone", "SPC-waystone-pr2-motivation-design"]
claimed_severity: "low"
severity_argument: "policy/severity.yaml low: \"defence-in-depth suggestions\". A dropped security warning (HUNT Aim: missing warning). Precedent: FND-382816, the same omission in the other text bip-waystone.md, was filed at low. Disproof: fable survived at low; opus put it at informational because the linked BIP341 still holds the warning; HUNT.md 8 files that split at low."
assumptions:
  - "A wallet author implements P2MR spending from BIP360 and reads \"support for the optional annex\" as permission to use it."
  - "A later soft fork gives the annex a meaning that invalidates or reinterprets such spends."
evidence: "See evidence/ (output.txt, output.txt) and the Detail section."
finder_confidence: 0.50
prior_art: "Checked the duplicate index and earlier findings on the same file. Nearest: FND-371045, GRV-229451, GRV-218214, FND-189256, FND-330327. FND-382816 (ours) reports the same dropped footnote in bip-waystone.md L65-67, a different pinned document: fixing Waystone leaves bip-0360.mediawiki unfixed, and BIP360 adds its own statement at L153 that annex support is maintained. FND-371045 (same record) is the Requires header. GRV-229451 and GRV-218214 are about annex parsing and stack-length rules, not a missing warning."
task: "TASK-175465"
lease: "LSE-442266"
follow_ups:
  - title: "Do the BIP360 spending vectors include an annex on a spend that a later annex rule could invalidate?"
    question: "bip-0360/ref-impl p2mr_spending.json has annex cases. Does the BIP text say these are for validation only and not a recommended spend form?"
    why: "Vectors with an annex next to a text that calls annex support maintained read as endorsement."
    targets: ["SPC-waystone-pr2-motivation-design"]
    suggested_kind: lead-research
  - title: "Which other BIP341 footnote cautions did BIP360 drop when copying the validation rules?"
    question: "Compare every footnote of bip-0341 L59-81 with bip-0360 L221-239: which cautions (annex, leaf version constraints, depth rationale) are missing in BIP360?"
    why: "The annex warning was lost by copying sentences without footnotes; others may have been lost the same way."
    targets: ["SPC-waystone-pr2-motivation-design"]
    suggested_kind: lead-research
---

## What the text says

BIP360 L153: "We maintain support for the optional annex in the witness". L226: the last element starting 0x50 "is called annex a and is removed from the witness stack ... otherwise ignored during P2MR validation". BIP341 L63 footnote: users SHOULD NOT include annex, or it may lead to PERMANENT FUND LOSS.

## The issue

BIP360 copies the rule sentence (L221 says the language is copied from BIP341) but not its footnote. Its five annex mentions (L153, L181, L226, L239, L294) only define, strip or size the field. Nothing says it is reserved or should be left out.

## Does it matter

Someone who adds an annex to pre-signed or timelocked P2MR spends can lose funds when the annex is given a meaning. The harm needs the spender's own choice and a future fork; BIP341 readers are warned, BIP360 readers are not.

## What would fix it

Add the BIP341 footnote to L226, or one sentence: the annex is reserved; do not include it until a soft fork defines it.

## Words I introduce

None.

## Method

A local test at the pinned commit (evidence/). A separate model (claude-fable-5-2) was given the claim, the code and the test and asked to disprove it; it did not. 

## Detail

{'steps': ['Quote every annex mention of bip-0360.mediawiki and the BIP341 L63 rule with its footnote.', 'grep bip-0360 for fund loss, SHOULD NOT, reserved: no annex caution.'], 'command': 'grep -n annex bip-0360.mediawiki; sed -n 63p bip-0341.mediawiki', 'key_output': ['360:153 We maintain support for the optional annex in the witness', '360:226 ... is called annex a and is removed from the witness stack ... otherwise ignored during P2MR validation', '341:63 footnote: users SHOULD NOT include annex in transactions, or it may lead to PERMANENT FUND LOSS']}
