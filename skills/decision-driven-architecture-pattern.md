# Decision-Driven Architecture Pattern for Regulated Industries

**A reusable architectural pattern for building auditable, compliance-first systems in aviation, healthcare, and defense.**

## Quick Reference

| Aspect | Pattern |
|--------|---------|
| **Ideal For** | Regulated industries requiring audit trails and decision transparency |
| **Core Pattern** | Hub-and-spoke evaluation layer pulling parallel decision signals |
| **Key Benefit** | Every decision defensible with evidence from all system layers |
| **Compliance** | Supports HIPAA, FDIC, FAA, aviation standards |
| **Scale** | Works for both monolithic and distributed systems |

---

## The Pattern in One Sentence

**Create a central decision layer that simultaneously queries all lower layers (application, reliability, inference) to gather complete information for defensible choices, rather than implementing traditional layered abstraction.**

---

## When to Use This Pattern

✅ **Use this pattern when:**
- Your system serves regulated industries (aviation, healthcare, fintech, defense)
- Decisions must be auditable and defensible to regulators
- You need to explain "why this choice" to compliance teams
- Model selection, feature flags, or critical paths require justification
- Privacy is paramount (offline/air-gapped deployment)
- You have multiple information sources (performance, reliability, correctness)

❌ **Don't use this pattern when:**
- You're building consumer apps without compliance requirements
- Architectural purity is more important than auditability
- Your system has strict layer isolation requirements
- You can't afford the overhead of parallel information gathering

---

## The Problem It Solves

### Traditional Layered Architecture

```
┌─────────────────────────────────┐
│  Presentation Layer             │
│  (User Interface)               │
└────────────┬────────────────────┘
             │ calls
             ↓
┌─────────────────────────────────┐
│  Business Logic Layer           │
│  (Decision Making)              │
└────────────┬────────────────────┘
             │ calls
             ↓
┌─────────────────────────────────┐
│  Data Layer                     │
│  (Persistence)                  │
└─────────────────────────────────┘
```

**Problem:** Business logic can only see what the data layer exposes. When decisions require *complete information* (performance metrics from one layer, correctness from another, reliability from a third), the pure hierarchy doesn't work.

**Regulated Industry Example:**
- Choosing a model for production
- Need: latency (Inference layer), success rate (Application layer), reliability (Telemetry layer)
- Traditional design: Business Logic asks Data Layer → Data Layer asks Inference → slow, incomplete

### Decision-Driven Pattern Solution

```
┌─────────────────────────────────┐
│  DECISION LAYER                 │
│  (Hub: gathers decision signals)│
└───┬───────────┬──────────┬──────┘
    │           │          │
    │ parallel  │ parallel │ parallel
    ↓ queries   ↓ queries  ↓ queries
┌────────────┐┌──────────┐┌──────────┐
│Application││Inference ││Reliability
│Layer      ││Layer     ││Layer (Telem)
└────────────┘└──────────┘└──────────┘
```

**Solution:** Decision layer pulls from *all layers simultaneously*, assembling complete information for defensible choices.

---

## Core Principles

### 1. **Decision Transparency**
Every choice must be documentable:
- What decision was made?
- What data informed it?
- What alternatives were considered?
- What was the rationale?

### 2. **Parallel Information Gathering**
Don't wait for sequential calls—gather all signals at once:
```python
# ❌ Sequential (slow, incomplete)
latency = inference_layer.measure_latency(model)
success = application_layer.test_correctness(model)
reliability = telemetry.check_reliability(model)

# ✅ Parallel (complete, fast)
results = await asyncio.gather(
    inference_layer.measure_latency(model),
    application_layer.test_correctness(model),
    telemetry.check_reliability(model),
)
```

### 3. **Audit Trail as First-Class Citizen**
Logging isn't an afterthought—it's the decision record:
```python
decision = {
    "choice": "mistral",
    "reasoning": "latency 28ms vs llama2 45ms, success 92% vs 88%",
    "timestamp": ISO8601,
    "layer_signals": {
        "inference": {"latency_ms": 28},
        "application": {"success_rate": 0.92},
        "reliability": {"attempts": 50, "failures": 4}
    }
}
# This IS the audit trail
```

### 4. **Privacy by Architecture**
Decision layer should support offline operation:
- No external API calls for decisions
- All information local to system
- Telemetry stays on machine
- No cloud fallbacks

---

## Implementation Pattern

### Layer Structure

**Application Layer**
- Tests correctness on domain tasks
- Returns: success/failure, confidence scores
- Example: Aviation analyzer confirms AD compliance

**Inference Layer**
- Measures performance (latency, token usage)
- Returns: timing metrics, resource usage
- Example: Ollama model latency measurements

