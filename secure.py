"""
API Key Management Examples - Insecure vs Secure


This file demonstrates both insecure and secure ways to handle API keys.
For educational purposes only.


Author: Cisco Development Team
Date: February 5, 2026
"""


import os



# ============================================================================
# INSECURE METHOD - DO NOT USE IN PRODUCTION!
# ============================================================================


def get_api_key_insecure():
    """
    ⚠️ INSECURE: Returns a hardcoded API key.
    
    WARNING: This is a security vulnerability! 
    Never hardcode sensitive information like API keys in your source code.
    
    Risks:
    - API key exposed in version control (Git history)
    - Anyone with code access can steal the key
    - Key visible in code reviews, logs, etc.
    
    Returns:
        str: Hardcoded API key (INSECURE!)
    """
    # WARNING: This is a hardcoded API key and should NEVER be used in production!
    api_key = "12345-ABCDE-SECRET-KEY"
    return api_key



# ============================================================================
# SECURE METHOD - RECOMMENDED APPROACH
# ============================================================================


def get_api_key_secure():
    """
    ✅ SECURE: Retrieves API key from environment variables.
    
    This is the recommended way to manage sensitive information:
    - API key stored outside source code
    - Different keys for dev/staging/production
    - No risk of committing secrets to version control
    
    Environment Setup:
        Windows: set API_KEY=your-key-here
        Linux/Mac: export API_KEY=your-key-here
        
    Returns:
        str: API key from environment variable
        
    Raises:
        ValueError: If API_KEY environment variable is not set
    """
    api_key = os.getenv("API_KEY")
    
    if not api_key:
        raise ValueError(
            "API_KEY environment variable is not set. "
            "Please set it before running the application.\n"
            "Windows: set API_KEY=your-key-here\n"
            "Linux/Mac: export API_KEY=your-key-here"
        )
    
    return api_key



def get_api_key_secure_with_default():
    """
    ✅ SECURE: Retrieves API key with a fallback for development.
    
    Uses environment variable, but allows a default for local development.
    Still better than hardcoding in production code.
    
    Returns:
        str: API key from environment or default
    """
    # Get from environment or use development default
    api_key = os.getenv("API_KEY", "dev-key-for-testing-only")
    
    if api_key == "dev-key-for-testing-only":
        print("⚠️  Warning: Using default development API key. Set API_KEY env variable for production.")
    
    return api_key

