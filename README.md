# Test Automation Platform with MCP Integration

Enterprise-grade test automation platform with AI-powered test generation, self-healing capabilities, and comprehensive recording features.

## 🚀 Key Features

### Core Capabilities
- **🤖 AI-Powered Test Generation**: Generate Playwright test scripts using GitHub Copilot Direct SDK
- **🧠 RAG-Based Flow Retrieval**: Hybrid semantic search with ChromaDB embeddings for intelligent test context
- **🔧 Self-Healing Tests**: Automatically fix failing locators using AI and official Playwright documentation
- **📹 Smart Recorder**: Record user interactions with enriched metadata and DOM capture
- **🔍 Trace Analysis**: Compare recorded actions vs Playwright trace to diagnose missing steps
- **💾 Vector Database**: Semantic search, reranking, and intelligent context retrieval using RAG
- **📊 Excel Integration**: Generate manual test cases with data mapping

### MCP Integrations
- **📚 Microsoft Docs MCP**: Official Playwright documentation and code samples (FREE)
- **🐙 GitHub MCP**: Search repositories for test patterns
- **📁 Filesystem MCP**: Safe file operations with automatic backups
- **🎭 Playwright Test MCP**: Browser automation and test generation

### GitHub Copilot Direct SDK
- **No VS Code Required**: Works in any IDE or terminal
- **Direct API Access**: Token-based authentication with GitHub Copilot
- **Multiple Models**: Support for GPT-4, GPT-3.5-turbo, Claude Sonnet 4.5
- **Simple Setup**: 5-minute configuration with GitHub token

## 📋 Prerequisites

- **Python 3.10+**
- **Node.js 18+** (for MCP servers and frontend)
- **Git**
- **GitHub Account** with Copilot subscription
- **Playwright browsers** (installed via script)

## 🛠️ Quick Setup

### 1. Clone Repository

```powershell
git clone <repository-url>
cd mcp_integration
```

### 2. Setup Python Environment

```powershell
# Create virtual environment
python -m venv venv

# Activate (Windows)
.\\venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Setup MCP Servers

```powershell
# Run the automated setup script
.\\setup_mcp.bat
```

This script will:
- Verify Node.js installation
- Install all MCP servers
- Create `.env` from template
- Verify MCP configuration

### 4. Configure Environment Variables

Edit `.env` and add your GitHub token:

```env
# GitHub Copilot Direct SDK & GitHub MCP
# Get from: https://github.com/settings/tokens
# Required scopes: read:user, user:email (copilot access required)
GITHUB_TOKEN=your_github_personal_access_token

# Copilot Configuration
COPILOT_MODE=direct  # Use Direct SDK (no VS Code needed)
```

**Get Your GitHub Token:**

1. Visit: https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Name: `Copilot API Access`
4. Select scopes: `read:user`, `user:email`
5. Generate and copy the token
6. Add to `.env` file

**Quick Setup Guide:** See [docs/QUICKSTART_COPILOT_DIRECT.md](docs/QUICKSTART_COPILOT_DIRECT.md) for complete 5-minute setup

**Verify Setup:**
```powershell
python check_health.py
```

### 5. Install Playwright Browsers

```powershell
playwright install chromium
```

### 6. Setup Frontend (Optional)

```powershell
cd frontend
npm install
cd ..
```

### 7. Verify Installation

```powershell
python check_health.py
```

Expected output:
```
✅ MCP Client: OK
✅ Playwright MCP Recorder: Available: True
✅ Microsoft Docs MCP: OK
✅ GitHub MCP: OK
✅ Copilot Client: Direct SDK - Model: gpt-4
```

## 🎯 Running the Application

### Start Backend

```powershell
cd app/api
uvicorn main:app --reload --port 8001
```

Backend runs at: http://localhost:8001

### Start Frontend

```powershell
cd frontend
npm run dev
```

Frontend runs at: http://localhost:5173

## 📖 Usage Examples

### 1. Record User Flow

```powershell
python -m app.recorder.run_playwright_recorder_v2 --url "https://example.com" --capture-dom --timeout 60
```

Press `Ctrl+C` to stop recording. Output saved to `recordings/<session-name>/`

### 2. Generate Test Scripts

Via UI:
1. Navigate to http://localhost:5173
2. Click "Start Recording"
3. Perform actions on target website
4. Stop recording
5. Generate automation scripts or manual test cases

### 3. Self-Healing Tests (Runtime)

**Automatic self-healing during trial runs** - when XPath/locators fail:

```python
from app.self_healing_with_mcp import SelfHealingExecutor
from pathlib import Path

