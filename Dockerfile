# ----------------------------------------
# Stage 1: Builder
# ----------------------------------------
FROM python:3.12-slim AS builder

# Copy uv binaries into the builder stage
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Set working directory for the builder
WORKDIR /app

# Enable bytecode compilation for faster startup
ENV UV_COMPILE_BYTECODE=1 

# Copy ONLY the lockfile and pyproject.toml first. 
# This caches the dependency installation step if your source code changes but dependencies do not.
COPY uv.lock pyproject.toml /app/

# Install the project's dependencies into an isolated virtual environment under /app/.venv
# --no-install-project ensures we only install dependencies, not the source code yet.
RUN uv sync --frozen --no-install-project --no-dev

# ----------------------------------------
# Stage 2: Runner
# ----------------------------------------
FROM python:3.12-slim AS runner

# Ensure output is unbuffered so logs work correctly in Docker
ENV PYTHONUNBUFFERED=1
# Put the virtual environment generated in the builder stage on the PATH
ENV PATH="/app/.venv/bin:$PATH"

WORKDIR /app

# Copy the pre-built virtual environment from the builder stage
COPY --from=builder /app/.venv /app/.venv

# Copy the actual source code of your project
COPY . /app

# Set PYTHONPATH so Python can find the source code in src/
ENV PYTHONPATH="/app/src"

# Run the application through python directly instead of relying on the entrypoint script
CMD ["python", "-m", "google_adk_project.main"]
