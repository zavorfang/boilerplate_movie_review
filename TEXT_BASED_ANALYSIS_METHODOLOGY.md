# Text-Based Analysis Methodology

> **Purpose:** This document captures the methodology, workflow, and architectural decisions for using text-based evidence (via NotebookLM) rather than direct visual observation for the movie analysis pipeline.

---

## 1. Adapted Pipeline Methodology

### Core Adaptation: Text-Based Evidence Analysis

The original `movie_analysis_pipeline_blueprint.md` was designed for a **vision LLM** that directly observes the film. If vision capabilities are unavailable or too token-intensive, the pipeline can be adapted to work entirely from **text-based evidence sources**: scripts, beat sheets, BTS materials, VFX breakdowns, critical analyses, interviews, and video essays.

The adapted rubric for this approach lives at: `resources/adapted_pipeline_rubric.md`

### Key Differences from Original Blueprint
- **No vision LLM stages (1.1, 1.2)** — Chunk analysis of video is replaced by NotebookLM deep research
- **Stage 0.1 is the backbone** — Deep research via NotebookLM replaces direct film observation as the primary evidence source
- **Stages 3.5, 3.6 can be collapsed** — Instead of multi-run arbitration and human review, NotebookLM's research produces a single comprehensive evidence base that feeds directly into scoring. (Though they can still be used if multiple agents/models are running).

---

## 2. NotebookLM Workflow

### The Research Engine

NotebookLM serves as the primary research engine, replacing direct film observation. The workflow:

```
1. notebook_create  → Create a notebook per film
2. source_add       → Add web URLs (reviews, analyses, BTS docs) as sources
3. research_start   → Trigger deep research on the notebook's sources
4. research_import  → Import the research findings back (⚠️ see timeout issue below)
5. note_create      → Inject Canon Bible + Adapted Rubric as notes (NOT sources)
6. chat_configure   → Set system prompt to enforce calibration rules
7. chat_ask         → Query for each analysis stage
8. Extract results  → Parse chat responses into stage output files
```

### Critical: Notes vs Sources

- **Sources** = external documents NotebookLM researches (web URLs, articles, reviews)
- **Notes** = internal reference documents visible to the chat model

The **Canon Bible** and **Adapted Rubric** must be injected as **notes**, NOT sources. This ensures they're treated as authoritative reference material rather than research subjects. If added as sources, NotebookLM would try to "research" them rather than use them as the analytical framework.

### The `research_import` Timeout Issue

The `research_import` MCP call frequently times out on the client side, but **the operation succeeds asynchronously on the server**. When you get a timeout error:
1. Do NOT retry immediately
2. Wait ~30 seconds
3. Call `research_status` to check — it will show as complete
4. Proceed with the workflow as normal

### Auth Token Expiry Pattern

NotebookLM auth tokens expire periodically. Symptoms:
- Status code 16 errors on any NotebookLM MCP call
- `UNAUTHENTICATED` error messages

**Fix:** Run `notebooklm login` in the terminal to refresh the token.

---

## 3. Scoring System

### Weight Distribution (Suggested)

| Dimension | Weight |
|-----------|--------|
| Screenplay & Story Structure | 22% |
| Direction & Cohesion | 18% |
| Character & Performance | 18% |
| Cinematography & Visual Design | 12% |
| Sound & Score | 8% |
| Originality & Thematic Depth | 7% |
| Technical Production Quality | 5% |
| Source Material Fidelity | 10% |
| **Total** | **100%** |

### Calibration System (Anti-Sycophancy)

These rules apply to EVERY stage and EVERY dimension without exception:

1. **Default assumption: 3–4/10 (mediocre).** Every dimension starts here. Work upward ONLY with cited evidence.
2. **5 = competent.** The film cleared the basic professional bar. This is NOT praise.
3. **6–7 = good.** Before awarding: "This exceeds competence because [specific evidence]." If you cannot complete the sentence, the score stays at 5.
4. **8–9 = excellent.** Before awarding: "This would be referenced in a serious discussion of the craft because [specific evidence]." If you cannot complete it, the score is not 8–9.
5. **10 = do not award. Ever.**
6. **Anti-sycophancy:** Do not open with positives. Do not balance negatives with positives unless they genuinely clear the 6+ bar. Banned phrases: "solid," "serviceable," "respectable," "despite its flaws."
7. **Evidence-first:** Every claim must cite a specific source document. Unsupported claims are marked [UNSOURCED] and excluded from scoring.

### Tier Mapping

| Tier | Score Range | Meaning |
|------|-------------|---------|
| S | 8.0 – 10.0 | Exceptional / Masterclass |
| A | 7.0 – 7.9 | Excellent |
| B | 5.5 – 6.9 | Good / Competent |
| C | 4.0 – 5.4 | Mediocre / Below Average |
| D | 2.0 – 3.9 | Poor |
| F | 0 – 1.9 | Failure |

---

## 4. Key Architectural Decisions

### Decision 1: Delegate Research to NotebookLM
**Rationale:** Agent token budgets are limited. NotebookLM can ingest dozens of web sources and synthesize findings without consuming the agent's context window. The agent's role is to orchestrate, extract, and score — not to read every review.

### Decision 2: Era-Appropriate Evaluation (Temporal Equalization)
Technical craft should be judged against the standards of the film's release year, not against today's technology. A 2002 film's VFX are compared to 2002 standards. This prevents temporal bias. (See Stage 4C in the Pipeline Blueprint).
