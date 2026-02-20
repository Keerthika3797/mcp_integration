# RAG Quick Reference

**Quick commands for using RAG (Retrieval-Augmented Generation) in this project.**

## 🚀 Quick Start

### 1. Record a Flow
```powershell
python -m app.recorder.run_playwright_recorder_v2 --url "https://example.com" --timeout 60
```
Output: `app/generated_flows/<flow_name>.refined.json`

### 2. Ingest into Vector DB (RAG)
```powershell
python -m app.ingest_refined_flow --file "app\\generated_flows\\my_flow.refined.json" --flow-name "Create Supplier"
```
✅ Flow steps are now embedded and searchable via semantic search

### 3. Query with RAG
```powershell
# Semantic search
python -m app.core.vector_db query "create supplier" --top-k 10

# List all flows
python -m app.core.vector_db list --limit 50
```

### 4. Generate Test Script (RAG-powered)
```powershell
# Via API (RAG runs automatically)
curl -X POST http://localhost:8001/api/generate/preview \\
  -H "Content-Type: application/json" \\
  -d '{"scenario": "Create Supplier", "framework": "playwright"}'
```

## 📊 RAG Search Strategies

### Exact Match (Fastest)
When you know the **exact flow name**:
```python
# AgenticScriptAgent uses this automatically
vector_db.list_where(
    where={"type": "recorder_refined", "flow_slug": "create-supplier"},
    limit=256
)
```
⚡ **~10ms** | **100% precision** if flow exists

### Semantic Search (Smartest)
When you have a **fuzzy description**:
```python
vector_db.query_where(
    query="automation script for creating new supplier",
    where={"type": "recorder_refined"},
    top_k=50
)
```
🧠 **~100-200ms** | **High recall**, finds similar flows

### Disk Fallback (Compatibility)
When vector DB is **empty** or **not ingested**:
```python
_load_refined_flow_from_disk(slug_variants, name_variants)
```
💾 **~50-100ms** | **Backward compatible** with JSON files

## 🎯 Common Tasks

### Task: Ingest All Flows at Once
```powershell
# Windows PowerShell
Get-ChildItem app\\generated_flows\\*.refined.json | ForEach-Object {
    python -m app.ingest_refined_flow --file $_.FullName --flow-name $_.BaseName
}
```

### Task: Re-ingest a Flow (Update)
```powershell
# Deletes old version and re-ingests
python -m app.ingest_refined_flow --file "app\\generated_flows\\my_flow.refined.json" --flow-name "Create Supplier"
```
✅ Old embeddings are automatically replaced

### Task: Delete a Flow from Vector DB
```powershell
python -m app.core.vector_db delete --source "recorder_refined"
```
⚠️ Deletes **all** ingested flows. To delete one flow, re-ingest without that file.

### Task: Check Vector DB Status
```powershell
# Count documents
python -m app.core.vector_db list --limit 10000 | python -c "import sys, json; print(f'Total: {len(json.load(sys.stdin)[\"results\"])} documents')"

# List flows
python -m app.core.vector_db list --limit 50
```

## 🔍 Search Examples

### Example 1: Find Login Flows
```powershell
python -m app.core.vector_db query "user login authentication" --top-k 5
```
**Returns:** Steps from flows containing login/authentication actions

### Example 2: Find Create/Add Flows
```powershell
python -m app.core.vector_db query "create new record add item" --top-k 10
```
**Returns:** Steps from flows that create/add new entities

### Example 3: Find Specific Action Type
```powershell
python -m app.core.vector_db query "fill form fields enter data" --top-k 8
```
**Returns:** Steps with "fill" or "type" actions

## 🛠️ Configuration

### Environment Variables (.env)
```bash
# Vector DB path
VECTOR_DB_PATH=./vector_store

# RAG settings
RAG_TOP_K=50                # Max results per search
RAG_MIN_SCORE=6.0           # Minimum relevance threshold
RAG_RERANK_ENABLED=true     # Enable reranking
PREVIEW_MAX_STEPS=unlimited # Show all steps
```

### Tuning for Better Results

**For Exact Matching:**
- Use precise flow names: "Create Supplier" not "supplier flow"
- Keep slug format consistent: `create-supplier`
- Ingest with exact flow names

**For Semantic Matching:**
- Include rich descriptions in scenario queries
- Use action verbs: "click", "fill", "navigate", "verify"
- Mention expected outcomes

**For Performance:**
- Reduce `top_k` to 20-50 for most scenarios
- Enable exact metadata search when possible
- Ingest only relevant flows (avoid noise)

## 📚 How It Works

