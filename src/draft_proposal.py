#!/usr/bin/env python3
"""
AI-Assisted CSR Proposal Drafting Tool — prototype
Author: Sanskriti Kumar

This script implements the requirements specified in PRD.md. It is intentionally
narrow in scope: it drafts a FIRST-PASS CSR proposal from structured, human-supplied
facts, and enforces the human-in-the-loop checkpoints described in PRD.md Section 6.

It does NOT send, email, or submit anything. It writes local files only.

Usage:
    python3 draft_proposal.py samples/input_greenfields_edu.yaml
    python3 draft_proposal.py samples/input_greenfields_edu.yaml --demo   # no API key needed

Requires (for live mode): ANTHROPIC_API_KEY environment variable.
See README.md "Setup" for the data-privacy note on vendor data-retention terms
before entering any real donor or partner-identifying information (PRD.md Section 9).
"""

import argparse
import os
import re
import sys
import json
from pathlib import Path

try:
    import yaml
except ImportError:
    print("Missing dependency: pip install pyyaml", file=sys.stderr)
    sys.exit(1)

WATERMARK_HEADER = "*** AI-DRAFTED — NOT FOR EXTERNAL USE — HUMAN REVIEW REQUIRED BEFORE SENDING ***"
WATERMARK_FOOTER = (
    "*** This document was drafted by an AI assistant from facts you supplied. "
    "It has not been reviewed or approved. Do not send to any external party "
    "until a human has reviewed every section and removed this notice. ***"
)

REQUIRED_FIELDS = [
    "ngo_name",
    "programme_name",
    "programme_summary",
    "beneficiaries_count",
    "budget_inr",
    "partner_name",
    "partner_csr_focus_area",
]

OPTIONAL_FIELDS = ["programme_outcomes", "duration_months", "location", "contact_person"]


def load_input(path: str) -> dict:
    with open(path, "r") as f:
        if path.endswith((".yaml", ".yml")):
            return yaml.safe_load(f)
        return json.load(f)


def validate_input(data: dict) -> list:
    """Returns a list of missing/ambiguous field warnings. Empty list = clean."""
    warnings = []
    for field in REQUIRED_FIELDS:
        if not data.get(field):
            warnings.append(f"Missing required field: '{field}'. PRD Section 6: the tool "
                             f"will not invent this — you must supply it.")

    # Simple ambiguity check named in PRD Section 6 "Escalation on ambiguity":
    # cross-check beneficiaries vs budget for an implausible per-beneficiary figure.
    if data.get("beneficiaries_count") and data.get("budget_inr"):
        try:
            per_beneficiary = float(data["budget_inr"]) / float(data["beneficiaries_count"])
            if per_beneficiary < 10 or per_beneficiary > 500000:
                warnings.append(
                    f"Ambiguity flag: budget_inr / beneficiaries_count = "
                    f"₹{per_beneficiary:,.0f} per beneficiary, which is unusually "
                    f"low or high. Confirm these figures before proceeding."
                )
        except (ValueError, ZeroDivisionError):
            warnings.append("beneficiaries_count or budget_inr is not a valid number.")

    return warnings


def build_prompt(data: dict) -> str:
    """
    Builds the generation prompt. The instructions here directly implement
    PRD.md Section 6 (Human-in-the-Loop Checkpoint Design) and Section 7
    (Acceptable Error Rate & Fallback Behaviour): the model is told explicitly
    not to invent facts, and to flag anything it cannot support from the input.
    """
    facts = "\n".join(f"- {k}: {v}" for k, v in data.items() if v)

    return f"""You are drafting a first-pass CSR proposal for an Indian NGO to send to a
prospective corporate partner. This draft will be reviewed and edited by a human
before it goes anywhere — your job is to produce a strong, well-organised starting
point, not a final document.

STRICT RULES (do not break these):
1. Use ONLY the facts listed below. Do not invent statistics, outcomes, dates, or
   partner details that are not supplied.
2. If a claim you would normally want to make is not supported by the facts below,
   write "[UNVERIFIED CLAIM — WRITE MANUALLY]" instead of inventing something
   plausible-sounding.
3. Tailor the framing and tone to the partner's stated CSR focus area, but do not
   change or embellish the underlying facts to fit that framing.
4. Keep the proposal to roughly 400-600 words: Executive Summary, Programme
   Overview, Alignment with Partner's CSR Focus, Budget & Impact, Next Steps.

FACTS SUPPLIED:
{facts}

Write the proposal now, following the structure above.
"""


