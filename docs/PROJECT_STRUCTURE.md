# Project Structure Guide

This document explains the organization of the MCP Integration project after cleanup and restructuring.

## 📁 Root Directory

The root directory contains only essential configuration files:

```
mcp_integration/
├── .env                  # Environment variables (gitignored, create from .env.template)
├── .env.template         # Template for environment configuration
├── .gitignore           # Git ignore rules
├── README.md            # Main project documentation
├── requirements.txt     # Python dependencies
├── package.json         # Node.js dependencies (for MCP servers)
└── package-lock.json    # Locked Node.js dependencies
```

**Purpose**: Clean root with only configuration - no test scripts, no temporary files, no clutter.

## 📂 Core Folders

### `/app` - Core Application Code

The main Python application with all business logic:

```
app/
├── api/                  # FastAPI REST endpoints
├── core/                 # Core utilities & clients
│   ├── llm_client_direct.py  # GitHub Copilot Direct SDK client
│   ├── mcp_client.py         # MCP server integration
│   ├── vector_db.py          # RAG Vector Database (ChromaDB)
│   └── browser_utils.py      # Playwright utilities
├── generators/           # Test code generation with RAG
│   ├── agentic_script_agent.py  # AI-powered script generation + RAG
│   ├── test_case_generator.py   # Test case creation
│   ├── locator_generator.py     # Locator generation
│   └── framework_templates.py   # Framework-specific templates
├── recorder/             # Recording functionality
│   ├── run_playwright_recorder_v2.py  # Main recorder
│   ├── mcp_integration.py             # MCP integration layer
│   └── trace_analyzer.py              # Trace comparison
├── ingestion/            # RAG ingestion pipelines
│   └── ingest_refined_flow.py  # Ingest flows into vector DB (RAG)
├── services/             # Business logic services
└── tasks.py              # Background tasks
```

**Purpose**: All production Python code lives here. Import as `from app.core import ...`

**RAG Integration**: The `generators/` module uses RAG (Retrieval-Augmented Generation) to intelligently retrieve test flows from the vector database for AI-powered test generation.

### `/docs` - Documentation

All project documentation in one place:

```
docs/
├── COPILOT_DIRECT_SDK.md         # Direct SDK implementation guide
├── QUICKSTART_COPILOT_DIRECT.md  # 5-minute setup guide
├── MCP_INTEGRATION.md            # MCP server integration
├── RUNTIME_SELF_HEALING.md       # Self-healing test guide
├── TRACE_ANALYSIS.md             # Trace comparison guide
├── FREE_SELF_HEALING.md          # Free self-healing with Microsoft Docs
├── PROJECT_STRUCTURE.md          # This file
└── [25+ more guides]             # Architecture, troubleshooting, etc.
```

**Purpose**: Single source of truth for all documentation. Updated alongside code changes.

### `/scripts` - Setup & Utility Scripts

Batch files and setup scripts for Windows:

```
scripts/
├── setup_mcp.bat              # Install MCP servers
├── install_browsers.bat       # Install Playwright browsers
├── quick_start.bat            # One-command startup
├── install_framework_deps.bat # Install test framework dependencies
├── rebuild_frontend.bat       # Rebuild React frontend
├── add_nodejs_path.bat        # Add Node.js to PATH
└── start.bat                  # Start application
```

**Purpose**: Executable scripts for setup and maintenance. Run from project root.

**Usage**:
```powershell
# From project root
.\scripts\setup_mcp.bat
.\scripts\quick_start.bat
```

### `/examples` - Sample Code

Example implementations for reference:

```
examples/
├── locators/
│   └── onecognizant.ts       # Sample locator file
└── pages/
    └── OnecognizantPage.ts   # Sample page object
```

**Purpose**: Reference implementations showing proper structure. Not used in production code.

### `/generator` - Legacy Generators & Prompts

JavaScript code generators and AI prompt templates:

```
generator/
├── codeGenerator.js                 # JavaScript code generation
├── generateFromLocators.js          # Generate from locator files
├── COMPLETE_SYSTEM_PROMPT.md        # Main AI prompt template
├── LLM_GENERATION_TEMPLATE.md       # LLM generation template
├── TEST_GENERATOR_PROMPT.txt        # Test generation prompt
└── [6 more prompt files]            # Various prompt templates
```

