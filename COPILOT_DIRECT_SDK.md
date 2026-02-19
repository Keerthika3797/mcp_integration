# GitHub Copilot Direct SDK Configuration

## Overview

This guide shows how to use GitHub Copilot API **directly** with a token, bypassing the VS Code extension bridge.

## Architecture Comparison

### Previous (VS Code Bridge):
```
Python Code → HTTP (localhost:3030) → VS Code Extension → VS Code API → GitHub Copilot
```

### New (Direct SDK):
```
Python Code → HTTPS → GitHub Copilot API (with token authentication)
```

## Benefits

✅ **No VS Code dependency** - Works in any IDE (PyCharm, VSCode, Terminal)  
✅ **Simpler architecture** - Direct API calls, no bridge needed  
✅ **Better performance** - No localhost proxy overhead  
✅ **Easier deployment** - No VS Code extension to manage  
✅ **Same interface** - Drop-in replacement for existing code  

## Setup

### 1. Get GitHub Token

You need a GitHub Personal Access Token with Copilot access:

1. Go to https://github.com/settings/tokens
2. Click "Generate new token" → "Generate new token (classic)"
3. Give it a name: `Copilot API Access`
4. Select scopes:
   - ✅ `copilot` (if available)
   - ✅ `read:user`
   - ✅ `user:email`
5. Click "Generate token"
6. **Copy the token** (you won't see it again)

**Alternative: Use GitHub Copilot Token**
If you have an active Copilot subscription, you can extract your session token:
1. Open VS Code
2. Open Developer Tools (Help → Toggle Developer Tools)
3. Go to Network tab
4. Make a Copilot request
5. Find a request to `api.githubcopilot.com`
6. Copy the `Authorization: Bearer <token>` header value

### 2. Configure Environment

Add to your `.env` file:

```bash
# GitHub Copilot Direct SDK Configuration
GITHUB_TOKEN=ghp_your_token_here

# Optional: Choose model (default: gpt-4)
COPILOT_MODEL=gpt-4
# COPILOT_MODEL=claude-sonnet-4.5
# COPILOT_MODEL=gpt-3.5-turbo

# Optional: Temperature (default: 0.2)
COPILOT_TEMPERATURE=0.2
```

### 3. Switch to Direct Mode

#### Option A: Use the Switcher Script (Recommended)

```bash
python switch_copilot_mode.py direct
```

This will:
- Update all imports to use `llm_client_direct`
- Configure environment for direct API access
- Show verification steps

#### Option B: Manual Switch

Update your imports:

**Before:**
```python
from app.core.llm_client_copilot import CopilotClient
```

**After:**
```python
from app.core.llm_client_direct import DirectCopilotClient as CopilotClient
```

Or simply:
```python
from app.core.llm_client_direct import CopilotClient
```

### 4. Verify Setup

```bash
python verify_copilot_direct.py
```

This will:
- Check if `GITHUB_TOKEN` is set
- Test API connection
- Verify authentication
- Show available models

## Usage

The direct client maintains the **exact same interface** as the bridge client:

```python
from app.core.llm_client_direct import CopilotClient

# Initialize client
client = CopilotClient(temperature=0.2, model="gpt-4")

# Generate code
response = client.invoke("Generate a Playwright login test")
print(response.content)

# Self-healing
from app.core.llm_client_direct import ask_llm_to_self_heal

fixed_script = ask_llm_to_self_heal(
    failed_script=test_code,
    logs=error_logs,
    ui_crawl=dom_data
)
```

## API Models

GitHub Copilot API supports multiple models:

| Model | Description | Best For |
|-------|-------------|----------|
| `gpt-4` | Default, most capable | Complex code generation |
| `gpt-3.5-turbo` | Faster, cheaper | Simple tasks |
| `claude-sonnet-4.5` | Anthropic Claude | Advanced reasoning |

Set via environment variable:
```bash
COPILOT_MODEL=gpt-4
```

Or in code:
```python
client = CopilotClient(model="claude-sonnet-4.5")
```

## Switching Back to VS Code Bridge

If you need to switch back to the VS Code bridge:

```bash
python switch_copilot_mode.py bridge
```

This will:
- Restore imports to use `llm_client_copilot`
- Update environment for localhost bridge
- Provide instructions to start VS Code extension

## Troubleshooting

### Authentication Failed (401)

**Problem:** `Authentication failed. Please check your GITHUB_TOKEN`

**Solutions:**
1. Verify token is valid: https://github.com/settings/tokens
2. Ensure token has required scopes
3. Check token hasn't expired
4. Try generating a new token

### Rate Limit Exceeded (429)

**Problem:** `Rate limit exceeded. Please try again later.`

**Solutions:**
1. Wait a few minutes before retrying
2. Reduce request frequency
3. Check your Copilot plan limits
4. Consider upgrading to Copilot Business

### Model Not Available

**Problem:** Specific model (e.g., Claude) not working

**Solutions:**
1. Try default model (gpt-4):
   ```bash
   COPILOT_MODEL=gpt-4
   ```
2. Check available models in your plan
3. Ensure model name is correct

### Connection Timeout

**Problem:** Requests timing out

**Solutions:**
1. Check internet connection
2. Verify firewall/proxy settings
3. Increase timeout in code:
   ```python
   client.invoke(prompt, timeout=300)  # 5 minutes
   ```

## Comparison: Bridge vs Direct

| Feature | VS Code Bridge | Direct SDK |
|---------|---------------|------------|
| **Setup** | Install extension, run server | Add token to .env |
| **Dependencies** | VS Code + Extension | Python requests only |
| **Performance** | Localhost proxy overhead | Direct API calls |
| **IDE Support** | Requires VS Code running | Works anywhere |
| **Authentication** | VS Code session | GitHub token |
| **Models** | Limited by VS Code API | Full API access |
| **Debugging** | Check VS Code console | Standard HTTP logs |
| **Production** | Complex deployment | Simple token config |

## Security Notes

⚠️ **Important:**

1. **Never commit tokens** to Git
   - Add `.env` to `.gitignore`
   - Use `.env.template` for examples

2. **Token permissions**
   - Use minimal required scopes
   - Rotate tokens regularly
   - Use organization tokens in production

3. **Token storage**
   - Store in environment variables
   - Use secret management in production
   - Never hardcode in source files

## Production Deployment

For production environments:

1. **Use environment variables:**
   ```bash
   export GITHUB_TOKEN=your_token
   ```

2. **Or use secret management:**
   - AWS Secrets Manager
   - Azure Key Vault
   - HashiCorp Vault

3. **Set in deployment config:**
   ```yaml
   # docker-compose.yml
   environment:
     - GITHUB_TOKEN=${GITHUB_TOKEN}
   ```

## Next Steps

1. ✅ Get GitHub token
2. ✅ Add to `.env` file
3. ✅ Run switcher: `python switch_copilot_mode.py direct`
4. ✅ Verify: `python verify_copilot_direct.py`
5. ✅ Test with your application

## Support

- **GitHub Copilot Docs:** https://docs.github.com/copilot
- **API Documentation:** https://github.com/features/copilot
- **Token Management:** https://github.com/settings/tokens
