# RAG (Retrieval-Augmented Generation) Architecture

## Overview

This project uses **RAG (Retrieval-Augmented Generation)** to intelligently retrieve test flows and context for AI-powered test generation. Instead of relying solely on disk-based JSON files, we leverage **ChromaDB** for semantic search with vector embeddings.

## 🧠 What is RAG?

**RAG** combines:
1. **Retrieval**: Search relevant context from a knowledge base (vector database)
2. **Augmentation**: Enhance LLM prompts with retrieved context
3. **Generation**: LLM generates responses using both its training and retrieved context

**Benefits over traditional search:**
- 🎯 **Semantic matching**: Finds conceptually similar content, not just keyword matches
- 🚀 **Fast retrieval**: Vector similarity search is sub-second even with 100K+ documents
- 🔄 **Dynamic context**: Always retrieves the most relevant examples for the scenario
- 💡 **Better LLM outputs**: Context-aware generation produces higher quality test scripts

## 🏗️ Architecture

### Components

```
┌─────────────────────────────────────────────────────────────┐
│                    RAG Pipeline                              │
└─────────────────────────────────────────────────────────────┘

1. INGESTION (Record → Store)
   ┌──────────────┐       ┌──────────────┐       ┌──────────────┐
   │   Recorder   │  →    │  .refined    │  →    │   ChromaDB   │
   │  (Browser)   │       │    .json     │       │  (Vectors)   │
   └──────────────┘       └──────────────┘       └──────────────┘
        ↓                        ↓                       ↓
   User actions          Enriched metadata      Semantic embeddings

2. RETRIEVAL (Query → Search)
   ┌──────────────┐       ┌──────────────┐       ┌──────────────┐
   │   Scenario   │  →    │   Hybrid     │  →    │  Reranking   │
   │   "Login"    │       │   Search     │       │  by Score    │
   └──────────────┘       └──────────────┘       └──────────────┘
        ↓                        ↓                       ↓
   Natural language      Semantic + Metadata     Top-K relevant steps

3. GENERATION (Context → Script)
   ┌──────────────┐       ┌──────────────┐       ┌──────────────┐
   │  Retrieved   │  →    │   Copilot    │  →    │  Playwright  │
   │    Steps     │       │  Direct SDK  │       │    Script    │
   └──────────────┘       └──────────────┘       └──────────────┘
        ↓                        ↓                       ↓
   Relevant examples     AI prompt augmentation    Generated code
```

### Vector Database (ChromaDB)

**Storage:**
- Each flow step is stored as a separate document
- Embeddings generated using `sentence-transformers/all-MiniLM-L6-v2`
- Metadata includes: `flow_name`, `flow_slug`, `step_index`, `action`, `navigation`, etc.

**Location:** `./vector_store/` (gitignored, local storage)

**Schema:**
```python
{
  "id": "recorder_refined-create_supplier-step-5",
  "content": '{"action": "Click", "navigation": "Save button", ...}',
  "metadata": {
    "type": "recorder_refined",
    "flow_name": "Create Supplier",
    "flow_slug": "create-supplier",
    "step_index": 5,
    "action": "Click",
    "page_heading": "Supplier Management"
  },
  "embedding": [0.124, -0.536, 0.892, ...]  # 384-dimensional vector
}
```

## 🔍 Hybrid Search Strategy

Our RAG implementation uses a **3-tier hybrid search** approach:

### Tier 1: Exact Metadata Match (Fastest, Most Precise)

```python
# Query by exact flow_slug
results = vector_db.list_where(
    where={"type": "recorder_refined", "flow_slug": "create-supplier"},
    limit=256
)
```

**When it works:**
- User provides exact flow name: "Create Supplier"
- Flow exists in vector DB with matching slug
- Returns all steps for that specific flow

**Speed:** ~10ms (metadata filter only, no embedding computation)

### Tier 2: Semantic Search + Post-Filtering (Smart, Fuzzy)

```python
# Semantic similarity search
results = vector_db.query_where(
    query="automation script for creating new supplier",
    where={"type": "recorder_refined"},
    top_k=50
)

# Post-filter by flow_slug/flow_name matching
filtered = [r for r in results if r['metadata']['flow_slug'] in slug_variants]
```

**When it works:**
- User provides partial/fuzzy description: "create supplier flow"
- Embedding similarity finds conceptually related flows
- Post-filtering ensures relevance