# Initialize executor
executor = SelfHealingExecutor(framework_root=Path("./framework_repos/my-framework"))

# Run with automatic self-healing (up to 2 retries)
success, logs, healing_attempts = executor.run_trial_with_real_time_healing(
    script_content=my_test_script,
    test_url="https://app.com/page",
    max_retries=2,
    headed=False
)

if success:
    print(f"✅ Test passed after {len(healing_attempts)} healing attempts")
```

**How it works**:
1. **Test fails** with incorrect XPath/locator → Detected automatically
2. **Playwright MCP captures** real page state at failure point
3. **GitHub Copilot Direct SDK analyzes** failed vs actual elements using Microsoft Docs MCP + generated flows
4. **Generates better locators** (role-based, testid, label - resilient patterns)
5. **Retries automatically** with healed script → Test passes ✅
6. **Saves healed script** for future use

**Cost**: Included with GitHub Copilot subscription (no additional charges)

**See**: [docs/RUNTIME_SELF_HEALING.md](docs/RUNTIME_SELF_HEALING.md) for complete guide

## 🧠 Gen AI Maximization with RAG

This project **maximizes Gen AI concepts** through **RAG (Retrieval-Augmented Generation)**:

### Why RAG?

Traditional test automation uses static JSON files. With RAG:
- 🎯 **Semantic Search**: "login flow" automatically finds "user authentication" steps
- 🚀 **Sub-second Retrieval**: Vector embeddings enable instant search across 1000+ flows
- 🧠 **Context-Aware LLM**: AI generates better tests with relevant examples
- 🔄 **Hybrid Approach**: Combines exact matching + fuzzy semantic search

### How RAG Works Here

```
┌──────────────────────────────────────────────────────┐
│  RECORD → EMBED → STORE → QUERY → RETRIEVE → GENERATE │
└──────────────────────────────────────────────────────┘

1. Record browser actions → .refined.json with metadata
2. Embed steps with ChromaDB → 384-dimensional vectors
3. Store in vector database → Semantic index created
4. Query with natural language → "Create supplier flow"
5. Retrieve relevant steps → Hybrid search + reranking
6. Generate test script → LLM + retrieved context = ✨
```

### RAG Features

✅ **Semantic Retrieval**: Finds conceptually similar flows, not just keywords  
✅ **Hybrid Search**: Combines exact metadata matching + embedding similarity  
✅ **Intelligent Reranking**: Scores steps by relevance (action/navigation/data matching)  
✅ **Fallback Strategy**: Disk-based loading if vector DB is empty  
✅ **Multi-Flow Context**: Retrieve steps from multiple related flows  
✅ **MCP Integration**: Combines RAG + official Playwright docs for best results

**Quick Start:**
```powershell
# 1. Ingest a flow into vector DB
python -m app.ingest_refined_flow --file "app\\generated_flows\\my_flow.refined.json" --flow-name "Create Supplier"

# 2. Query semantically
python -m app.core.vector_db query "create supplier automation" --top-k 10

# 3. Generate test (RAG runs automatically)
# Via API at http://localhost:8001/api/generate/preview
```

**Full Guide**: [docs/RAG_ARCHITECTURE.md](docs/RAG_ARCHITECTURE.md)  
**Quick Reference**: [docs/RAG_QUICK_REFERENCE.md](docs/RAG_QUICK_REFERENCE.md)

### 6. Trace Analysis (Diagnose Missing Actions)

**Compare recorded actions with Playwright trace** to identify missing steps:

```powershell
# 1. Record with trace enabled (default)
python -m app.recorder.run_playwright_recorder_v2 --url "https://example.com" --timeout 60

