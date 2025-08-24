# Use an official Python runtime as a parent image
# We choose a full Debian-based image to ensure system utilities are available
FROM python:3.12-bookworm

# Set the working directory in the container
WORKDIR /app

# 1. Install full Docker Engine
# Based on official Docker installation instructions for Debian
RUN apt-get update && apt-get install -y ca-certificates curl
RUN install -m 0755 -d /etc/apt/keyrings
RUN curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
RUN chmod a+r /etc/apt/keyrings/docker.asc
RUN echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  tee /etc/apt/sources.list.d/docker.list > /dev/null
RUN apt-get update
# Install the full Docker package suite
RUN apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Copy the entire GSO project into the container
COPY . .

# 2. Install uv, the package manager used by the project
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.local/bin:$PATH"

# 3. Install project dependencies using uv
RUN uv sync
ENV PATH="/app/.venv/bin:$PATH"

RUN bash ./src/gso/harness/scripts/pull_images.sh

# 4. Command to run the FastAPI application
CMD ["uvicorn", "harness_api.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]