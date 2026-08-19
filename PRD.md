# Product Requirements Document
## AI-Assisted CSR Proposal Drafting Tool for Indian NGOs

**Author:** Sanskriti Kumar
**Status:** v1.0 — Draft for prototype validation
**Last updated:** August 2026

---

## 1. Problem Statement

Small and mid-sized Indian NGOs run on lean teams where the same one or two people handle programme delivery, donor relations, and all documentation. A recurring, disproportionately time-consuming task is drafting CSR (Corporate Social Responsibility) proposals for corporate partners — each proposal must be customised to the partner's CSR focus area (education, health, livelihood, environment), tie the NGO's programme to the partner's Companies Act Section 135 obligations, and read as professional and credible enough to compete for limited CSR budgets.

Based on direct experience handling CSR proposals, invoicing, and corporate partnership documentation for an NGO (Aakaar), a first proposal draft typically takes 3–5 hours: reformatting the same core programme information for a new partner's stated priorities, tone, and template. Most of that time is not original thinking — it is re-assembly of known facts into a new shape. That is exactly the kind of bounded, well-defined drafting task an LLM can accelerate, provided the human stays fully in control of anything that leaves the organisation's hands.

**This document specifies the requirements for a tool that drafts a first-pass CSR proposal from structured inputs, for a human program officer to review, edit, and approve before it ever reaches a corporate partner.**

## 2. Goals

- Reduce first-draft time for a CSR proposal from ~3–5 hours to under 30 minutes of human review-and-edit time.
- Preserve full human control over anything externally facing — the tool never sends a proposal directly to a partner.
- Produce output that is consistently structured, so program officers spend review time on judgement (does this framing serve us?) rather than formatting.
- Keep the tool usable by non-technical NGO staff — no coding required to operate it day to day.

## 3. Non-Goals (Out of Scope for v1)

- The tool does not send, email, or submit proposals — output only.
- The tool does not select which corporate partners to target — that remains a human strategic decision.
- The tool does not fabricate programme outcomes, budgets, or impact data. It only works with data the user supplies.
- No multi-user workflow, approval routing, or CRM integration in v1 — this is a single-operator drafting aid.

## 4. Users & Personas

**Primary: Programme/Partnerships Officer ("Priya")**
Runs CSR outreach for a small NGO (2–5 person team). Not technical. Needs to turn around 2–4 tailored proposals a month, on top of programme delivery work. Success for Priya is spending her limited hours on relationship-building and programme quality, not reformatting the same facts repeatedly.

**Secondary: NGO Director ("Anand")**
Reviews and signs off on proposals before they go external. Cares that every proposal accurately represents the organisation and does not overstate outcomes — reputational risk with corporate partners and regulators (FCRA/CSR compliance) is his primary concern.

## 5. User Stories

1. As Priya, I want to enter a corporate partner's stated CSR focus area and our relevant programme facts, so that I get a first-draft proposal tailored to that partner without starting from a blank page.
2. As Priya, I want the draft to clearly flag which facts came directly from my input versus any generated framing language, so I can quickly verify nothing was invented.
3. As Anand, I want every draft to carry a visible "AI-drafted — unreviewed" watermark until a human has approved it, so a draft can never be mistaken for an approved document.
4. As Priya, I want to see the tool's confidence flags on any section it found ambiguous (e.g., unclear budget figures), so I know exactly where to focus my review.

## 6. Human-in-the-Loop Checkpoint Design

This is the most important section of this PRD — the reason the tool is acceptable to use at all.

| Checkpoint | Design |
|---|---|
| **Input boundary** | The tool only ever uses facts the user explicitly provides in a structured input file (programme name, budget, beneficiaries, outcomes, partner focus area). It is not permitted to browse the web or pull from any other source to "fill gaps" — if a field is missing, it flags the gap rather than inventing a plausible-sounding number. |
| **Output boundary** | Every generated document is written to a local draft file, watermarked "AI-DRAFTED — NOT FOR EXTERNAL USE" in the header and footer. The tool has no send/export/email capability — this is a structural constraint, not a policy one. |
| **Mandatory review gate** | The tool cannot mark a document as "final" — only a human, editing the file directly, can remove the watermark. This is enforced by the watermark being a plain-text string the tool always inserts and never conditionally omits. |
| **Fact-traceability** | Every factual claim in the draft is tagged inline (invisible in the reading version, visible in a "review mode" output) with which input field it came from, so a reviewer can verify every number and claim traces back to something they typed in. |
| **Escalation on ambiguity** | If required fields are missing or contradictory (e.g., stated beneficiary count doesn't match budget-per-beneficiary elsewhere in the input), the tool stops and asks a clarifying question rather than guessing and proceeding. |

## 7. Acceptable Error Rate & Fallback Behaviour

**What "error" means here:** because the tool is constrained to only use user-supplied facts, the two failure modes that matter are (a) mischaracterising or distorting a supplied fact in its generated framing language, and (b) an unclear or unnatural draft that a human would have to substantially rewrite rather than lightly edit.

- **Target:** ≤ 1 in 10 drafts requires a full rewrite (rather than light editing) of any section. This threshold was chosen because it still represents a large time saving over drafting from scratch, while being conservative enough to catch a systematic prompt problem early.
- **Fallback on repeated failure:** if a draft's fact-traceability check finds any generated sentence that cannot be traced to a supplied input field, the tool refuses to output that sentence and instead inserts a placeholder: `[UNVERIFIED CLAIM — WRITE MANUALLY]`. Silence (a gap) is the acceptable failure mode. Confident fabrication is not.
- **No autonomous retries that change facts:** if generation fails or looks malformed, the tool retries the same prompt verbatim up to twice, then surfaces the raw error to the user rather than trying alternate phrasings that could drift from the supplied facts.

## 8. Success Metrics

| Metric | Target | How measured |
|---|---|---|
| Time-to-first-draft | < 30 min human review time per proposal | Self-logged during pilot use |
| Edit distance (draft → final) | Meaningfully lower than blank-page baseline | Word-level diff between AI draft and human-approved final |
| Fact-traceability coverage | 100% of factual claims traced to an input field | Automated check in the tool itself |
| Adoption | Used for ≥ 80% of new proposals after a 4-week pilot | Usage log |
| Zero external-send incidents | 0 | Structural — the tool cannot send externally, so this should be true by design; tracked as a sanity check anyway |

## 9. Data Privacy Considerations (India DPDP Act, 2023)

- Beneficiary-level personal data (names, contact details, health/livelihood specifics of individuals served) is explicitly **out of scope for tool input** — proposals reference aggregate programme statistics only ("120 students supported"), never individually identifiable beneficiary data. This is enforced by the input schema simply having no fields for individual beneficiary identifiers.
- All processing happens on data the NGO already controls and has consented to use internally; no new data collection from beneficiaries is introduced by this tool.
- If a hosted LLM API is used, the organisation must confirm the vendor's data-retention terms (no training on submitted data) before entering any real donor or partner-identifying information — this is called out explicitly in the README setup steps, not left implicit.
- Draft outputs are stored locally, not in any third-party cloud storage, keeping partner-facing draft content under the NGO's own control until a human approves it.

## 10. Open Questions for Pilot Phase

- Should confidence flags be shown inline (interrupts reading flow) or as a separate review-mode output (extra step but cleaner draft)? Current design favours a separate review-mode file.
- What is the right minimum input schema — is "budget," "beneficiaries," "programme outcome," and "partner focus area" sufficient, or does proposal quality require more structured input than a lean NGO team will realistically have time to fill in?