# 2. Analyze the recording
python -m app.recorder.trace_analyzer recordings/<session_name>

# 3. View trace in Playwright Inspector
playwright show-trace recordings/<session_name>/trace.zip
```

**Sample Output:**
```
📊 Summary:
  - Trace events: 45
  - Recorded actions: 42
  - Missing events: 3
  - Coverage: 93.3%

❌ Missing Events:
  1. Type: click → Selector: button[data-testid="submit"]
  2. Type: fill → Selector: input#email
  3. Type: check → Selector: input[type="checkbox"]#terms
```

**See**: [docs/TRACE_ANALYSIS.md](docs/TRACE_ANALYSIS.md) for complete guide

### 5. RAG-Powered Semantic Search

**Intelligent flow retrieval using Vector Database with RAG:**

```powershell
# Ingest a recorded flow into vector DB for RAG
python -m app.ingest_refined_flow --file "app\\generated_flows\\my_flow.refined.json" --flow-name "Create Supplier"

# Query flows semantically (embedding-based similarity)
python -m app.core.vector_db query "Create Supplier" --top-k 5

# List all ingested flows
python -m app.core.vector_db list --limit 50
```

**How RAG Works:**
1. **Record** user flow → Generates `.refined.json` with enriched metadata
2. **Ingest** into ChromaDB → Creates semantic embeddings for each step
3. **Query** with natural language → Hybrid search (semantic + metadata)
4. **Retrieve** relevant steps → AI reranks by relevance score
5. **Generate** test script → LLM uses retrieved context

**Benefits:**
- 🎯 **Semantic matching**: "login flow" finds "user authentication" steps
- 🔄 **Auto-reranking**: Most relevant steps prioritized
- 🚀 **Fast retrieval**: Vector embeddings enable sub-second search
- 💡 **Context-aware**: LLM gets precise, relevant examples

## 🔧 MCP Integration Details

### Microsoft Docs MCP

**Purpose:** Official Playwright documentation and code samples

```python
from app.core.mcp_client import get_microsoft_docs_mcp

docs_mcp = get_microsoft_docs_mcp()

# Search documentation
results = docs_mcp.search_docs("Playwright locators")

# Get code samples
samples = docs_mcp.search_code_samples("getByRole", language="typescript")
```

### Self-Healing Architecture

**Purpose:** Automatic test repair using GitHub Copilot Direct SDK

The system combines:
1. **Microsoft Docs MCP**: Official Playwright best practices (FREE)
2. **GitHub Copilot Direct SDK**: AI-powered locator generation
3. **Playwright MCP**: Real-time DOM state capture
4. **UI Crawl Data**: Current page structure analysis

Result: Intelligent, resilient locator generation with zero manual intervention.

### GitHub MCP

**Purpose:** Repository management and code search

```python
from app.core.mcp_client import get_github_mcp

github = get_github_mcp()

# Search code
code_results = github.search_code("playwright locators")

