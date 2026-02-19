"""
Verify GitHub Copilot Direct SDK Setup
Tests API connection and authentication
"""
import os
import sys
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def check_github_token():
    """Check if GITHUB_TOKEN is configured"""
    token = os.getenv("GITHUB_TOKEN")
    
    if not token:
        print("❌ GITHUB_TOKEN not found in environment")
        print("\n📋 Setup steps:")
        print("   1. Get token from: https://github.com/settings/tokens")
        print("   2. Add to .env file: GITHUB_TOKEN=your_token_here")
        print("   3. Run this script again")
        return False
    
    if token == "your_github_token_here" or token == "your_github_personal_access_token":
        print("❌ GITHUB_TOKEN is still the template value")
        print("\n📋 Please replace with your actual GitHub token")
        print("   Get it from: https://github.com/settings/tokens")
        return False
    
    print(f"✅ GITHUB_TOKEN found (length: {len(token)} chars)")
    return token


def verify_github_api(token):
    """Verify GitHub token is valid"""
    print("\n🔍 Verifying GitHub authentication...")
    
    try:
        response = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json"
            },
            timeout=10
        )
        
        if response.status_code == 200:
            user_data = response.json()
            username = user_data.get("login", "Unknown")
            print(f"✅ Authenticated as: {username}")
            return True
        elif response.status_code == 401:
            print("❌ Authentication failed (401)")
            print("   Token is invalid or expired")
            print("   Generate new token: https://github.com/settings/tokens")
            return False
        else:
            print(f"⚠️  Unexpected response: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ GitHub API error: {e}")
        return False


def test_copilot_api(token):
    """Test GitHub Copilot API connection"""
    print("\n🤖 Testing Copilot API connection...")
    
    api_url = "https://api.githubcopilot.com/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Editor-Version": "vscode/1.85.0",
        "Editor-Plugin-Version": "copilot/1.150.0",
        "User-Agent": "GitHubCopilotChat/1.150.0",
    }
    
    payload = {
        "messages": [
            {
                "role": "user",
                "content": "Say 'Hello from Direct SDK!' and nothing else"
            }
        ],
        "model": "gpt-4",
        "temperature": 0.1,
        "max_tokens": 50,
        "stream": False
    }
    
    try:
        print("   Sending test request...")
        response = requests.post(
            api_url,
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # Extract response content
            if "choices" in data and len(data["choices"]) > 0:
                content = data["choices"][0]["message"]["content"]
                print(f"✅ Copilot API working!")
                print(f"   Response: {content}")
                return True
            else:
                print("⚠️  Unexpected response format")
                print(f"   Response: {data}")
                return False
                
        elif response.status_code == 401:
            print("❌ Copilot API authentication failed")
            print("   Your token may not have Copilot access")
            print("   Ensure you have an active Copilot subscription")
            return False
            
        elif response.status_code == 429:
            print("⚠️  Rate limit exceeded")
            print("   Wait a few minutes and try again")
            return False
            
        else:
            print(f"❌ Copilot API error: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Request timeout")
        print("   Check your internet connection")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_direct_client():
    """Test the DirectCopilotClient class"""
    print("\n🧪 Testing DirectCopilotClient class...")
    
    try:
        from app.core.llm_client_direct import DirectCopilotClient
        
        print("✅ Import successful")
        
        # Create client instance
        client = DirectCopilotClient(temperature=0.1, model="gpt-4")
        print("✅ Client initialized")
        
        # Test invoke method
        print("   Sending test prompt...")
        response = client.invoke("Write hello in Python")
        
        if response and response.content:
            print(f"✅ Client working correctly!")
            print(f"   Response preview: {response.content[:100]}...")
            return True
        else:
            print("⚠️  Empty response")
            return False
            
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("   Make sure llm_client_direct.py exists in app/core/")
        return False
    except Exception as e:
        print(f"❌ Client error: {e}")
        return False


def show_configuration():
    """Show current configuration"""
    print("\n⚙️  Current Configuration:")
    print(f"   COPILOT_MODE: {os.getenv('COPILOT_MODE', 'not set')}")
    print(f"   COPILOT_MODEL: {os.getenv('COPILOT_MODEL', 'gpt-4 (default)')}")
    print(f"   COPILOT_TEMPERATURE: {os.getenv('COPILOT_TEMPERATURE', '0.2 (default)')}")


def main():
    print("=" * 60)
    print("GitHub Copilot Direct SDK Verification")
    print("=" * 60)
    
    # Check token exists
    token = check_github_token()
    if not token:
        sys.exit(1)
    
    # Verify GitHub authentication
    if not verify_github_api(token):
        sys.exit(1)
    
    # Test Copilot API
    if not test_copilot_api(token):
        print("\n⚠️  Copilot API test failed")
        print("   This might be normal if:")
        print("   - You don't have Copilot subscription")
        print("   - Token doesn't have Copilot access")
        print("   - You're using a different authentication method")
        sys.exit(1)
    
    # Test DirectCopilotClient
    if not test_direct_client():
        sys.exit(1)
    
    # Show configuration
    show_configuration()
    
    print("\n" + "=" * 60)
    print("✅ All checks passed!")
    print("🚀 Ready to use Direct Copilot SDK")
    print("=" * 60)
    
    print("\n📖 Next steps:")
    print("   1. Start your application")
    print("   2. Check logs for [COPILOT DIRECT] messages")
    print("   3. See COPILOT_DIRECT_SDK.md for advanced usage")


if __name__ == "__main__":
    main()
