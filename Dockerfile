FROM python:3.11-slim

# Non-interactive mode for apt
ENV DEBIAN_FRONTEND=noninteractive

# Working directory inside container
WORKDIR /app

# Install system dependencies (if needed for numpy/sklearn etc.)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        python3-dev \
    && rm -rf /var/lib/apt/lists/*

# First copy only dependencies to cache pip install layer
COPY requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

# Now copy the entire application
COPY . .

# Run your setup.sh (it will install everything needed: proto files, model, etc.)
RUN chmod +x setup.sh && ./setup.sh

# gRPC server port
EXPOSE 50051

# By default start the server
CMD ["python", "-m", "server.server"]