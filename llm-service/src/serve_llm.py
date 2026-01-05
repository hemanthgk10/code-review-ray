"""
Ray Serve LLM Application for Code Review Bot

This module defines the Ray Serve application that hosts a coding LLM model
using Ray Serve LLM. The application provides an OpenAI-compatible API
endpoint for code review tasks.
"""

import os
from ray.serve.llm import LLMConfig, build_openai_app


def create_llm_app():
    """
    Creates and configures the Ray Serve LLM application.
    
    Configuration is read from environment variables:
    - MODEL_NAME: Model identifier (default: Qwen/Qwen2.5-Coder-3B-Instruct)
    - MAX_MODEL_LEN: Maximum sequence length (default: 8192)
    
    Returns:
        Ray Serve application instance
    """
    # Get configuration from environment variables
    # Default to Qwen2.5-Coder-3B-Instruct for faster local development
    # For better quality, use larger models
    model_name = os.environ.get("MODEL_NAME", "Qwen/Qwen2.5-Coder-3B-Instruct")
    max_model_len = int(os.environ.get("MAX_MODEL_LEN", "8192"))
    
    # Configure LLM
    llm_config_kwargs = {
        "model_id": model_name,
        "engine_kwargs": {
            "max_model_len": max_model_len,
        },
    }
    
    # Enable engine metrics for monitoring (available from Ray 2.51.0+)
    llm_config_kwargs["log_engine_metrics"] = True
    
    llm_config = LLMConfig(**llm_config_kwargs)
    
    # Build OpenAI-compatible app
    app = build_openai_app({"llm_configs": [llm_config]})
    
    return app


# Create and export the app
app = create_llm_app()

