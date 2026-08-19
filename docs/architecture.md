# Architecture

```
 structured input (YAML/JSON)
          |
          v
  +----------------+      fails validation      +--------------------------+
  |  validate_input |------------------------->  | print warnings, continue |
  +----------------+                             | (does not block — a     |
          |  passes                              |  human decides whether  |
          v                                       |  to proceed anyway)     |
  +----------------+                             +--------------------------+
  |  build_prompt   |
  +----------------+
          |
          v
  +--------------------+     no ANTHROPIC_API_KEY     +----------------+
  |  live generation    |----------------------------> | demo_output()  |
  |  (Anthropic API)    |                               | deterministic |
  +--------------------+                               +----------------+
          |                                                     |
          +---------------------+  <----------------------------+
                                 v
                    +--------------------------+
                    | fact_traceability_check  |
                    +--------------------------+
                                 |
                                 v
              +-----------------------------------+
              | write watermarked draft (.txt)     |
              | write review-mode report (.json)   |
              +-----------------------------------+
```

## Design decisions and why

**Why the tool never sends anything.** This is not a UI restriction that could be worked around — the script has no email/API-send code path at all. The PRD calls the review gate a "structural constraint, not a policy one" (Section 6); this is what that means concretely: you cannot accidentally ship a feature later that skips the review step, because there's nothing to skip to.

**Why demo mode exists as a first-class path, not just a test stub.** A reviewer of this repo (a recruiter, a hiring manager, a teammate) shouldn't need an API key to see what the tool does. Demo mode is deterministic and rule-based specifically so `samples/expected_output/` can be committed and trusted as representative — running the same command should always reproduce the same file.

**Why validation warnings don't block execution.** PRD.md Section 6 emphasises human control throughout. A program officer might have a legitimate reason to draft against slightly imperfect data (e.g., checking early framing before final budget sign-off) — the tool's job is to make the gap visible, not to make the decision for her. This is a deliberate difference from a hard validation error.

**Why fact-traceability is a simple string match, not an LLM-graded check.** An LLM grading its own sibling LLM's output for correctness has an obvious circularity problem, and would make the check as unreliable as the thing it's checking. A plain string match is a much weaker check, but it's a check whose failure mode is well understood (misses paraphrases) rather than an unknown one — that trade-off is documented explicitly in the README's Known Limitations section rather than hidden.
