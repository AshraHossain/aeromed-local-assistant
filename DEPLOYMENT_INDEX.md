# AeroMed Deployment Index

**Complete guide to deploying AeroMed in development, production, and air-gapped environments.**

## 🚀 Quick Navigation

Choose your scenario:

| Scenario | Time | Guide | Scripts |
|----------|------|-------|---------|
| **I want to test locally** | 5 min | [QUICKSTART.md](./QUICKSTART.md#scenario-1-local-development) | `start-deployment.sh` |
| **I need to deploy to isolated environment** | 15 min | [DEPLOYMENT.md](./DEPLOYMENT.md#production-deployment-air-gapped) | `prepare-models.sh` + `start-deployment.sh` |
| **I'm setting up production** | 30 min | [DEPLOYMENT.md](./DEPLOYMENT.md) + [QUICKSTART.md](./QUICKSTART.md#scenario-3-production-with-custom-configuration) | All scripts |
| **Something's broken** | 5 min | [DEPLOYMENT.md](./DEPLOYMENT.md#troubleshooting) | `diagnostics.sh` |
| **I want to understand the architecture** | 20 min | [ARCHITECTURE_INSIGHTS.md](./ARCHITECTURE_INSIGHTS.md) | — |

---

## 📚 Documentation Map

### Entry Points
- **[QUICKSTART.md](./QUICKSTART.md)** - Start here for common scenarios (5-10 min read)
- **[DEPLOYMENT.md](./DEPLOYMENT.md)** - Complete reference (30 min read)
- **[ARCHITECTURE_INSIGHTS.md](./ARCHITECTURE_INSIGHTS.md)** - How AeroMed works (20 min read)

### Scripts
- **[scripts/README.md](./scripts/README.md)** - Detailed script documentation
  - `prepare-models.sh` - Pre-pull models for air-gapped deployment
  - `start-deployment.sh` - Start Docker deployment with validation
  - `diagnostics.sh` - Collect logs and system info for troubleshooting
  - `.env.example` - Environment configuration template

### Docker
- **Dockerfile** - Production image definition
- **docker-compose.yml** - Multi-service orchestration
- **.env.example** - Configuration template

---

## 🎯 Deployment Paths

### Path 1: Local Development (5 minutes)

```
1. Read: QUICKSTART.md (Scenario 1)
2. Run: ./scripts/start-deployment.sh
3. Test: curl http://localhost:8000/health
4. View: docker-compose logs -f
```

**Output:** Running API server on port 8000 with local models.

**Best for:** Testing, debugging, development.

---

### Path 2: Air-Gapped Production (30 minutes)

**Phase 1 - Internet-Connected Machine:**
```
1. Read: DEPLOYMENT.md > Production Deployment
2. Run: ./scripts/prepare-models.sh
3. Verify: ollama list
```

**Phase 2 - Air-Gapped Machine:**
```
1. Copy: aeromed/ directory (includes cached models)
2. Run: ./scripts/start-deployment.sh
3. Test: curl http://localhost:8000/health
4. Verify: docker-compose ps (all healthy)
```

**Output:** Isolated AeroMed instance with zero internet access.

**Best for:** Regulated environments (aviation, healthcare, defense).

---

### Path 3: Production with Monitoring (45 minutes)

```
1. Read: DEPLOYMENT.md > Complete Reference
2. Create: .env file with production settings
3. Run: ./scripts/start-deployment.sh --env-file .env
4. Monitor: docker-compose logs --follow
5. Backup: docker cp aeromed-api:/app/.telemetry ./backup
6. Test: docker exec aeromed-api python benchmark_models.py
```

**Output:** Production-grade deployment with monitoring and audit trails.

**Best for:** Enterprise deployments with compliance requirements.

---

## 📋 Pre-Deployment Checklist

Before deploying, verify:

- [ ] Docker and docker-compose installed
- [ ] 15GB free disk space (for models)
- [ ] 4GB RAM available
- [ ] Port 8000 available (or configure in docker-compose.yml)
- [ ] Port 11434 available (for Ollama)
- [ ] For air-gapped: models pre-pulled on staging machine
- [ ] For production: environment variables configured (.env file)
- [ ] For monitoring: telemetry directory writable

---

## 🔧 Common Commands

### Get Started
```bash
./scripts/start-deployment.sh          # Start deployment
docker-compose ps                       # Check status
curl http://localhost:8000/health       # Test API
```

### Monitor & Debug
```bash
docker-compose logs --follow            # Stream logs
./scripts/diagnostics.sh                # Collect diagnostics
docker exec aeromed-api bash            # Shell into API
```

### Manage Services
```bash
docker-compose down                     # Stop
docker-compose restart                  # Restart
docker-compose logs aeromed-api         # API logs only
docker exec aeromed-ollama ollama list  # Show models
```

### Test & Verify
```bash
docker exec aeromed-api python benchmark_models.py  # Benchmark all models
curl -X POST http://localhost:8000/analyze/aviation/maintenance \
  -H "Content-Type: application/json" \
  -d '{"maintenance_log": "..."}' # Test API
```

---

## 🐛 Troubleshooting Workflow

1. **Services not healthy?**
   ```bash
   docker-compose ps          # Check status
   docker-compose logs        # View all logs
   ```

2. **API unreachable?**
   ```bash
   curl http://localhost:8000/health
   docker exec aeromed-api curl http://localhost:8000/health
   docker-compose logs aeromed-api
   ```

3. **Models not loading?**
   ```bash
   docker exec aeromed-ollama ollama list
   docker-compose logs ollama
   ```

4. **Still stuck?**
   ```bash
   ./scripts/diagnostics.sh
   cat aeromed-diagnostics-*/SUMMARY.txt
   ```

**Full troubleshooting guide:** See [DEPLOYMENT.md > Troubleshooting](./DEPLOYMENT.md#troubleshooting)

---

## 📊 What Gets Deployed

**Docker Containers:**
- `aeromed-ollama` - LLM inference engine (port 11434)
- `aeromed-api` - REST API server (port 8000)

**Volumes:**
- `ollama-models` - Cached LLM models (~12GB)
- `aeromed-data` - API databases
- `aeromed-telemetry` - Metrics and audit logs

**Network:**
- `aeromed-network` - Isolated docker network (services communicate internally)

---

## 🔐 Security Notes

**Air-Gapped Benefits:**
- No cloud dependencies
- No internet required after startup
- All data stays local
- Perfect for regulated environments

**Network Isolation:**
- Services on private docker network
- No host network exposure
- Port access restricted to localhost by default

**Audit Trails:**
- All inferences logged to DuckDB
- Telemetry collected in `/app/.telemetry/`
- Timestamps and decisions recorded

**Configuration:**
- Use `AEROMED_TEMPERATURE=0.0` for reproducibility
- Environment variables define behavior
- No hardcoded secrets

---

## 📈 Performance Tuning

**For Development:**
- Fast startup preferred
- More verbose logging helpful
- Default settings (info level, 500 tokens)

**For Production:**
- Balanced performance/latency
- Clean logs (info level)
- Tuned token limits per workload

**For Regulated Industries:**
- Deterministic responses (`TEMPERATURE=0.0`)
- Comprehensive logging
- Audit trail preservation

**See:** [DEPLOYMENT.md > Performance Tuning](./DEPLOYMENT.md#performance-tuning)

---

## 🎓 Understanding AeroMed

**Want to understand how it works?**

1. **Architecture Overview:** [ARCHITECTURE_INSIGHTS.md](./ARCHITECTURE_INSIGHTS.md)
2. **Decision Framework:** See "Decision Documentation Framework" in Notes.md
3. **Model Comparison:** Run `docker exec aeromed-api python benchmark_models.py`
4. **Code Structure:** See `src/` directory

---

## 📞 Support Matrix

| Question | Answer | Where |
|----------|--------|-------|
| "How do I deploy locally?" | Use QUICKSTART Path 1 | [QUICKSTART.md](./QUICKSTART.md) |
| "How do I deploy air-gapped?" | Use QUICKSTART Path 2 | [DEPLOYMENT.md](./DEPLOYMENT.md) |
| "What environment variables exist?" | Reference table | [DEPLOYMENT.md](./DEPLOYMENT.md#available-environment-variables) |
| "How do I test the API?" | Use curl examples | [QUICKSTART.md](./QUICKSTART.md#api-testing-cheat-sheet) |
| "What's wrong?" | Run diagnostics | `./scripts/diagnostics.sh` |
| "How does the architecture work?" | Design overview | [ARCHITECTURE_INSIGHTS.md](./ARCHITECTURE_INSIGHTS.md) |
| "What are the scripts?" | Script reference | [scripts/README.md](./scripts/README.md) |

---

## 🚦 Deployment Status Flow

```
START
  ↓
[Read QUICKSTART.md]
  ↓
[Choose Scenario]
  ├─→ Local Dev → ./scripts/start-deployment.sh
  ├─→ Air-Gapped → prepare-models.sh → copy → start-deployment.sh
  └─→ Production → create .env → start-deployment.sh
  ↓
[Verify Health]
  ├─→ Healthy? → ✓ COMPLETE
  └─→ Unhealthy? → ./scripts/diagnostics.sh → review → fix → restart
```

---

## 📝 File Structure

```
aeromed-local-assistant/
├── QUICKSTART.md .................. Entry point for common scenarios
├── DEPLOYMENT.md .................. Complete deployment reference
├── DEPLOYMENT_INDEX.md ............ This file
├── ARCHITECTURE_INSIGHTS.md ........ How AeroMed works
├── docker-compose.yml ............. Multi-service orchestration
├── Dockerfile ..................... Production image definition
├── .env.example ................... Configuration template
├── scripts/
│   ├── README.md .................. Script documentation
│   ├── prepare-models.sh .......... Pre-pull models
│   ├── start-deployment.sh ........ Deploy with validation
│   ├── start-deployment.bat ....... Windows deployment
│   └── diagnostics.sh ............. Troubleshooting collector
├── src/
│   ├── inference/ ................. LLM integration
│   ├── application/ ............... Vertical-specific logic
│   ├── reliability/ ............... Telemetry & resilience
│   └── evaluation/ ................ Benchmarking & decisions
└── tests/
    └── test_api.py ................ API test suite
```

---

## ⏱️ Expected Timelines

| Activity | Time | Notes |
|----------|------|-------|
| Initial setup | 2 min | Pull models once |
| Local deployment | 1 min | Subsequent startups |
| Air-gapped prep | 10 min | Internet-connected machine |
| Air-gapped deploy | 1 min | Already cached |
| Health verification | 30 sec | curl command |
| Benchmarking | 5-10 min | Full model test suite |
| Diagnostics collection | 2 min | troubleshooting only |

---

## 🎯 Next Steps

1. **Choose your scenario:** [QUICKSTART.md](./QUICKSTART.md)
2. **Run the deployment:** Use appropriate script from [scripts/](./scripts/)
3. **Test the API:** Use curl examples from [QUICKSTART.md](./QUICKSTART.md#api-testing-cheat-sheet)
4. **Understand the system:** Read [ARCHITECTURE_INSIGHTS.md](./ARCHITECTURE_INSIGHTS.md)
5. **Deploy to production:** Follow [DEPLOYMENT.md](./DEPLOYMENT.md)
6. **Monitor and maintain:** Use [scripts/diagnostics.sh](./scripts/diagnostics.sh) regularly

---

## 📚 Document Navigation

- **For newcomers:** Start with [QUICKSTART.md](./QUICKSTART.md)
- **For operators:** Use [DEPLOYMENT.md](./DEPLOYMENT.md)
- **For engineers:** Read [ARCHITECTURE_INSIGHTS.md](./ARCHITECTURE_INSIGHTS.md)
- **For scripts:** See [scripts/README.md](./scripts/README.md)
- **For support:** Run `./scripts/diagnostics.sh`

---

**Last Updated:** May 22, 2024

**Version:** AeroMed 0.1.0

**Status:** Production-ready for air-gapped deployment in regulated environments
