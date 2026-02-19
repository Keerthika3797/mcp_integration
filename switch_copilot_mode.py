"""
Switch between VS Code Bridge and Direct Copilot SDK modes
Usage: python switch_copilot_mode.py [bridge|direct]
"""
import sys
import os
import re
from pathlib import Path


def update_imports_to_direct():
    """Update all files to use direct Copilot client"""
    files_updated = []
    
    # Python files that import copilot client
    patterns = [
        ("app/**/*.py", "app"),
        ("tests/**/*.py", "tests"),
        ("*.py", ".")
    ]
    
    for pattern, base in patterns:
        base_path = Path(base)
        if not base_path.exists():
            continue
            
        py_files = list(base_path.rglob("*.py")) if "**" in pattern else list(base_path.glob("*.py"))
        
        for py_file in py_files:
            try:
                content = py_file.read_text(encoding='utf-8')
                original_content = content
                
                # Update import statements
                # From: from app.core.llm_client_copilot import CopilotClient
                # To: from app.core.llm_client_direct import DirectCopilotClient as CopilotClient
                content = re.sub(
                    r'from\s+(\S*?)llm_client_copilot\s+import\s+CopilotClient',
                    r'from \1llm_client_direct import DirectCopilotClient as CopilotClient',
                    content
                )
                
                # Also handle: from .core.llm_client_copilot
                content = re.sub(
                    r'from\s+\.core\.llm_client_copilot\s+import\s+CopilotClient',
                    r'from .core.llm_client_direct import DirectCopilotClient as CopilotClient',
                    content
                )
                
                if content != original_content:
                    py_file.write_text(content, encoding='utf-8')
                    files_updated.append(str(py_file))
                    
            except Exception as e:
                print(f"⚠️  Error updating {py_file}: {e}")
    
    return files_updated


def update_imports_to_bridge():
    """Update all files to use VS Code bridge client"""
    files_updated = []
    
    patterns = [
        ("app/**/*.py", "app"),
        ("tests/**/*.py", "tests"),
        ("*.py", ".")
    ]
    
    for pattern, base in patterns:
        base_path = Path(base)
        if not base_path.exists():
            continue
            
        py_files = list(base_path.rglob("*.py")) if "**" in pattern else list(base_path.glob("*.py"))
        
        for py_file in py_files:
            try:
                content = py_file.read_text(encoding='utf-8')
                original_content = content
                
                # Update import statements back to bridge
                # From: from app.core.llm_client_direct import DirectCopilotClient as CopilotClient
                # To: from app.core.llm_client_copilot import CopilotClient
                content = re.sub(
                    r'from\s+(\S*?)llm_client_direct\s+import\s+DirectCopilotClient\s+as\s+CopilotClient',
                    r'from \1llm_client_copilot import CopilotClient',
                    content
                )
                
                # Also handle relative imports
                content = re.sub(
                    r'from\s+\.core\.llm_client_direct\s+import\s+DirectCopilotClient\s+as\s+CopilotClient',
                    r'from .core.llm_client_copilot import CopilotClient',
                    content
                )
                
                if content != original_content:
                    py_file.write_text(content, encoding='utf-8')
                    files_updated.append(str(py_file))
                    
            except Exception as e:
                print(f"⚠️  Error updating {py_file}: {e}")
    
    return files_updated


def update_env_file(mode):
    """Update .env file with appropriate configuration"""
    env_file = Path(".env")
    
    if mode == "direct":
        comment = "# Direct Copilot SDK (no VS Code bridge needed)\n"
        variables = [
            "COPILOT_MODE=direct",
            "GITHUB_TOKEN=your_github_token_here  # Get from: https://github.com/settings/tokens",
            "# COPILOT_MODEL=gpt-4  # Options: gpt-4, gpt-3.5-turbo, claude-sonnet-4.5",
            "# COPILOT_TEMPERATURE=0.2",
        ]
    else:  # bridge
        comment = "# VS Code Copilot Bridge (requires VS Code extension running)\n"
        variables = [
            "COPILOT_MODE=bridge",
            "COPILOT_BRIDGE_URL=http://localhost:3030",
        ]
    
    try:
        if env_file.exists():
            content = env_file.read_text(encoding='utf-8')
            
            # Remove old copilot config section
            content = re.sub(
                r'# .*?Copilot.*?\n(.*?\n)*?(?=\n# |$)',
                '',
                content,
                flags=re.MULTILINE
            )
        else:
            content = ""
        
        # Add new config at the end
        new_config = "\n" + comment + "\n".join(variables) + "\n"
        
        if not content.endswith("\n"):
            content += "\n"
        content += new_config
        
        env_file.write_text(content, encoding='utf-8')
        return True
    except Exception as e:
        print(f"⚠️  Could not update .env file: {e}")
        return False


def main():
    if len(sys.argv) < 2:
        print("Usage: python switch_copilot_mode.py [bridge|direct]")
        print()
        print("Modes:")
        print("  bridge - Use VS Code extension bridge (localhost:3030)")
        print("  direct - Use GitHub Copilot API directly with token")
        sys.exit(1)
    
    mode = sys.argv[1].lower()
    
    if mode not in ["bridge", "direct"]:
        print(f"❌ Invalid mode: {mode}")
        print("   Use 'bridge' or 'direct'")
        sys.exit(1)
    
    print(f"🔄 Switching to {mode.upper()} mode...\n")
    
    # Update imports
    if mode == "direct":
        files = update_imports_to_direct()
        print(f"✅ Updated {len(files)} files to use Direct SDK")
    else:
        files = update_imports_to_bridge()
        print(f"✅ Updated {len(files)} files to use VS Code Bridge")
    
    if files:
        print("\n📝 Files updated:")
        for f in files[:10]:  # Show first 10
            print(f"   - {f}")
        if len(files) > 10:
            print(f"   ... and {len(files) - 10} more")
    
    # Update .env
    print("\n🔧 Updating .env configuration...")
    if update_env_file(mode):
        print("✅ .env file updated")
    
    # Show next steps
    print(f"\n🎉 Successfully switched to {mode.upper()} mode!\n")
    
    if mode == "direct":
        print("📋 Next steps:")
        print("   1. Get GitHub token: https://github.com/settings/tokens")
        print("   2. Add to .env: GITHUB_TOKEN=your_token_here")
        print("   3. Run: python verify_copilot_direct.py")
        print("   4. Start your application")
        print()
        print("📖 Full documentation: COPILOT_DIRECT_SDK.md")
    else:
        print("📋 Next steps:")
        print("   1. Open VS Code")
        print("   2. Go to vscode-copilot-bridge folder")
        print("   3. Press F5 to start the extension")
        print("   4. Verify bridge running: curl http://localhost:3030/health")
        print("   5. Start your application")
        print()
        print("📖 Full documentation: SETUP_COPILOT_BRIDGE_FOR_PYCHARM.md")


if __name__ == "__main__":
    main()