# Clone repository
github.clone_repository(repo_url, target_path)
```

See [MCP_INTEGRATION.md](docs/MCP_INTEGRATION.md) for complete documentation.

## 🏗️ Project Structure

```
mcp_integration/
├── app/                        # Core application
│   ├── api/                   # FastAPI backend
│   ├── core/                  # Core utilities
│   │   ├── llm_client_direct.py # GitHub Copilot Direct SDK
│   │   ├── mcp_client.py      # MCP server clients
│   │   ├── vector_db.py       # RAG Vector DB (ChromaDB)
│   │   └── browser_utils.py   # Browser utilities
│   ├── generators/            # Test generation with RAG
│   │   └── agentic_script_agent.py  # AI script generation + RAG
│   ├── recorder/              # Recording module
│   │   ├── run_playwright_recorder_v2.py
│   │   └── mcp_integration.py # Recorder MCP integration
│   ├── ingestion/             # RAG ingestion pipeline
│   │   └── ingest_refined_flow.py  # Ingest flows to vector DB
│   └── services/              # Business logic
├── docs/                       # Documentation
│   ├── COPILOT_DIRECT_SDK.md  # Direct SDK guide
│   ├── QUICKSTART_COPILOT_DIRECT.md # 5-min setup
│   ├── MCP_INTEGRATION.md     # MCP integration
│   ├── RUNTIME_SELF_HEALING.md # Self-healing guide
│   └── [30+ other guides]     # Complete documentation
├── scripts/                    # Setup & utility scripts
│   ├── setup_mcp.bat          # MCP setup
│   ├── install_browsers.bat   # Playwright installation
│   ├── quick_start.bat        # One-command startup
│   └── [4 more scripts]       # Other utilities
├── examples/                   # Sample code
│   ├── locators/              # Example locator files
│   └── pages/                 # Example page objects
├── generator/                  # Legacy JS generators & prompts
│   ├── codeGenerator.js       # JavaScript code generator
│   ├── COMPLETE_SYSTEM_PROMPT.md # AI prompts
│   └── [8 more files]         # Prompt templates
├── templates/                  # Code templates
├── frontend/                   # React UI
├── tests/                      # Test suite
├── framework_repos/           # Cloned test frameworks
├── vector_store/              # ChromaDB storage (RAG embeddings)
├── .vscode/
│   └── mcp.json               # MCP server configuration
├── .env.template              # Environment variables template
├── README.md                  # This file
├── requirements.txt           # Python dependencies
└── package.json               # Node.js dependencies (MCP)
```

## 🧪 Running Tests

```powershell
# Run all tests
python -m pytest -q

# Run specific test file
python -m pytest app/tests/test_vector_db.py -v

# Run with coverage
python -m pytest --cov=app --cov-report=html
```

## 📊 Key Workflows

### Workflow 1: Recording → RAG Ingestion → Script Generation

1. **Record** user flow with enriched metadata
2. **Ingest** into vector DB for semantic search
3. **Query** with natural language scenario
4. **Retrieve** relevant steps via RAG (hybrid search + reranking)
5. **Generate** test script with LLM + retrieved context
6. **Review** and deploy

**RAG Advantage**: AI generates more accurate tests by learning from previously recorded flows.

### Workflow 2: Recording → Manual Test Cases

1. Start recorder with UI or CLI
2. Perform actions on target application
3. Stop recording (metadata saved)
4. Click "Generate Manual Test Cases"
5. Download Excel with test cases

### Workflow 3: RAG-Powered Automation Generation

1. **Ingest** multiple related flows into vector DB
2. **Request** scenario: "Create supplier and verify"
3. **RAG Search** finds all relevant supplier-related steps
4. **Rerank** by relevance (creation + verification steps prioritized)
5. **LLM Generates** comprehensive test script
6. **Review** in UI preview
7. **Push** to Git repository

**Key Difference from Disk-based**: RAG intelligently combines insights from multiple flows automatically.

### Workflow 4: Self-Healing Failed Tests

1. Test execution fails with locator error
2. System captures error logs and DOM state
3. Playwright MCP crawls current page structure
4. Microsoft Docs MCP provides best practices
5. GitHub Copilot Direct SDK generates resilient locators
6. Test automatically retries with healed script
7. Updates locator cache for future use

**Included with GitHub Copilot subscription**

## 🔍 Troubleshooting

### GitHub Token Authentication Failed

```
Error: Authentication failed. Please check your GITHUB_TOKEN
```

**Solution:**
1. Verify token at: https://github.com/settings/tokens
2. Ensure GitHub Copilot subscription is active
3. Check token has required scopes: `read:user`, `user:email`
4. Generate new token if expired

### MCP Server Not Found

```
Error: npx: command not found
```

**Solution:** Install Node.js 18+ from https://nodejs.org/

### Copilot Rate Limit

```
Error: Rate limit exceeded. Please try again later.
```

**Solution:** Wait a few minutes, check your Copilot plan limits

### Import Errors

```
ModuleNotFoundError: No module named 'app.core.llm_client_direct'
```

**Solution:**
1. Activate virtual environment: `.\venv\Scripts\activate`
2. Install dependencies: `pip install -r requirements.txt`
3. Run from project root directory

## 📚 Documentation

### Quick Start
- [QUICKSTART_COPILOT_DIRECT.md](QUICKSTART_COPILOT_DIRECT.md) - 5-minute Copilot setup ⭐
- [COPILOT_DIRECT_SDK.md](COPILOT_DIRECT_SDK.md) - Complete Copilot SDK guide
- [README.md](README.md) - This file

### Core Features
- [Runtime Self-Healing](docs/RUNTIME_SELF_HEALING.md) - Automatic locator fixing ⭐
- [MCP Integration Guide](docs/MCP_INTEGRATION.md) - MCP setup and usage
- [Trace Analysis](docs/TRACE_ANALYSIS.md) - Diagnose missing actions ⭐
- [Test Data Setup](TEST_DATA_SETUP_GUIDE.md) - Excel data integration
- [Self-Healing Complete Guide](SELF_HEALING_COMPLETE.md) - Comprehensive guide

### API & Development
- [API Contract](docs/api_contract.md) - Backend API endpoints
- [Agentic Test Script Engineer](docs/AGENTIC_TEST_SCRIPT_ENGINEER.md) - AI agent architecture
- [Recorder to Script Flow](docs/RECORDER_TO_SCRIPT_FLOW.md) - Recording workflow

## 🎯 Quick Reference

### Runtime Self-Healing Commands

```python
# Basic self-healing trial
from app.self_healing_with_mcp import SelfHealingExecutor