**Purpose**: 
- Contains prompt templates actively used by `app/generators/agentic_script_agent.py`
- Legacy JavaScript generators (may be deprecated in future)
- Referenced via: `Path(__file__).parent.parent / "generator" / "COMPLETE_SYSTEM_PROMPT.md"`

**Important**: Do not move this folder - actively referenced by Python code.

### `/templates` - Code Templates

Templates for generated test code (framework-specific):

```
templates/
├── playwright_template.ts
├── java_selenium_template.java
└── [other framework templates]
```

**Purpose**: Templates used during test generation. Framework-agnostic structure.

### `/frontend` - React UI

Frontend React application for the web interface:

```
frontend/
├── src/
│   ├── components/        # React components
│   ├── pages/             # Page components
│   └── services/          # API services
├── public/                # Static assets
├── package.json           # Frontend dependencies
└── vite.config.ts         # Vite configuration
```

**Purpose**: Web UI for recording, test generation, and visualization.

**Runs on**: http://localhost:5173 (development)

### `/tests` - Test Suite

Unit and integration tests:

```
tests/
├── test_mcp_integration.py    # MCP integration tests
├── test_vector_db.py           # Vector DB tests
└── [other test files]          # Various test suites
```

**Purpose**: Automated testing using pytest. Run with `python -m pytest -q`

### `/framework_repos` - Cloned Test Frameworks

Git repositories for test framework integration:

```
framework_repos/
├── my-playwright-framework/
├── selenium-java-project/
└── [other cloned repos]
```

**Purpose**: Stores cloned Git repositories when generating code for existing frameworks.

**Auto-generated**: Created when using "Push to Git Repository" feature.

### `/vector_store` - Vector Database

ChromaDB vector database storage for RAG (Retrieval-Augmented Generation):

```
vector_store/
├── chroma.sqlite3         # SQLite database
├── embeddings/            # Vector embeddings (384-dim)
└── [indexes]              # Similarity search indexes
```

**Purpose**: Stores semantic embeddings of test flow steps for intelligent RAG-based retrieval.

**How it works:**
1. **Ingest**: Recorded flows are embedded and stored (via `ingest_refined_flow.py`)
2. **Query**: Natural language queries are embedded and matched against stored flows
3. **Retrieve**: Most similar flow steps are retrieved for LLM context augmentation

**Auto-generated**: Created on first ingestion, don't commit to Git.

**See**: [RAG_ARCHITECTURE.md](RAG_ARCHITECTURE.md) for complete RAG documentation.

## 🗂️ Configuration Files

### `.vscode/mcp.json`

MCP server configuration for VS Code integration:

```json
{
  "mcpServers": {
    "microsoft-docs": {
      "command": "npx",
      "args": ["-y", "@microsoft/mcp-server-microsoft-docs"]
    },
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "${env:GITHUB_TOKEN}"
      }
    }
  }
}
```

**Purpose**: Enables MCP protocol support in VS Code (optional).

### `.env.template`

Template for environment variables:

```env
# GitHub Copilot Direct SDK & GitHub MCP
GITHUB_TOKEN=your_github_personal_access_token

# Copilot Configuration
COPILOT_MODE=direct
COPILOT_MODEL=gpt-4
```

**Usage**:
1. Copy to `.env`
2. Fill in your GitHub token
3. Never commit `.env` to Git

## 📋 Organization Principles

### 1. **Separation of Concerns**
- **Source code** → `/app`
- **Documentation** → `/docs`
- **Scripts** → `/scripts`
- **Examples** → `/examples`
- **Configuration** → Root directory

### 2. **Python Package Structure**
All Python modules are under `/app/` for clean imports:
```python
from app.core.llm_client_direct import DirectCopilotClient
from app.generators.agentic_script_agent import AgenticScriptAgent
from app.recorder.run_playwright_recorder_v2 import record_session
```

### 3. **No Root Clutter**
- No test scripts in root (moved to `/tests`)
- No debug scripts in root (moved to `/scripts` if needed)
- No temporary files in root (added to `.gitignore`)
- Only essential config files remain

### 4. **Documentation Co-Location**
All Markdown files live in `/docs/` except `README.md`:
- Technical guides
- Architecture documents
- Troubleshooting guides
- API contracts
- Migration guides

