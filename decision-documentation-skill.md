# Decision Documentation Skill

## Overview

This skill documents how clarifying questions, decisions, and thought processes get captured in a project's Notes.md file. Use this workflow to create an auditable record of **why decisions were made**, not just **what decisions were made**.

## When to Use

Use this skill when:
- Claude asks clarifying questions about how to proceed
- Multiple options exist with different tradeoffs
- A decision has significant impact (architecture, deployment, etc.)
- You want to document the reasoning for future reference
- The project involves regulated industries (aviation, healthcare, etc.)

## Workflow

### Step 1: Present Options with Context
Claude presents 2-3 options with:
- What each option does
- Pros/cons of each
- Time/resource cost
- Impact on downstream work

### Step 2: User Chooses
User selects which option to pursue (or asks for clarification)

### Step 3: Add to Notes.md
Once decision is made, add **three sections**:

**A. The Choice** (What you're doing)
```markdown
## Decision: [Topic]

You have two options:

### Option A: [Name]
[Description with flow]

### Option B: [Name]  
[Description with flow]
```

**B. Why This Matters** (Context)
```markdown
### Why This Matters

[Explain impact, constraints, dependencies]
```

**C. Thought Process** (The reasoning)
```markdown
### Thought Process

**Why [chosen option]?**

1. **[First reason]** - [Explanation]
2. **[Second reason]** - [Explanation]
3. **[Third reason]** - [Explanation]

**Conclusion:** [Summary of decision logic]
```

## Example: AeroMed Benchmark Decision

**The Choice:**
- Option A: Run benchmark first (5-10 min) → then Docker
- Option B: Skip benchmark → go straight to Docker

**Why This Matters:**
- Dockerizing locks in a specific model
- Better to choose the right model before containerizing
- 5-10 minutes now saves rework later

**Thought Process:**
1. Lock-in risk — wrong model choice = need to rebuild
2. Data-driven — benchmarks show latency/success tradeoffs
3. Production confidence — auditable decision for regulated industries
4. Alignment — matches system's validation philosophy

## Benefits

| Benefit | Payoff |
|---------|--------|
| **Auditable** | "Why was Mistral chosen?" → Can show benchmark data |
| **Reversible** | Document the logic so changing it later is justified |
| **Teachable** | New team members see decision reasoning |
| **Defendable** | In regulated industries, decisions need justification |
| **Repeatable** | Same pattern applies to other projects |

## Template for Your Projects

Copy this structure to Notes.md whenever you have a significant decision:

```markdown
## Decision: [Topic Name]

### The Choice

**Option A: [Name]**
[Description]

**Option B: [Name]**
[Description]

### Why This Matters

[Context about impact and constraints]

### Thought Process

**Why [chosen option]?**

1. **[Reason]** — [Explanation]
2. **[Reason]** — [Explanation]
3. **[Reason]** — [Explanation]

**Conclusion:** [Summary]

### Decision Made

**Selected:** [Option chosen]  
**Date:** [When decided]  
**Next Step:** [What happens now]
```

## In Practice

This skill works best when:
1. Claude asks "Should we X or Y?"
2. User chooses one
3. I add the decision + reasoning to Notes.md
4. Future readers understand the logic
5. Later changes are justified against the original reasoning

## Key Principles

✅ **Document decisions, not just actions**  
✅ **Explain tradeoffs, not just choices**  
✅ **Show reasoning, not just conclusions**  
✅ **Make decisions auditable for compliance**  
✅ **Enable reversibility with clear logic**  

## Integration Points

This skill pairs well with:
- Architecture documentation
- Project planning decisions
- Technical choices (languages, frameworks, libraries)
- Deployment strategy decisions
- Model/algorithm selection
- Resource allocation decisions

---

**Usage:** Ask Claude to "add this decision to Notes.md with thought process" when making important project choices.

**Created:** 2026-05-21  
**Version:** 1.0  
**Applicable to:** Any software project, especially regulated industries