**Speed:** ~100-200ms (embedding computation + similarity search)

### Tier 3: Disk Fallback (Compatibility)

```python
# Fallback to JSON files if vector DB is empty
disk_steps = _load_refined_flow_from_disk(slug_variants, name_variants)
```

**When it works:**
- Vector DB is empty (flows not ingested yet)
- Initial setup or legacy workflows
- Ensures backward compatibility

**Speed:** ~50-100ms (file I/O + JSON parsing)

## 🎯 Reranking Algorithm

After retrieval, steps are **reranked by relevance score** to prioritize the most relevant context:

### Scoring Factors

| Factor | Weight | Example |
|--------|--------|---------|
| **Action matching** | 2.0 | Scenario: "click save" → Action: "Click" |
| **Navigation matching** | 3.0 | Scenario: "login button" → Navigation: "Login" |
| **Data field matching** | 1.5 | Scenario: "enter email" → Data: "user@example.com" |
| **Expected result matching** | 1.0 | Scenario: "success message" → Expected: "Saved successfully" |

### Scoring Example

**Scenario:** "Create supplier and verify success"

**Retrieved Steps (before reranking):**
```
Step 1: Navigate to Suppliers page  → Score: 1.0 (navigation: "suppliers")
Step 5: Click Save button          → Score: 5.0 (action: "click", navigation: "save", expected: "success")
Step 3: Fill Supplier Name field    → Score: 3.5 (action: "fill", data: "ABC Corp", navigation: "supplier")
Step 2: Click Create New           → Score: 4.0 (action: "click", navigation: "create")
```

**After Reranking (by score desc):**
```
Step 5: Click Save button          → Score: 5.0 ★ Most relevant
Step 2: Click Create New           → Score: 4.0
Step 3: Fill Supplier Name field    → Score: 3.5
Step 1: Navigate to Suppliers page  → Score: 1.0
```

**Send to LLM:** Top-K steps (e.g., top 20) → Higher quality context

## 🛠️ Implementation Details

### Key Methods in `agentic_script_agent.py`

#### 1. `_collect_vector_flow_steps()`
Main entry point for RAG retrieval.

```python
def _collect_vector_flow_steps(scenario: str, top_k: int = 256):
    # Tier 1: RAG semantic search
    rag_steps = _rag_semantic_search(scenario, slug_variants, name_variants, top_k)
    if rag_steps:
        return rag_steps
    
    # Tier 2: Disk fallback
    disk_steps = _load_refined_flow_from_disk(slug_variants, name_variants)
    return disk_steps
```

#### 2. `_rag_semantic_search()`
Hybrid search orchestrator.

```python
def _rag_semantic_search(scenario, slug_variants, name_variants, top_k):
    # Strategy 1: Exact metadata match
    exact_steps = _rag_exact_metadata_search(slug_variants, name_variants, top_k)
    if exact_steps:
        return exact_steps
    
    # Strategy 2: Fuzzy semantic search + post-filter
    semantic_steps = _rag_fuzzy_semantic_search(scenario, slug_variants, name_variants, top_k)
    if semantic_steps:
        return _rerank_by_relevance(semantic_steps, scenario)
    
    return []
```

#### 3. `_rag_exact_metadata_search()`
Direct metadata filtering (fastest path).

```python
def _rag_exact_metadata_search(slug_variants, name_variants, top_k):
    for slug in slug_variants:
        results = vector_db.list_where(
            where={"type": "recorder_refined", "flow_slug": slug},
            limit=top_k
        )
        if results:
            return _vector_results_to_steps(results)
    return []
```

#### 4. `_rag_fuzzy_semantic_search()`
Embedding-based similarity search with post-filtering.

```python
def _rag_fuzzy_semantic_search(scenario, slug_variants, name_variants, top_k):
    # Construct rich query for better embeddings
    query = f"{scenario} | Flow: {name_variants[0]}"
    
    # Semantic search
    results = vector_db.query_where(
        query=query,
        where={"type": "recorder_refined"},
        top_k=top_k
    )
    
    # Post-filter by slug/name matching
    filtered = [r for r in results if matches_variant(r, slug_variants, name_variants)]
    return _vector_results_to_steps(filtered)
```

#### 5. `_rerank_by_relevance()`
Score and reorder steps by relevance.