### 5. **Auto-Generated Folders**
These folders are created automatically and shouldn't be committed:
- `/vector_store` - Vector database storage
- `/framework_repos` - Cloned Git repositories for framework integration
- `/.venv` - Python virtual environment
- `/node_modules` - Node.js dependencies

## 🔄 Migration Notes

### What Was Removed

1. **VS Code Copilot Bridge** (50+ files)
   - `vscode-copilot-bridge/` directory
   - `app/core/llm_client_copilot.py`
   - `app/core/llm_client.py`
   - Bridge documentation files

2. **Root Test/Debug Scripts** (28 files)
   - `check_*.py` (except `check_health.py`)
   - `test_*.py` (moved to `/tests`)
   - `debug_*.py`
   - `demo_*.py`
   - `verify_*.py`
   - `diagnose_*.py`

3. **Outdated Documentation** (24 files)
   - Bridge-related guides
   - Azure OpenAI documentation
   - Implementation notes
   - Duplicate guides

4. **Sample Folders** (reorganized)
   - `/locators` → `/examples/locators`
   - `/pages` → `/examples/pages`
   - `/specs` → Removed (empty)

5. **Redundant Config**
   - `.env.llm.example` (merged into `.env.template`)

### What Stayed

1. **GitHub Copilot Direct SDK** (`app/core/llm_client_direct.py`)
2. **Essential Documentation** (organized in `/docs`)
3. **Setup Script** (`check_health.py` in root)
4. **Active Generators** (`/generator` folder - referenced by code)
5. **Templates** (`/templates` folder)

## 🎯 Best Practices

### Adding New Files

| File Type | Location | Example |
|-----------|----------|---------|
| Python module | `/app/<module>/` | `app/services/new_service.py` |
| Documentation | `/docs/` | `docs/NEW_FEATURE.md` |
| Setup script | `/scripts/` | `scripts/setup_new_feature.bat` |
| Test file | `/tests/` | `tests/test_new_feature.py` |
| Example code | `/examples/` | `examples/sample_usage.py` |
| Template | `/templates/` | `templates/new_framework_template.ts` |

### File Naming Conventions

- **Python files**: `snake_case.py`
- **Documentation**: `UPPER_SNAKE_CASE.md`
- **Scripts**: `snake_case.bat` or `snake_case.sh`
- **TypeScript/JavaScript**: `camelCase.ts` or `PascalCase.ts` (for classes)

### Import Paths

Always use absolute imports from `app`:
```python
# ✅ Good
from app.core.llm_client_direct import DirectCopilotClient
from app.generators.agentic_script_agent import AgenticScriptAgent

# ❌ Bad
from core.llm_client_direct import DirectCopilotClient
from ..generators.agentic_script_agent import AgenticScriptAgent
```

## 📚 Related Documentation

- [README.md](../README.md) - Main project documentation
- [COPILOT_DIRECT_SDK.md](COPILOT_DIRECT_SDK.md) - Direct SDK implementation
- [QUICKSTART_COPILOT_DIRECT.md](QUICKSTART_COPILOT_DIRECT.md) - 5-minute setup guide
- [MCP_INTEGRATION.md](MCP_INTEGRATION.md) - MCP server integration
- [RUNTIME_SELF_HEALING.md](RUNTIME_SELF_HEALING.md) - Self-healing test guide

## 🔍 Finding Files

### Common Locations

| Looking for... | Check... |
|----------------|----------|
| Core utilities | `/app/core/` |
| API endpoints | `/app/api/` |
| Test generation logic | `/app/generators/` |
| Recording functionality | `/app/recorder/` |
| Setup instructions | `/docs/QUICKSTART_*.md` |
| Troubleshooting | `/docs/*_TROUBLESHOOTING.md` |
| Architecture | `/docs/*_ARCHITECTURE.md` |
| Setup scripts | `/scripts/` |

### Quick Search Commands

```powershell
# Find Python files containing text
Get-ChildItem -Recurse -Filter "*.py" | Select-String "DirectCopilotClient"

# List all documentation
Get-ChildItem docs/*.md

# Find all test files
Get-ChildItem tests/test_*.py
```

---

**Last Updated**: After complete project reorganization and Direct SDK migration

**Maintained By**: Project team

**Need Help?** See [README.md](../README.md) or check [docs/](.) for guides.