**Reliability Layer**
- Tracks consistency and error rates
- Returns: attempt counts, failure patterns, retry success
- Example: DuckDB telemetry store with inference history

**Decision Layer** (The Hub)
- Queries all layers simultaneously
- Combines signals into defensible choices
- Logs decisions with complete justification
- Returns: choice + reasoning

### Code Pattern

```python
class DecisionCoordinator:
    """Decision layer that gathers signals from all lower layers."""
    
    def __init__(self, application, inference, reliability):
        self.application = application
        self.inference = inference
        self.reliability = reliability
    
    async def choose_model(self, task_data):
        """
        Make model selection decision by pulling from all layers.
        
        This is NOT a pure abstraction—it's intentionally tightly coupled
        because decisions require complete information.
        """
        models_to_test = ["llama2", "mistral", "phi"]
        
        # PARALLEL: Gather signals from all layers
        signals = {}
        for model in models_to_test:
            signals[model] = await asyncio.gather(
                # Application layer: Does it work?
                self.application.test_correctness(model, task_data),
                # Inference layer: How fast?
                self.inference.measure_latency(model, task_data),
                # Reliability layer: How consistent?
                self.reliability.get_metrics(model),
            )
        
        # COMBINE: Make defensible choice
        choice = self._select_model(signals)
        
        # LOG: Record decision with complete justification
        self.reliability.log_decision({
            "decision": choice,
            "signals": signals,
            "rationale": self._explain_choice(choice, signals),
            "timestamp": now(),
        })
        
        return choice
    
    def _select_model(self, signals):
        """Select model based on multi-signal analysis."""
        scores = {}
        for model, (correctness, latency, reliability) in signals.items():
            # Weighted scoring across all dimensions
            scores[model] = (
                correctness['confidence'] * 0.4 +  # 40% correctness
                (1000 / latency['ms']) * 0.3 +      # 30% speed
                reliability['success_rate'] * 0.3   # 30% reliability
            )
        return max(scores, key=scores.get)
    
    def _explain_choice(self, choice, signals):
        """Generate audit trail explanation."""
        return {
            "choice": choice,
            "correctness_score": signals[choice][0]['confidence'],
            "latency_ms": signals[choice][1]['ms'],
            "reliability_rate": signals[choice][2]['success_rate'],
            "vs_alternatives": {
                model: signals[model] 
                for model in signals if model != choice
            }
        }
```

### Telemetry Storage Pattern

Store decisions in queryable format (DuckDB, PostgreSQL):

```sql
CREATE TABLE decisions (
    id UUID,
    timestamp ISO8601,
    decision_type VARCHAR,        -- 'model_selection', 'feature_flag', etc.
    choice VARCHAR,               -- 'mistral', 'enable_logging', etc.
    layer_signals JSONB,          -- All signals from each layer
    rationale TEXT,               -- Explanation
    outcome VARCHAR,              -- 'success', 'failure', 'pending'
    compliance_review_required BOOL
);
```

This table becomes:
- Audit trail for regulators
- Input for continuous improvement
- Evidence for decisions in disputes

---

## How AeroMed Implements This

### Real Example: Model Selection

**Decision to Make:** Which LLM should we containerize for production?

**The Three Signals:**

1. **Application Layer** (Aviation & Healthcare Analyzers)
   - "Does it correctly extract maintenance logs?"
   - "Does it accurately identify medication issues?"
   - Returns: success/failure on realistic test cases

2. **Inference Layer** (Ollama Client)
   - "How fast does inference complete?"
   - "What's the p95 latency?"
   - Returns: timing metrics

3. **Reliability Layer** (TelemetryStore)
   - "How many attempts before success?"
   - "What's the failure rate?"
   - Returns: consistency metrics

**The Hub** (EvaluationCoordinator)
```python
coordinator = EvaluationCoordinator(model="mistral")
# Inside __init__: 
#   ✓ Test with AviationAnalyzer (correctness)
#   ✓ Measure with OllamaClient (latency)
#   ✓ Check with TelemetryStore (reliability)

result = await coordinator.run_aviation_task("extract_maintenance_log", data)
# Returns: {success, latency_ms, attempts, decision_metadata}
```

**The Audit Trail** (Stored in DuckDB)
```json
{
  "timestamp": "2026-05-22T14:30:00Z",
  "decision": "containerize mistral",
  "reasoning": "28ms latency vs llama2's 45ms, 92% vs 88% success rate",
  "signals": {
    "application": {"success": 46, "failures": 4},
    "inference": {"latency_ms": 28.5, "p95_ms": 42.0},
    "reliability": {"attempts": 50, "retry_success": 0.94}
  }
}
```

This becomes the production audit trail—why this specific model was chosen.

---

## Anti-Patterns to Avoid

