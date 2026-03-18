# src/google_adk_project/__init__.py
from .agents.host_agent import host_agent as root_agent
# This makes 'root_agent' the default entry point for the CLI
__all__ = ["root_agent"]