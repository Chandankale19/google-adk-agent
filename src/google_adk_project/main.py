"""
main.py
====================================================================

Production entry point for the Research & Writing Multi-Agent System.

This module launches the HTTP API server responsible for exposing the
AI agents built using the Google Agent Development Kit (ADK).

The server is built using FastAPI and executed using the Uvicorn ASGI
server.

--------------------------------------------------------------------

SYSTEM ARCHITECTURE
--------------------------------------------------------------------

Client Request
      │
      ▼
FastAPI Application
      │
      ├── "/"          → Root endpoint (service information)
      ├── "/health"    → Health check endpoint
      ├── "/docs"      → Swagger documentation
      └── "/v1/*"      → ADK AgentServer
                           │
                           ▼
                       Host Agent
                           │
                           ▼
                      Manager Agent
                           │
                ┌──────────┴──────────┐
                ▼                     ▼
         Researcher Agent       Writer Agent

--------------------------------------------------------------------

FEATURES
--------------------------------------------------------------------

• Production-grade logging
• Environment validation
• Graceful shutdown handling
• Runtime failure protection
• AgentServer isolation layer
• Health monitoring endpoints
• Clean startup lifecycle

--------------------------------------------------------------------

Author: Production AI Architecture
"""

from __future__ import annotations

import logging
import os
import signal
import sys
from typing import Optional

import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from google.adk.runtime import AgentServer
from google_adk_project.agents.host_agent import host_agent


# =============================================================================
# GLOBAL LOGGER
# =============================================================================

logger = logging.getLogger(__name__)


# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================

def configure_logging() -> None:
    """
    Configure global logging for the entire application.

    Logging is configured once during application startup and will
    propagate across all modules including agents.

    Logging Features
    ----------------
    • Structured log format
    • Timestamped logs
    • Environment configurable log levels
    • Compatible with Docker / Kubernetes logging
    • Suppresses verbose uvicorn access logs

    Environment Variables
    ---------------------
    LOG_LEVEL : str
        Logging verbosity level.

        Supported values:
            DEBUG
            INFO
            WARNING
            ERROR
            CRITICAL

        Default: INFO

    Raises
    ------
    ValueError
        If an invalid log level is supplied.
    """

    try:

        log_level = os.getenv("LOG_LEVEL", "INFO").upper()

        if log_level not in [
            "DEBUG",
            "INFO",
            "WARNING",
            "ERROR",
            "CRITICAL",
        ]:
            raise ValueError(f"Invalid LOG_LEVEL: {log_level}")

        logging.basicConfig(
            level=log_level,
            format=(
                "%(asctime)s | "
                "%(levelname)s | "
                "%(name)s | "
                "%(message)s"
            ),
            handlers=[logging.StreamHandler(sys.stdout)],
        )

        logging.getLogger("uvicorn.access").setLevel(logging.WARNING)

        logger.info("Logging configured successfully.")

    except Exception as exc:

        print("CRITICAL: Logging configuration failed", exc)

        raise


# =============================================================================
# ENVIRONMENT VALIDATION
# =============================================================================

def validate_environment() -> None:
    """
    Validate critical environment variables required by the system.

    This step prevents runtime failures due to missing credentials
    or configuration values.

    Required Variables
    ------------------

    GEMINI_API_KEY
        Required for LLM calls.

    HOST
        Optional server host binding.

    PORT
        Optional server port.

    Raises
    ------
    RuntimeError
        If any required environment variable is missing.
    """

    required_vars = [
        "GEMINI_API_KEY",
    ]

    try:

        for var in required_vars:

            if not os.getenv(var):

                raise RuntimeError(
                    f"Missing required environment variable: {var}"
                )

        logger.info("Environment validation successful.")

    except Exception:

        logger.exception("Environment validation failed")

        raise


# =============================================================================
# AGENT SERVER INITIALIZATION
# =============================================================================

def create_agent_server() -> AgentServer:
    """
    Create the ADK AgentServer instance.

    This function builds the ASGI-compatible server that
    exposes all agents via HTTP endpoints.

    Responsibilities
    ----------------

    • Registers root agents
    • Configures API version
    • Enables OpenAPI schema
    • Integrates with FastAPI runtime

    Returns
    -------
    AgentServer
        Configured ADK runtime instance.

    Raises
    ------
    RuntimeError
        If agent initialization fails.
    """

    try:

        server = AgentServer(
            agents=[host_agent],
            api_version="v1",
            title="Research & Writing Agent API",
        )

        logger.info("AgentServer initialized successfully.")

        return server

    except Exception as exc:

        logger.exception("Failed to initialize AgentServer")

        raise RuntimeError(
            "AgentServer initialization failure"
        ) from exc


