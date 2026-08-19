# AI-Assisted CSR Proposal Drafting Tool

**A requirements-first AI Business Analyst project — spec the feature, then build just enough to prove the spec works.**

Small Indian NGOs spend hours re-assembling the same programme facts into a new CSR proposal every time a corporate partner's focus area changes. This project specifies and prototypes a tool that drafts a first-pass proposal from structured facts — with a human review gate that is a structural constraint, not a policy note, built into the tool itself.

This is a companion project to [Aegis](https://github.com/sans06/aegis), an audit of an *existing* AI system's behaviour. Where Aegis worked backward from code to find what an AI system actually does, this project works forward from a business problem to define what an AI feature *should* do before a line of it is built — the two halves of AI business analysis.

## Start here

**[PRD.md](PRD.md)** — the actual deliverable. Problem statement, personas, human-in-the-loop checkpoint design, acceptable error rate & fallback behaviour, success metrics, and a data-privacy section under India's DPDP Act. If you read one file in this repo, read this one.

## What's in this repo

```
PRD.md                         — the requirements document (start here)
src/draft_proposal.py          — working prototype implementing PRD Section 6 & 7
samples/
  input_greenfields_edu.yaml       — clean input example (education-focused)
  input_wellspring_health.yaml     — clean input example (health-focused)
  input_incomplete_example.yaml    — deliberately broken input, to show validation
  expected_output/                 — real output from running the script against
                                      each sample above, committed so you can see
                                      results without running anything
docs/
  architecture.md              — how the pieces fit together and why
```

## Why a prototype, not just a document

A PRD that was never checked against working code is just an opinion. Building the narrowest possible slice — one script, one input schema, no UI — was enough to test whether the checkpoints in PRD.md Section 6 actually hold up in code, not just in prose. Two things changed between the first draft of the PRD and this version specifically because of what building the prototype surfaced:

- The "ambiguity escalation" rule started as "flag anything that looks wrong." Building it forced a concrete definition — a budget-per-beneficiary ratio outside a sane range — because "looks wrong" isn't something code can check.
- The fact-traceability check started as a manual review step. Implementing it as a simple string-match against the draft (see `fact_traceability_check()` in `src/draft_proposal.py`) showed it's cheap enough to run automatically on every draft, so it moved from "reviewer's job" to "tool's job" in the PRD.

## Quickstart

No API key needed to see it work — every sample has committed output in `samples/expected_output/`. To run it yourself:

```bash
pip install -r requirements.txt

# Demo mode — deterministic offline output, no API key required
python3 src/draft_proposal.py samples/input_greenfields_edu.yaml --demo

# Live mode — requires ANTHROPIC_API_KEY
export ANTHROPIC_API_KEY="your-key-here"
python3 src/draft_proposal.py samples/input_greenfields_edu.yaml
```

**Before entering any real donor, beneficiary, or partner-identifying information in live mode:** confirm your LLM vendor's data-retention terms (no training on submitted data). This is a live requirement from PRD.md Section 9, not a suggestion — the sample inputs in this repo are fabricated for exactly this reason.

Output is written to `drafts/` (gitignored): a watermarked draft text file, and a `_review_mode.json` report showing which input facts were traced into the draft and how many `[UNVERIFIED CLAIM]` flags were raised.

## Try the "broken input" case

```bash
python3 src/draft_proposal.py samples/input_incomplete_example.yaml --demo
```

This input is missing a required field and has an implausible budget-to-beneficiary ratio on purpose. The tool should refuse to silently proceed — it prints validation warnings before drafting anything, matching PRD.md Section 6's "Escalation on ambiguity" requirement. Compare against `samples/expected_output/input_incomplete_example_draft.txt` to see how many `[UNVERIFIED CLAIM — WRITE MANUALLY]` flags the missing data produced.

## Known limitations (v1 prototype)

- Fact-traceability is a plain string match, not semantic — it will miss a fact that was correctly paraphrased and could pass a fact that was subtly distorted. Documented as a heuristic in the PRD, not sold as a guarantee.
- No multi-partner batch mode — one proposal per run, by design, to keep the human review step meaningful rather than a rubber stamp on a batch.
- Demo mode's output is deterministic and rule-based, not model-generated — it exists so this repo is checkable without provisioning API access, and it follows the same structural rules the live prompt enforces.

## Related

- [Aegis](https://github.com/sans06/aegis) — independent 10-phase audit of an AI-powered code analysis tool. Same author, opposite direction: audits an existing system rather than specifying a new one.

---
*Sanskriti Kumar · [linkedin.com/in/sanskriti-kumar-06](https://linkedin.com/in/sanskriti-kumar-06) · IIM Udaipur EMBA*