### RAG Pipeline
```
┌─────────────────────────────────────────────────────────────┐
│  1. RECORD → 2. INGEST → 3. EMBED → 4. QUERY → 5. GENERATE │
└─────────────────────────────────────────────────────────────┘

1. Record: Browser actions → .refined.json
2. Ingest: Parse .refined.json → Vector DB
3. Embed: Generate 384-dim embeddings (sentence-transformers)
4. Query: Semantic search → Retrieve relevant steps
5. Generate: LLM (Copilot) + Retrieved context → Test script
```

### Hybrid Search Flow
```
User Query: "Create Supplier"
      ↓
1. Try Exact Match (flow_slug="create-supplier")
      ↓ (if found)
   Return steps ✅
      ↓ (if not found)
2. Try Semantic Search (embedding similarity)
      ↓
   Post-filter by slug/name variants
      ↓
   Rerank by relevance score
      ↓ (if found)
   Return reranked steps ✅
      ↓ (if not found)
3. Fallback to Disk (load .refined.json)
      ↓
   Return disk steps ✅ or Empty []
```

### Reranking Scores
| Match Type | Weight | Example |
|------------|--------|---------|
| Action keyword | 2.0 | "click save" → action: "Click" |
| Navigation text | 3.0 | "login button" → navigation: "Login" |
| Data field | 1.5 | "enter email" → data: "user@example.com" |
| Expected result | 1.0 | "success" → expected: "Saved successfully" |

**Higher score = More relevant**

## 🐛 Troubleshooting

### Issue: "No results from semantic search"
**Cause:** Vector DB is empty or flow not ingested

**Solution:**
```powershell
# Ingest the flow first
python -m app.ingest_refined_flow --file "app\\generated_flows\\my_flow.refined.json" --flow-name "My Flow"

# Verify ingestion
python -m app.core.vector_db list --limit 10
```

### Issue: "Irrelevant steps retrieved"
**Cause:** Semantic search found conceptually similar but wrong flows

**Solutions:**
1. Use exact flow names for precise matching
2. Increase `RAG_MIN_SCORE` threshold
3. Provide more specific scenario descriptions
4. Check flow naming consistency

### Issue: "Slow RAG retrieval (> 500ms)"
**Cause:** Large vector DB or high `top_k`

**Solutions:**
1. Reduce `top_k` to 20-50
2. Use exact metadata search (provide exact flow names)
3. Clean up unused flows from vector DB

### Issue: "Duplicate steps in results"
**Cause:** Same flow ingested multiple times

**Solution:**
```powershell
# Re-ingest to replace old version
python -m app.ingest_refined_flow --file "app\\generated_flows\\my_flow.refined.json" --flow-name "My Flow"
```
✅ Old entries are automatically deleted before re-ingestion

## 📖 Related Docs

- **[RAG_ARCHITECTURE.md](RAG_ARCHITECTURE.md)** - Complete RAG implementation details
- **[COPILOT_DIRECT_SDK.md](COPILOT_DIRECT_SDK.md)** - GitHub Copilot Direct SDK setup
- **[MCP_INTEGRATION.md](MCP_INTEGRATION.md)** - MCP server integration
- **[README.md](../README.md)** - Main project documentation

## 🎓 Best Practices

✅ **DO:**
- Ingest flows with descriptive, consistent names
- Use rich scenario descriptions for queries
- Enable reranking for better results
- Regularly verify vector DB contents

❌ **DON'T:**
- Ingest incomplete/broken .refined.json files
- Use vague scenario queries ("test", "script")
- Set `top_k` too high (> 100) unless needed
- Forget to re-ingest after recording new flows

## 💡 Pro Tips

**Tip 1: Batch Ingestion**
```powershell
# Ingest all flows in one command
foreach ($file in Get-ChildItem app\\generated_flows\\*.refined.json) {
    $name = $file.BaseName -replace '\\.refined$', ''
    python -m app.ingest_refined_flow --file $file.FullName --flow-name $name
    Write-Host "✅ Ingested: $name"
}
```

**Tip 2: Semantic Search from Python**
```python
from app.core.vector_db import VectorDBClient

db = VectorDBClient()
results = db.query("create supplier", top_k=5)

for result in results:
    print(f"Flow: {result['metadata']['flow_name']}")
    print(f"Step: {result['metadata']['step_index']}")
    print(f"Content: {result['content'][:100]}...")
    print("---")
```

**Tip 3: Monitor RAG Performance**
```python
import time
from app.generators.agentic_script_agent import AgenticScriptAgent

agent = AgenticScriptAgent()

start = time.time()
steps = agent._collect_vector_flow_steps("Create Supplier", top_k=50)
elapsed = time.time() - start

print(f"Retrieved {len(steps)} steps in {elapsed*1000:.0f}ms")
# Target: < 200ms for good UX
```

---

**Need Help?** See [RAG_ARCHITECTURE.md](RAG_ARCHITECTURE.md) for deep dive or [README.md](../README.md) for setup.