```python
def _rerank_by_relevance(steps, scenario):
    scenario_tokens = set(re.findall(r'\\b\\w+\\b', scenario.lower()))
    
    scored_steps = []
    for step in steps:
        score = 0.0
        if any(token in step['action'].lower() for token in scenario_tokens):
            score += 2.0  # Action match
        if any(token in step['navigation'].lower() for token in scenario_tokens):
            score += 3.0  # Navigation match
        # ... more scoring logic
        scored_steps.append((score, step))
    
    # Sort by score desc, preserving step order for ties
    scored_steps.sort(key=lambda x: (-x[0], x[1]['step']))
    return [step for _, step in scored_steps]
```

#### 6. `_vector_results_to_steps()`
Convert ChromaDB results to step dictionaries.

```python
def _vector_results_to_steps(results):
    steps = []
    for result in results:
        metadata = result['metadata']
        content = json.loads(result['content'])
        
        step = {
            "step": metadata['step_index'],
            "flow_name": metadata['flow_name'],
            "flow_slug": metadata['flow_slug'],
            **content  # Merge action, navigation, data, etc.
        }
        steps.append(step)
    
    return sorted(steps, key=lambda s: s['step'])
```

## 📊 Performance Characteristics

### Latency Benchmarks (typical)

| Operation | Latency | Documents | Notes |
|-----------|---------|-----------|-------|
| **Ingest flow** | 500ms | 50 steps | One-time per recording |
| **Exact metadata search** | 10ms | 1000 flows | Fastest path |
| **Semantic search** | 100-200ms | 1000 flows | Embedding computation |
| **Reranking** | 5ms | 50 steps | Simple scoring |
| **Disk fallback** | 50-100ms | 10 files | File I/O overhead |

### Scaling

- **Small projects (< 100 flows):** All strategies perform well
- **Medium projects (100-1000 flows):** RAG semantic search shines
- **Large projects (> 1000 flows):** Consider vector DB pagination and caching

**Embedding model:** `all-MiniLM-L6-v2` (384 dimensions)
- Fast inference (~2ms per embedding)
- Good balance of speed and accuracy for test flow retrieval

## 🔧 Configuration

### Environment Variables

```bash
# Vector DB storage path
VECTOR_DB_PATH=./vector_store

# RAG retrieval settings
RAG_TOP_K=50              # Max results per semantic search
RAG_MIN_SCORE=6.0         # Minimum relevance score threshold
RAG_RERANK_ENABLED=true   # Enable reranking (recommended)

# Preview limits
PREVIEW_MAX_STEPS=unlimited  # Show all steps in preview (or set to number)
```

### Tuning Recommendations

**For better semantic matching:**
- Include rich descriptions in flow names
- Add detailed navigation text during recording
- Use consistent terminology across flows

**For faster retrieval:**
- Ingest flows with clear, unique slugs
- Limit `top_k` to 20-50 for most scenarios
- Enable exact metadata search by using precise flow names

**For better reranking:**
- Provide detailed scenario descriptions
- Include action verbs ("click", "fill", "verify")
- Mention expected outcomes

## 📋 Usage Guide

### 1. Record a Flow

```powershell
python -m app.recorder.run_playwright_recorder_v2 --url "https://example.com" --capture-dom --timeout 60
```

Output: `app/generated_flows/my_flow.refined.json`

### 2. Ingest into Vector DB

```powershell
python -m app.ingest_refined_flow --file "app\\generated_flows\\my_flow.refined.json" --flow-name "Create Supplier"
```

This:
- Parses the `.refined.json` file
- Generates embeddings for each step
- Stores in ChromaDB at `./vector_store/`

### 3. Query with RAG

**Via CLI:**
```powershell
# Semantic search
python -m app.core.vector_db query "create supplier automation" --top-k 10

# List all flows
python -m app.core.vector_db list --limit 50
```

**Via API:**
```python
from app.generators.agentic_script_agent import AgenticScriptAgent

agent = AgenticScriptAgent()
context = agent.gather_context("Create Supplier")

# RAG automatically runs in gather_context()
steps = context['vector_steps']  # Retrieved via RAG
```

### 4. Generate Test Script

```python
from app.generators.agentic_script_agent import AgenticScriptAgent
from app.generators.framework_templates import get_framework_profile

agent = AgenticScriptAgent()
framework = get_framework_profile("playwright", root_path="./framework_repos/my-project")

# RAG retrieval + LLM generation
preview = agent.generate_preview(
    scenario="Create Supplier",
    framework=framework,
    context=agent.gather_context("Create Supplier")
)
```