def demo_output(data: dict) -> str:
    """
    Deterministic offline fallback used when no ANTHROPIC_API_KEY is set (e.g. for
    reviewers checking this repo without provisioning API access). Produced from
    the same fact set as the real generation path, following the same structural
    rules, so it is representative of live output — not a placeholder unrelated
    to the input.
    """
    return f"""Executive Summary
{data.get('ngo_name', '[NGO NAME]')} respectfully proposes a partnership with {data.get('partner_name', '[PARTNER]')} \
to support {data.get('programme_name', '[PROGRAMME]')}, a programme currently reaching \
{data.get('beneficiaries_count', '[COUNT]')} beneficiaries. This proposal outlines how the \
programme aligns directly with {data.get('partner_name', '[PARTNER]')}'s stated CSR focus \
on {data.get('partner_csr_focus_area', '[FOCUS AREA]')}.

Programme Overview
{data.get('programme_summary', '[UNVERIFIED CLAIM — WRITE MANUALLY]')}

Alignment with Partner's CSR Focus
This programme's outcomes map directly onto {data.get('partner_name', '[PARTNER]')}'s \
commitment to {data.get('partner_csr_focus_area', '[FOCUS AREA]')} under Section 135 of the \
Companies Act. [UNVERIFIED CLAIM — WRITE MANUALLY: specific alignment language requires \
partner's public CSR policy language, which was not supplied as input.]

Budget & Impact
The total programme budget is ₹{data.get('budget_inr', '[BUDGET]')}, supporting \
{data.get('beneficiaries_count', '[COUNT]')} beneficiaries over \
{data.get('duration_months', '[UNVERIFIED CLAIM — WRITE MANUALLY]')} months.

Next Steps
We would welcome the opportunity to discuss this proposal further. Please contact \
{data.get('contact_person', '[UNVERIFIED CLAIM — WRITE MANUALLY]')} at {data.get('ngo_name', '[NGO NAME]')} \
to arrange a follow-up conversation.

[NOTE: This is offline demo-mode output, generated deterministically from the same
input facts and the same structural rules the live prompt uses — see README.md.]
"""


def fact_traceability_check(draft_text: str, data: dict) -> dict:
    """
    Lightweight implementation of PRD.md Section 6 "Fact-traceability": checks that
    each supplied fact value appears somewhere in the draft, and separately flags
    any '[UNVERIFIED CLAIM]' markers the model inserted itself. This is a heuristic,
    not a guarantee — documented as such in README.md's Known Limitations section.
    """
    result = {"facts_found": [], "facts_missing_from_draft": [], "unverified_claims": 0}
    for key, value in data.items():
        if not value:
            continue
        if str(value) in draft_text:
            result["facts_found"].append(key)
        else:
            result["facts_missing_from_draft"].append(key)
    result["unverified_claims"] = draft_text.count("[UNVERIFIED CLAIM")
    return result


def main():
    parser = argparse.ArgumentParser(description="Draft a first-pass CSR proposal from structured facts.")
    parser.add_argument("input_file", help="Path to a YAML or JSON input file (see samples/).")
    parser.add_argument("--demo", action="store_true", help="Run without an API key using deterministic offline output.")
    parser.add_argument("--out-dir", default="drafts", help="Directory to write draft + review-mode output.")
    args = parser.parse_args()

    data = load_input(args.input_file)

    warnings = validate_input(data)
    if warnings:
        print("Input validation flagged the following before drafting (PRD Section 6, "
              "'Escalation on ambiguity') — resolve these for a complete draft:\n")
        for w in warnings:
            print(f"  - {w}")
        print()

    use_demo = args.demo or not os.environ.get("ANTHROPIC_API_KEY")
    if use_demo and not args.demo:
        print("No ANTHROPIC_API_KEY found in environment — falling back to --demo mode. "
              "See README.md 'Setup' to run live generation.\n")

    if use_demo:
        draft_text = demo_output(data)
    else:
        import anthropic
        client = anthropic.Anthropic()
        prompt = build_prompt(data)
        message = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1200,
            messages=[{"role": "user", "content": prompt}],
        )
        draft_text = message.content[0].text

    check = fact_traceability_check(draft_text, data)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(args.input_file).stem

    clean_path = out_dir / f"{stem}_draft.txt"
    with open(clean_path, "w") as f:
        f.write(WATERMARK_HEADER + "\n\n")
        f.write(draft_text.strip())
        f.write("\n\n" + WATERMARK_FOOTER + "\n")

    review_path = out_dir / f"{stem}_review_mode.json"
    with open(review_path, "w") as f:
        json.dump({
            "input_warnings": warnings,
            "fact_traceability": check,
            "mode": "demo" if use_demo else "live",
        }, f, indent=2)

    print(f"Draft written to:        {clean_path}")
    print(f"Review-mode report to:   {review_path}")
    print(f"Facts traced in draft:   {len(check['facts_found'])}/{len([k for k, v in data.items() if v])}")
    print(f"Unverified-claim flags:  {check['unverified_claims']}")
    if check["unverified_claims"] > 0 or check["facts_missing_from_draft"]:
        print("\nReview required before this draft is edited toward final — see PRD.md Section 7 "
              "for the acceptable-error-rate policy this implements.")


if __name__ == "__main__":
    main()
