#!/usr/bin/env python3
"""Check setup status and configuration."""
import os
import sys
from pathlib import Path

def check_env_file():
    """Check if .env file exists and has required keys."""
    env_path = Path(".env")
    if not env_path.exists():
        print("❌ .env file not found")
        return False
    
    print("✅ .env file exists")
    
    # Check for required keys
    required_keys = ["OPENAI_API_KEY"]
    optional_keys = ["OPENSEARCH_HOST", "OPENSEARCH_PORT", "PDF_PATH"]
    
    with open(env_path) as f:
        content = f.read()
    
    missing_required = []
    for key in required_keys:
        if f"{key}=" in content:
            # Check if it's not the placeholder value
            lines = content.split('\n')
            for line in lines:
                if line.startswith(f"{key}="):
                    value = line.split('=', 1)[1].strip()
                    if value and value != f"your_{key.lower()}_here" and "your_" not in value:
                        print(f"✅ {key} is configured")
                        break
            else:
                missing_required.append(key)
        else:
            missing_required.append(key)
    
    if missing_required:
        print(f"⚠️  Missing or not configured: {', '.join(missing_required)}")
        print("   Please edit .env file and add your API keys")
        return False
    
    return True

def check_opensearch():
    """Check if OpenSearch is accessible."""
    try:
        import requests
        response = requests.get("http://localhost:9200", timeout=2)
        if response.status_code == 200:
            print("✅ OpenSearch is running and accessible")
            return True
    except:
        pass
    
    print("❌ OpenSearch is not accessible at http://localhost:9200")
    print("   Run: ./start_opensearch.sh to start OpenSearch")
    return False

def check_dependencies():
    """Check if required Python packages are installed."""
    required_packages = [
        "mcp", "openai", "opensearchpy", "fastapi", 
        "pdfplumber", "langchain"
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
            print(f"✅ {package} is installed")
        except ImportError:
            missing.append(package)
            print(f"❌ {package} is not installed")
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print("   Run: pip install -r requirements.txt")
        return False
    
    return True

def main():
    """Run all checks."""
    print("🔍 Checking setup status...\n")
    
    checks = [
        ("Dependencies", check_dependencies),
        ("Environment file", check_env_file),
        ("OpenSearch", check_opensearch),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n📋 Checking {name}...")
        results.append(check_func())
    
    print("\n" + "="*50)
    if all(results):
        print("✅ All checks passed! You're ready to go!")
        print("\nNext steps:")
        print("1. Make sure you have a PDF file ready")
        print("2. Run: python init_database.py /path/to/your/document.pdf")
        print("3. Start Web UI: python web_ui.py")
        print("   Or use MCP server in Cursor/Claude")
    else:
        print("⚠️  Some checks failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()

