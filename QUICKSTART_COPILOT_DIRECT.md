# Quick Start: GitHub Copilot Direct SDK

Get started with the direct Copilot SDK in 5 minutes!

## Prerequisites

- ✅ Python 3.8+
- ✅ GitHub account with Copilot subscription
- ✅ Internet connection

## Steps

### 1. Generate GitHub Token (2 minutes)

1. Visit: https://github.com/settings/tokens
2. Click **"Generate new token (classic)"**
3. Name it: `Copilot API Access`
4. Select scopes:
   - ✅ `read:user`
   - ✅ `user:email`
5. Click **"Generate token"**
6. **Copy the token** (starts with `ghp_`)

### 2. Configure Environment (1 minute)

Copy `.env.template` to `.env`:

```bash
cp .env.template .env
```

Edit `.env` and update:

```bash
# Change this line:
GITHUB_TOKEN=your_github_personal_access_token

# To your actual token:
GITHUB_TOKEN=ghp_your_actual_token_here

# Set mode to direct:
COPILOT_MODE=direct
```

### 3. Switch to Direct Mode (30 seconds)

```bash
python switch_copilot_mode.py direct
```

Expected output:
```
🔄 Switching to DIRECT mode...
✅ Updated 15 files to use Direct SDK
✅ .env file updated
🎉 Successfully switched to DIRECT mode!
```

### 4. Verify Setup (1 minute)

```bash
python verify_copilot_direct.py
```

Expected output:
```
✅ GITHUB_TOKEN found
✅ Authenticated as: YourUsername
✅ Copilot API working!
✅ Client initialized
✅ All checks passed!
```

### 5. Test It! (30 seconds)

Create a test file `test_copilot.py`:

```python
from app.core.llm_client_direct import DirectCopilotClient

# Create client
client = DirectCopilotClient(temperature=0.2)

# Ask a question
response = client.invoke("Write a hello world function in Python")

# Print response
print(response.content)
```

Run it:

```bash
python test_copilot.py
```

You should see generated Python code!

## What Just Happened?

✅ **No VS Code needed** - Works in any IDE (PyCharm, Terminal, etc.)  
✅ **Direct API access** - Calls GitHub Copilot API directly  
✅ **Token authentication** - Uses your GitHub token  
✅ **Same interface** - Drop-in replacement for existing code  

## Architecture

**Before (Bridge Mode):**
```
Your Code → localhost:3030 → VS Code Extension → Copilot
```

**After (Direct Mode):**
```
Your Code → Copilot API (with token)
```

## Troubleshooting

### "GITHUB_TOKEN not found"

Make sure `.env` file exists and contains:
```bash
GITHUB_TOKEN=ghp_your_token_here
```

### "Authentication failed"

1. Check token is valid: https://github.com/settings/tokens
2. Ensure you have Copilot subscription
3. Verify token has required scopes
4. Try generating a new token

### "Import error"

Make sure you ran:
```bash
python switch_copilot_mode.py direct
```

## Next Steps

### For Development

- ✅ Your application now uses Direct SDK
- ✅ Check logs for `[COPILOT DIRECT]` messages
- ✅ No need to run VS Code or extension

### For Production

See [COPILOT_DIRECT_SDK.md](COPILOT_DIRECT_SDK.md) for:
- Environment variable setup
- Secret management
- Docker deployment
- Rate limiting

### Advanced Usage

```python
from app.core.llm_client_direct import DirectCopilotClient

# Use different model
client = DirectCopilotClient(
    model="claude-sonnet-4.5",
    temperature=0.1
)

# Conversation mode
messages = [
    {"role": "system", "content": "You are a test automation expert"},
    {"role": "user", "content": "Generate a login test"}
]
response = client.invoke_with_messages(messages)
```

## Switching Back to Bridge

If you need VS Code bridge again:

```bash
python switch_copilot_mode.py bridge
```

## Support

- 📖 **Full Documentation:** [COPILOT_DIRECT_SDK.md](COPILOT_DIRECT_SDK.md)
- 🔧 **Token Management:** https://github.com/settings/tokens
- 💬 **GitHub Copilot Docs:** https://docs.github.com/copilot

## Comparison

| Feature | Bridge Mode | Direct Mode |
|---------|-------------|-------------|
| **Setup Time** | 10 minutes | 5 minutes |
| **VS Code Required** | ✅ Yes | ❌ No |
| **Dependencies** | Extension + Server | Token only |
| **Works In** | Any IDE (via bridge) | Any IDE |
| **Performance** | Localhost proxy | Direct API |
| **Debugging** | VS Code console | Python logs |
| **Production** | Complex | Simple |

## Success Checklist

- [ ] Generated GitHub token
- [ ] Added token to `.env` file
- [ ] Ran `switch_copilot_mode.py direct`
- [ ] Ran `verify_copilot_direct.py` (all passed)
- [ ] Tested with simple script
- [ ] Logs show `[COPILOT DIRECT]` messages

If all checked, you're ready! 🚀

---

**Pro Tip:** Keep your token secure:
- Never commit `.env` to Git
- Use environment variables in production
- Rotate tokens regularly
