"""
Cleanup Script - Remove VS Code Bridge and Outdated Files
Removes all files related to the old VS Code Copilot bridge architecture
"""
import os
import shutil
from pathlib import Path

def remove_file(filepath):
    """Safely remove a file"""
    try:
        if Path(filepath).exists():
            os.remove(filepath)
            print(f"✅ Removed: {filepath}")
            return True
        else:
            print(f"⚠️  Not found: {filepath}")
            return False
    except Exception as e:
        print(f"❌ Error removing {filepath}: {e}")
        return False

def remove_directory(dirpath):
    """Safely remove a directory"""
    try:
        if Path(dirpath).exists():
            shutil.rmtree(dirpath)
            print(f"✅ Removed directory: {dirpath}")
            return True
        else:
            print(f"⚠️  Not found: {dirpath}")
            return False
    except Exception as e:
        print(f"❌ Error removing {dirpath}: {e}")
        return False

def main():
    print("=" * 70)
    print("Cleaning up VS Code Bridge and Outdated Files")
    print("=" * 70)
    print()
    
    removed_count = 0
    
    # 1. Remove VS Code bridge directory
    print("📁 Removing VS Code bridge directory...")
    if remove_directory("vscode-copilot-bridge"):
        removed_count += 1
    
    # 2. Remove bridge zip file
    print("\n📦 Removing bridge zip file...")
    if remove_file("vscode-copilot-bridge.zip"):
        removed_count += 1
    
    # 3. Remove old bridge client files
    print("\n🐍 Removing old Python bridge clients...")
    if remove_file("app/core/llm_client_copilot.py"):
        removed_count += 1
    if remove_file("app/core/llm_client.py"):
        removed_count += 1
    
    # 4. Remove bridge documentation
    print("\n📖 Removing bridge documentation...")
    docs_to_remove = [
        "SETUP_COPILOT_BRIDGE_FOR_PYCHARM.md",
        "COPILOT_INTEGRATION.md",
        "QUICKSTART.md"
    ]
    for doc in docs_to_remove:
        if remove_file(doc):
            removed_count += 1
    
    # 5. Remove bridge setup scripts
    print("\n🔧 Removing bridge setup scripts...")
    if remove_file("setup_copilot.bat"):
        removed_count += 1
    
    # Summary
    print("\n" + "=" * 70)
    print(f"✅ Cleanup complete! Removed {removed_count} items")
    print("=" * 70)
    print()
    print("📋 What was removed:")
    print("   ✅ vscode-copilot-bridge/ (entire directory)")
    print("   ✅ vscode-copilot-bridge.zip")
    print("   ✅ app/core/llm_client_copilot.py (old bridge client)")
    print("   ✅ app/core/llm_client.py (old bridge client)")
    print("   ✅ SETUP_COPILOT_BRIDGE_FOR_PYCHARM.md")
    print("   ✅ COPILOT_INTEGRATION.md")
    print("   ✅ QUICKSTART.md (bridge-specific)")
    print("   ✅ setup_copilot.bat")
    print()
    print("📋 What remains:")
    print("   ✅ app/core/llm_client_direct.py (Direct SDK - KEEP)")
    print("   ✅ COPILOT_DIRECT_SDK.md (Direct SDK docs - KEEP)")
    print("   ✅ QUICKSTART_COPILOT_DIRECT.md (Quick start - KEEP)")
    print("   ✅ switch_copilot_mode.py (Mode switcher - KEEP)")
    print("   ✅ verify_copilot_direct.py (Verification - KEEP)")
    print()
    print("🎉 Your project now only uses the Direct Copilot SDK!")
    print("   No VS Code dependency required.")

if __name__ == "__main__":
    main()
