"""
Example configuration file.
Copy this to config.py and update with your settings.
"""

# Provider: "grok" or "openai"
PROVIDER = "grok"

# Grok API Configuration
GROK_API_KEY = "your-grok-api-key-here"

# OpenAI API Configuration (if using OpenAI)
OPENAI_API_KEY = "your-openai-api-key-here"

# Model Configuration
# For Grok: "grok-beta" or other available models
# For OpenAI: "gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo", etc.
MODEL_NAME = "grok-beta"

# Temperature for extraction (lower = more deterministic)
TEMPERATURE = 0.1