executor = SelfHealingExecutor(framework_root=Path("./my-framework"))
success, logs, attempts = executor.run_trial_with_real_time_healing(
    script_content=test_script,
    test_url="https://app.com",
    max_retries=2
)

# Check if healing was successful
if success and attempts:
    print(f"✅ Healed after {len(attempts)} attempts")
```

### Manual Self-Healing (No Auto-Retry)

```python
from app.self_healing_executor import run_trial_with_self_healing

success, logs, attempts = run_trial_with_self_healing(
    script_content=script,
    framework_root=Path("./framework"),
    max_retries=3,
    headed=True  # Show browser for debugging
)
```

### MCP Client Usage

```python
from app.core.mcp_client import (
    get_microsoft_docs_mcp,
    get_github_mcp,
    get_filesystem_mcp
)

# Search official Playwright docs
docs_mcp = get_microsoft_docs_mcp()
results = docs_mcp.search_docs("getByRole selector")

# Find test patterns in GitHub
github_mcp = get_github_mcp()
patterns = github_mcp.search_code("microsoft/playwright", "page.getByRole")

# Safe file operations
fs_mcp = get_filesystem_mcp()
fs_mcp.safe_write_file(Path("test.spec.ts"), content, backup=True)
```

### Direct Copilot SDK Usage

```python
from app.core.llm_client_direct import DirectCopilotClient

# Initialize client
client = DirectCopilotClient(temperature=0.2, model="gpt-4")

# Generate test code
response = client.invoke("Generate a Playwright login test")
print(response.content)

# Self-healing
from app.core.llm_client_direct import ask_llm_to_self_heal
fixed_script = ask_llm_to_self_heal(failed_script, error_logs, ui_crawl_data)
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is proprietary software for enterprise use.

## 🙏 Acknowledgments

- **Playwright** - Browser automation framework
- **GitHub Copilot** - AI-powered test generation and self-healing
- **Model Context Protocol (MCP)** - AI agent integrations
- **Microsoft Docs** - Official Playwright documentation
- **FastAPI** - Backend framework
- **React** - Frontend framework

## 🚀 Getting Started

**New users:** Start with [QUICKSTART_COPILOT_DIRECT.md](QUICKSTART_COPILOT_DIRECT.md) for fastest setup!

**Full documentation:** See [docs/](docs/) folder for comprehensive guides.