### ❌ Anti-Pattern 1: Ignoring Coupling
```python
# BAD: Pretend there's clean layering
class Model:
    def select(self):
        # Only looks at one layer!
        return self.inference.choose_fastest()
```

**Problem:** Ignores correctness and reliability. Regulators will ask "why didn't you test if it works?"

**Fix:** Embrace coupling. Document it as intentional.

### ❌ Anti-Pattern 2: Informal Decision Logging
```python
# BAD: No structured record
if model_choice == "mistral":
    print("Chose mistral because it's fast")  # Not auditable!
```

**Problem:** Regulators need queryable, structured evidence.

**Fix:** Log decisions as structured data to DuckDB/PostgreSQL.

### ❌ Anti-Pattern 3: Sequential Evaluation
```python
# BAD: Layers call each other sequentially
result = application.check(model)  # Wait for result
latency = inference.measure(model)  # Then measure
reliability = telemetry.check(model)  # Then check
```

**Problem:** Slow and loses parallelism. 30 second evaluation = 3x slower.

**Fix:** Use `asyncio.gather()` or thread pools for parallel pulls.

### ❌ Anti-Pattern 4: Decisions Without Context
```python
# BAD: No consideration of alternatives
return fastest_model
```

**Problem:** "Why not the second-fastest?" Answer needed for compliance.

**Fix:** Document all alternatives and why they were rejected.

---

## Compliance Framework Integration

### For Aviation (FAA)
Decision-driven architecture supports:
- **Airworthiness:** Every AD compliance decision documented
- **Maintenance:** Every part recommendation justified
- **Safety:** Model reliability verified before deployment

### For Healthcare (HIPAA)
Decision-driven architecture supports:
- **Accuracy:** Test correctness before clinical use
- **Auditability:** Every medication extraction logged
- **Privacy:** Offline/air-gapped, no external APIs

### For Finance (FDIC)
Decision-driven architecture supports:
- **Defensibility:** Every lending decision traceable
- **Reproducibility:** Same data → same decision (TEMPERATURE=0.0)
- **Regulability:** Complete decision history for examination

---

## Implementing for Your Domain

### Step 1: Identify Decision Points
What choices does your system make?
- Model selection?
- Feature flags?
- Resource allocation?
- Risk classification?

### Step 2: Define Signal Sources
What information is needed for each decision?

| Decision | Signal 1 | Signal 2 | Signal 3 |
|----------|----------|----------|----------|
| Model selection | Correctness (App) | Latency (Inference) | Reliability (Telemetry) |
| Feature flag | User metrics (App) | Performance (Inference) | Stability (Reliability) |
| Risk score | Domain rules (App) | Historical data (Reliability) | — |

### Step 3: Build Decision Coordinator
```python
class YourDecisionCoordinator:
    def __init__(self, app_layer, inference_layer, reliability_layer):
        self.app = app_layer
        self.inference = inference_layer
        self.reliability = reliability_layer
    
    async def make_decision(self, context):
        # Gather signals in parallel
        signals = await asyncio.gather(
            self.app.evaluate(context),
            self.inference.evaluate(context),
            self.reliability.evaluate(context),
        )
        
        # Combine into choice
        choice = self.combine_signals(signals)
        
        # Log with justification
        self.reliability.log_decision({
            "choice": choice,
            "signals": signals,
            "context": context,
            "timestamp": now(),
        })
        
        return choice
```

### Step 4: Set Up Audit Trail Storage
```python
# DuckDB example
import duckdb

conn = duckdb.connect('audit_trail.duckdb')
conn.execute("""
    CREATE TABLE decisions (
        id INTEGER PRIMARY KEY,
        timestamp TIMESTAMP,
        decision_type VARCHAR,
        choice VARCHAR,
        signals JSON,
        rationale VARCHAR
    )
""")
```

### Step 5: Document Decision Rationale
Every decision needs:
- ✅ What was chosen?
- ✅ Why? (evidence from signals)
- ✅ What alternatives? (and why rejected)
- ✅ Who decided? (system or user)
- ✅ When? (timestamp for audit)

---

## Testing Decision-Driven Systems

### 1. Correctness Testing
```python
def test_decision_correctness():
    """Test that decisions are correct, not just fast."""
    coordinator = DecisionCoordinator(...)
    choice = coordinator.choose_model(aviation_test_data)
    
    # Verify choice actually works on domain tasks
    assert choice in ["llama2", "mistral", "phi"]
    assert coordinator.verify_choice(choice, aviation_test_data)
```

### 2. Audit Trail Testing
```python
def test_decisions_are_logged():
    """Verify decisions are logged with full justification."""
    coordinator = DecisionCoordinator(...)
    choice = coordinator.choose_model(data)
    
    # Query audit trail
    decision_record = coordinator.reliability.get_decision(choice)
    assert decision_record['signals'] is not None
    assert decision_record['rationale'] is not None
    assert decision_record['timestamp'] is not None
```