Output: Playwright test script with context from RAG-retrieved steps

## 🎓 Advanced Features

### Hybrid Search with MCP Integration

RAG can be combined with **MCP (Model Context Protocol)** for even richer context:

```python
# RAG retrieves flow steps
rag_steps = agent._rag_semantic_search(scenario, ...)

# MCP provides official Playwright docs
docs_results = microsoft_docs_mcp.search_docs("Playwright locators")

# Combine for LLM prompt
combined_context = f"""
Retrieved Flow Steps (RAG):
{format_steps(rag_steps)}

Official Documentation (MCP):
{docs_results[0]['content']}

Generate a test script using best practices from docs and recorded steps.
"""
```

### Custom Embedding Models

To use a different embedding model:

```python
from chromadb.utils import embedding_functions

# Use OpenAI embeddings instead
openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key="YOUR_API_KEY",
    model_name="text-embedding-ada-002"
)

# Initialize VectorDBClient with custom embedding
client = VectorDBClient()
client.collection = client.client.get_or_create_collection(
    name="gen_ai",
    embedding_function=openai_ef
)
```

### Multi-Flow Retrieval

Retrieve steps from multiple related flows:

```python
def get_multi_flow_context(scenarios: List[str], top_k_per_flow: int = 20):
    all_steps = []
    for scenario in scenarios:
        steps = agent._rag_semantic_search(scenario, [], [], top_k_per_flow)
        all_steps.extend(steps)
    
    # Deduplicate and rerank
    unique_steps = deduplicate_by_step_id(all_steps)
    reranked = agent._rerank_by_relevance(unique_steps, " ".join(scenarios))
    return reranked[:50]  # Return top 50 overall

# Example: Combine login + supplier creation flows
context = get_multi_flow_context(["Login flow", "Create Supplier"], top_k_per_flow=20)
```

## 🐛 Troubleshooting

### Vector DB is empty

**Symptom:** `[RAG] Semantic search returned no results`

**Solution:** Ingest flows first
```powershell
python -m app.ingest_refined_flow --file "app\\generated_flows\\*.refined.json" --flow-name "My Flow"
```

### Semantic search returns irrelevant results

**Symptom:** Retrieved steps don't match the scenario

**Solutions:**
1. Use more descriptive flow names during ingestion
2. Increase `RAG_MIN_SCORE` threshold (default: 6.0)
3. Provide more detailed scenario descriptions
4. Check embedding model quality

### Slow retrieval performance

**Symptom:** `_rag_semantic_search` takes > 500ms

**Solutions:**
1. Reduce `top_k` parameter (default: 50)
2. Use exact metadata search when possible (provide exact flow names)
3. Consider switching to faster embedding model
4. Enable ChromaDB indexing (for > 10K documents)

### Reranking not working

**Symptom:** Steps are in wrong order after RAG retrieval

**Solutions:**
1. Ensure `RAG_RERANK_ENABLED=true`
2. Provide richer scenario descriptions with keywords
3. Check scoring weights in `_rerank_by_relevance()`

## 📚 Related Documentation

- [MCP_INTEGRATION.md](MCP_INTEGRATION.md) - MCP server integration
- [RUNTIME_SELF_HEALING.md](RUNTIME_SELF_HEALING.md) - Self-healing with RAG context
- [COPILOT_DIRECT_SDK.md](COPILOT_DIRECT_SDK.md) - GitHub Copilot Direct SDK setup
- [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) - Project organization

## 🚀 Future Enhancements

**Planned:**
- **Metadata enrichment**: Add tags, categories, test types to flows
- **Multi-modal RAG**: Include screenshots and DOM snapshots in embeddings
- **Active learning**: User feedback improves relevance scoring
- **Cross-flow deduplication**: Merge similar steps from different flows
- **Temporal relevance**: Prioritize recently recorded flows

**Experimental:**
- **Graph RAG**: Model flow relationships (prerequisites, dependencies)
- **Contextual compression**: Reduce retrieved context size for LLM efficiency
- **Hybrid embedding**: Combine code embeddings + text embeddings

---

**Questions or Issues?** See [README.md](../README.md) or check [docs/](.) for additional guides.
