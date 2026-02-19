"""
Direct GitHub Copilot SDK Client
Uses GitHub Copilot API directly with token authentication
No VS Code extension needed
"""
import os
import json
import requests
from typing import Optional, Dict, Any, List

CACHE_FILE = "./locator_cache.json"

# GitHub Copilot API Configuration
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
COPILOT_API_URL = "https://api.githubcopilot.com/chat/completions"


def load_locator_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "r") as f:
            return json.load(f)
    return {}


def save_locator_cache(cache):
    with open(CACHE_FILE, "w") as f:
        json.dump(cache, f, indent=2)


class CopilotResponse:
    """Response wrapper for Copilot API"""
    def __init__(self, content: str):
        self.content = content


class DirectCopilotClient:
    """
    Direct GitHub Copilot API Client
    Authenticates using GitHub token and calls Copilot API directly
    """
    
    def __init__(self, temperature: float = 0.2, model: str = "gpt-4"):
        """
        Initialize Direct Copilot Client
        
        Args:
            temperature: Controls randomness (0.0-1.0)
            model: Model to use (gpt-4, gpt-3.5-turbo, claude-sonnet-4.5, etc.)
        """
        self.temperature = temperature
        self.model = model
        self.api_url = COPILOT_API_URL
        
        if not GITHUB_TOKEN:
            raise ValueError(
                "GITHUB_TOKEN environment variable is required. "
                "Get your token from: https://github.com/settings/tokens"
            )
        
        self.headers = {
            "Authorization": f"Bearer {GITHUB_TOKEN}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Editor-Version": "vscode/1.85.0",
            "Editor-Plugin-Version": "copilot/1.150.0",
            "User-Agent": "GitHubCopilotChat/1.150.0",
        }
    
    def invoke(self, prompt: str, max_tokens: int = 4000) -> CopilotResponse:
        """
        Send a prompt to GitHub Copilot API
        
        Args:
            prompt: The user prompt
            max_tokens: Maximum tokens in response
            
        Returns:
            CopilotResponse with content
        """
        try:
            print(f"[COPILOT DIRECT] Sending request to {self.api_url}")
            print(f"[COPILOT DIRECT] Model: {self.model}, Temperature: {self.temperature}")
            print(f"[COPILOT DIRECT] Prompt length: {len(prompt)} chars")
            
            payload = {
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "model": self.model,
                "temperature": self.temperature,
                "max_tokens": max_tokens,
                "stream": False
            }
            
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=payload,
                timeout=120
            )
            
            # Handle authentication errors
            if response.status_code == 401:
                raise RuntimeError(
                    "Authentication failed. Please check your GITHUB_TOKEN. "
                    "Get it from: https://github.com/settings/tokens"
                )
            
            # Handle rate limiting
            if response.status_code == 429:
                raise RuntimeError("Rate limit exceeded. Please try again later.")
            
            response.raise_for_status()
            
            response_data = response.json()
            
            # Extract content from Copilot API response
            if "choices" in response_data and len(response_data["choices"]) > 0:
                content = response_data["choices"][0]["message"]["content"]
            else:
                content = response_data.get("content", "")
            
            print(f"[COPILOT DIRECT] ✓ Response received (status: {response.status_code})")
            print(f"[COPILOT DIRECT] Response length: {len(content)} chars")
            
            return CopilotResponse(content)
            
        except requests.exceptions.RequestException as e:
            print(f"[COPILOT DIRECT] ✗ Request Error: {e}")
            raise RuntimeError(f"GitHub Copilot API error: {e}")
        except Exception as e:
            print(f"[COPILOT DIRECT] ✗ Error: {e}")
            raise RuntimeError(f"Copilot client error: {e}")
    
    def invoke_with_messages(self, messages: List[Dict[str, str]], max_tokens: int = 4000) -> CopilotResponse:
        """
        Send multiple messages (conversation) to Copilot
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            max_tokens: Maximum tokens in response
            
        Returns:
            CopilotResponse with content
        """
        try:
            print(f"[COPILOT DIRECT] Sending {len(messages)} messages to {self.api_url}")
            
            payload = {
                "messages": messages,
                "model": self.model,
                "temperature": self.temperature,
                "max_tokens": max_tokens,
                "stream": False
            }
            
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=payload,
                timeout=120
            )
            response.raise_for_status()
            
            response_data = response.json()
            
            if "choices" in response_data and len(response_data["choices"]) > 0:
                content = response_data["choices"][0]["message"]["content"]
            else:
                content = response_data.get("content", "")
            
            print(f"[COPILOT DIRECT] ✓ Response received")
            return CopilotResponse(content)
            
        except Exception as e:
            print(f"[COPILOT DIRECT] ✗ Error: {e}")
            raise RuntimeError(f"Copilot API error: {e}")


# Singleton instance
_llm_instance: Optional[DirectCopilotClient] = None


def _ensure_llm() -> DirectCopilotClient:
    """Get or create singleton LLM instance"""
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = DirectCopilotClient(temperature=0.2)
    return _llm_instance


def ask_llm_for_script(structure, existing_script, test_case, enriched_steps, ui_crawl, framework_prompt):
    """
    Generate Playwright test script using Copilot
    
    Args:
        structure: Project structure
        existing_script: Current script template
        test_case: Test case description
        enriched_steps: Steps with locator metadata
        ui_crawl: UI crawl data
        framework_prompt: Framework-specific instructions
        
    Returns:
        Generated TypeScript test code
    """
    prompt = f"""
{framework_prompt}

Rules:
- Follow the exact structure of the existing script (imports, hooks, naming, utils).
- Use enriched steps and test cases to create flows.
- If selectors are invalid, self-heal using the UI crawl data.
- Output only valid code.
 - Prefer Playwright getByRole/getByLabel/getByText when locator metadata is provided.
 - If a step provides a union XPath candidate, use it only as a fallback when getBy* is not viable.
 - Do not invent selectors; use provided 'locators' if present in steps. If missing, attempt minimal inference from UI crawl.

Existing structure:
{structure or "N/A"}

Existing Script:
{existing_script or "N/A"}

Test Case:
{test_case or "N/A"}

Enriched Steps (each may include a 'locators' object with 'playwright', 'xpath', 'css', etc.):
{enriched_steps or "N/A"}

UI Crawl Data:
{ui_crawl or "N/A"}
"""
    llm = _ensure_llm()
    resp = llm.invoke(prompt)
    return resp.content.strip()


def ask_llm_to_self_heal(failed_script, logs, ui_crawl):
    """
    Self-heal failing Playwright test using Copilot
    
    Args:
        failed_script: The failing script
        logs: Execution logs with errors
        ui_crawl: Current UI state
        
    Returns:
        Fixed TypeScript test code
    """
    prompt = f"""
You are debugging a Playwright TypeScript script.

Failing Script:
{failed_script}

Execution Logs:
{logs}

UI Crawl Data:
{ui_crawl or "N/A"}

Task:
- Identify failing locators from logs.
- Replace them using UI crawl or cached mappings.
- If not found, infer correct locators using semantic queries.
- Update the locator cache with old→new mappings.
- Return the full corrected TypeScript script only.
    """
    llm = _ensure_llm()
    resp = llm.invoke(prompt)
    return resp.content.strip()


# For backward compatibility with existing code
CopilotClient = DirectCopilotClient