### 3. Reproducibility Testing
```python
def test_decisions_are_reproducible():
    """Same data → same decision (important for compliance)."""
    coordinator = DecisionCoordinator(temperature=0.0)  # Deterministic
    
    choice1 = coordinator.choose_model(test_data)
    choice2 = coordinator.choose_model(test_data)  # Identical input
    
    assert choice1 == choice2  # Must be identical
```

### 4. Signal Completeness Testing
```python
def test_all_signals_gathered():
    """Verify parallel evaluation actually queries all layers."""
    coordinator = DecisionCoordinator(
        app=MockAppLayer(),
        inference=MockInferenceLayer(),
        reliability=MockReliabilityLayer(),
    )
    
    choice = coordinator.choose_model(data)
    
    # All layers should have been queried
    assert coordinator.app.was_queried
    assert coordinator.inference.was_queried
    assert coordinator.reliability.was_queried
```

---

## Performance Considerations

### Latency Trade-offs

**Parallel Evaluation Overhead:**
- Single model test: ~100ms (if sequential)
- 3 models × 3 signals = 9 queries
- Parallel: 3 × 100ms (round-trips) = 100ms × 3 models = ~300ms total
- Sequential: 9 × 100ms = 900ms

**Optimization:** Batch queries at layer level to reduce round-trips.

### Memory Usage

Decision logs grow over time. Strategies:
- Archive old decisions to cold storage (S3, tape)
- Keep recent decisions in hot DuckDB
- Index by timestamp for quick queries

### Scalability

For high-volume decisions:
- Use connection pools for telemetry writes
- Async logging to avoid blocking
- Consider event streaming (Kafka) for decision events

---

## Lessons Learned from AeroMed

### What Worked

✅ **Parallel signal gathering** kept evaluation latency under control  
✅ **Explicit decision logging** made model selection defensible  
✅ **Separate reliability layer** enabled telemetry without coupling to business logic  
✅ **Async/await pattern** made parallel pulls elegant and readable  

### What Required Adjustment

⚠️ **Initial layered design was aspirational** — actual system needed hub-and-spoke  
⚠️ **Decision documentation isn't free** — requires thoughtful schema design  
⚠️ **Privacy constraints limited external validation** — had to build internal validators  

### Key Insight

**The "paradox" between documented hierarchy and actual implementation is intentional.** For regulated industries, the ability to answer "why this decision" matters more than architectural purity.

---

## Replicating This Pattern

### Checklist for Your Project

- [ ] Identify decision points in your system
- [ ] Define 3-5 signal sources (application, performance, reliability)
- [ ] Build decision coordinator class with parallel evaluation
- [ ] Implement audit trail storage (DuckDB/PostgreSQL/etc.)
- [ ] Add decision logging with full justification
- [ ] Test correctness, auditability, reproducibility
- [ ] Document why each layer contributes to decisions
- [ ] Prepare for compliance review (export audit trails)

### Template Files

Use these to get started:

1. **coordinator_template.py** — Decision coordinator skeleton
2. **telemetry_schema.sql** — Audit trail table definitions
3. **decision_tests.py** — Test patterns for decision systems
4. **compliance_query_examples.sql** — Useful audit queries

---

## Further Reading

- **HIPAA Decision Logging:** 45 CFR § 164.312(b) — Audit Controls
- **FAA Design Standards:** DO-178C (Software Considerations)
- **Decision Documentation:** IEEE 42010 - Architecture Documentation
- **Microservices:** Newman - "Building Microservices" (Ch. 4 - Integration)

---

## Related Patterns

- **Event Sourcing** — Record all decisions as events
- **CQRS** — Separate decision command from query for auditability
- **Strangler Fig** — Migrate to decision-driven gradually
- **Circuit Breaker** — Handle reliability signals gracefully

---

## Questions & Answers

**Q: Isn't this just tight coupling?**
A: Yes, intentionally. In regulated industries, auditability beats abstraction. Document why.

**Q: What if one layer is slow?**
A: Parallelize! `asyncio.gather()` waits for slowest, not sum of all.

**Q: How do we version decisions?**
A: Store schema version in audit trail. Evolve schema gradually, backfill if needed.

**Q: Can we A/B test decisions?**
A: Yes! Run two coordinators, log both choices, compare outcomes over time.

**Q: How long should we keep audit trails?**
A: Regulatory guidance varies. Healthcare: 6 years. Aviation: indefinite. Check your domain.

---

**Pattern Version:** 1.0  
**Last Updated:** 2026-05-22  
**Status:** Production-tested in AeroMed  
**Domains:** Aviation, Healthcare, Finance  
**License:** Reusable across projects