# =============================================================================
# FASTAPI APPLICATION BUILDER
# =============================================================================

def create_application() -> FastAPI:
    """
    Create the main FastAPI application.

    This function wraps the ADK AgentServer inside a FastAPI
    application and adds infrastructure endpoints.

    Infrastructure Endpoints
    ------------------------

    "/"        → service metadata
    "/health"  → health check

    Returns
    -------
    FastAPI
        Fully configured application instance.

    Raises
    ------
    RuntimeError
        If application creation fails.
    """

    try:

        app = FastAPI(
            title="Research & Writing Agent API",
            version="1.0.0",
            description="Production Multi-Agent System API",
        )

        # ---------------------------------------------------------
        # ROOT ENDPOINT
        # ---------------------------------------------------------

        @app.get("/")
        async def root():
            """
            Root endpoint used to confirm service availability.
            """

            return JSONResponse(
                {
                    "service": "Research & Writing Agent API",
                    "status": "running",
                    "docs": "/docs",
                    "health": "/health",
                    "agents": "/v1/agents",
                }
            )

        # ---------------------------------------------------------
        # HEALTH ENDPOINT
        # ---------------------------------------------------------

        @app.get("/health")
        async def health_check():
            """
            Health check endpoint used by monitoring systems.

            Returns
            -------
            JSON
                Service health status.
            """

            return JSONResponse(
                {
                    "status": "healthy"
                }
            )

        # ---------------------------------------------------------
        # MOUNT AGENT SERVER
        # ---------------------------------------------------------

        agent_server = create_agent_server()

        app.mount("/v1", agent_server)

        logger.info("FastAPI application initialized.")

        return app

    except Exception as exc:

        logger.exception("Application creation failed")

        raise RuntimeError(
            "FastAPI initialization failure"
        ) from exc


# =============================================================================
# SHUTDOWN HANDLERS
# =============================================================================

def register_shutdown_handlers() -> None:
    """
    Register OS signal handlers for graceful shutdown.

    Handles signals such as:
    - SIGINT  (Ctrl+C)
    - SIGTERM (Docker/Kubernetes stop)

    This ensures:
    - Active requests finish
    - Logs flush properly
    - Server exits cleanly
    """

    def shutdown_handler(signum, frame):
        """
        Internal shutdown callback.

        Parameters
        ----------
        signum : int
            Signal number received.

        frame : FrameType
            Current execution frame.
        """

        logger.warning(
            "Shutdown signal received (signal=%s). "
            "Stopping server gracefully.",
            signum,
        )

        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown_handler)
    signal.signal(signal.SIGTERM, shutdown_handler)


# =============================================================================
# SERVER STARTUP
# =============================================================================

def start_server(
    host: Optional[str] = None,
    port: Optional[int] = None,
) -> None:
    """
    Start the Uvicorn ASGI server.

    Parameters
    ----------
    host : Optional[str]
        Server bind host.

    port : Optional[int]
        Server port.

    Environment Fallback
    --------------------

    HOST = 0.0.0.0
    PORT = 8000
    """

    try:

        host = host or os.getenv("HOST", "0.0.0.0")
        port = port or int(os.getenv("PORT", "8000"))

        logger.info(
            "Starting API server on %s:%s",
            host,
            port,
        )

        app = create_application()

        uvicorn.run(
            app,
            host=host,
            port=port,
            log_level="info",
            access_log=True,
        )

    except KeyboardInterrupt:

        logger.warning("Server stopped by user.")

    except OSError as exc:

        logger.exception("Port binding failure")

        raise RuntimeError(
            "Server failed to bind to port"
        ) from exc

    except Exception as exc:

        logger.exception("Fatal server error")

        raise RuntimeError(
            "Unexpected server crash"
        ) from exc


# =============================================================================
# CLI ENTRYPOINT
# =============================================================================

def start() -> None:
    """
    CLI entrypoint for launching the agent platform.

    Execution Steps
    ---------------

    1. Configure logging
    2. Validate environment
    3. Register shutdown handlers
    4. Launch server
    """

    configure_logging()

    logger.info("Starting Multi-Agent System...")

    validate_environment()

    register_shutdown_handlers()

    start_server()


# =============================================================================
# SCRIPT EXECUTION
# =============================================================================

if __name__ == "__main__":
    start()