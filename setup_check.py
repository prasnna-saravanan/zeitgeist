"""
Setup verification script for the Zeitgeist Agent.
Run this to ensure all APIs and services are properly configured.
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()


def check_env_var(name: str, description: str) -> bool:
    """Check if an environment variable is set."""
    value = os.getenv(name)
    if value and value != f"your_{name.lower()}_here":
        print(f"✅ {name}: Set")
        return True
    else:
        print(f"❌ {name}: Missing or not configured")
        print(f"   → {description}")
        return False


def main():
    """Run all setup checks."""
    print("=" * 80)
    print("🔍 ZEITGEIST AGENT - SETUP CHECK")
    print("=" * 80)
    print()
    
    all_good = True
    
    print("Checking environment variables...")
    print()
    
    # Check Firecrawl
    all_good &= check_env_var(
        "FIRECRAWL_API_KEY",
        "Get your API key from https://firecrawl.dev"
    )

    # Check Google Cloud
    all_good &= check_env_var(
        "GOOGLE_CLOUD_PROJECT",
        "Your GCP project ID with Vertex AI enabled"
    )
    
    credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if credentials_path and os.path.exists(credentials_path):
        print(f"✅ GOOGLE_APPLICATION_CREDENTIALS: Set and file exists")
    else:
        print(f"❌ GOOGLE_APPLICATION_CREDENTIALS: Missing or file not found")
        print(f"   → Path to your service account JSON key file")
        all_good = False
    
    # Check LangFuse
    all_good &= check_env_var(
        "LANGFUSE_SECRET_KEY",
        "Get from https://cloud.langfuse.com"
    )
    all_good &= check_env_var(
        "LANGFUSE_PUBLIC_KEY",
        "Get from https://cloud.langfuse.com"
    )
    all_good &= check_env_var(
        "LANGFUSE_HOST",
        "Should be https://cloud.langfuse.com"
    )
    
    print()
    print("=" * 80)
    
    if all_good:
        print("✅ All checks passed! You're ready to run the agent.")
        print()
        print("Next steps:")
        print("  1. Update sprint_brief.json with your LinkedIn URL")
        print("  2. Run: python agent.py")
        return 0
    else:
        print("❌ Some checks failed. Please configure missing items.")
        print()
        print("To fix:")
        print("  1. Copy .env.example to .env")
        print("  2. Fill in your API keys and credentials")
        print("  3. Run this script again")
        return 1


if __name__ == "__main__":
    sys.exit(main())
