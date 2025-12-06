# gRPC ML Service

A fully functional gRPC service for machine learning predictions with Docker support.

## Project Description

This project is a gRPC-based microservice that provides an API for interacting with an ML model. The service includes:

- Health check endpoint for monitoring
- Predict endpoint for getting predictions
- Full containerization in Docker
- Built-in ML model (RandomForest on Iris dataset)
- Configuration via environment variables

## Project Structure

```
ml_grpc_service/
├── protos/
│   ├── model.proto              # gRPC API definition
│   ├── model_pb2.py            # Generated code (after build)
│   └── model_pb2_grpc.py       # Generated code (after build)
├── server/
│   └── server.py               # gRPC server implementation
├── client/
│   └── client.py               # Testing client
├── models/
│   └── model.pkl               # Trained ML model
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Docker configuration
├── .dockerignore              # Docker exclusions
├── create_model.py            # Model creation script
└── README.md                  # Documentation
```

## Quick Start

### Prerequisites

- Python 3.11+
- Docker (optional)
- grpcurl (for CLI testing)

### 0. Auto-install 
You can use fully completing script for prepare environment grpc client\server

```bash
chmod +x setup.sh
./setup.sh
```
or use mannual installation step by step from script

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Generate gRPC Code

```bash
python -m grpc_tools.protoc \
    --proto_path=. \
    --python_out=. \
    --grpc_python_out=. \
    model.proto 2>&1 | grep -v "UserWarning"
```

### 3. Create ML Model

```bash
python create_model.py
```

**Expected output:**
```
Loading Iris dataset...
Splitting data into train/test...
Training RandomForest model...
Train accuracy: 1.0000
Test accuracy: 1.0000
Model successfully saved to models/model.pkl
```

### 4. Start Server (locally)

```bash
python -m server.server
```

**Expected output:**
```
2025-12-06 05:25:03,337 - __main__ - INFO - Model successfully loaded from /app/models/model.pkl
2025-12-06 05:25:03,337 - __main__ - INFO - Service initialized. Model version: v1.0.0
2025-12-06 05:25:03,339 - __main__ - INFO - gRPC server started on port 50051
```

**Expected output after request from client:**
```
2025-12-06 05:25:08,427 - __main__ - INFO - Predict request received. Number of features: 4
2025-12-06 05:25:08,443 - __main__ - INFO - Prediction: 0, Confidence: 1.0000
2025-12-06 05:25:08,444 - __main__ - INFO - Predict request received. Number of features: 4
2025-12-06 05:25:08,450 - __main__ - INFO - Prediction: 2, Confidence: 0.9600
2025-12-06 05:25:08,450 - __main__ - INFO - Predict request received. Number of features: 4
2025-12-06 05:25:08,453 - __main__ - INFO - Prediction: 2, Confidence: 0.6500
2025-12-06 05:35:13,829 - __main__ - INFO - Health check request received
2025-12-06 05:35:13,831 - __main__ - INFO - Predict request received. Number of features: 4
2025-12-06 05:35:13,842 - __main__ - INFO - Prediction: 0, Confidence: 1.0000
2025-12-06 05:35:13,844 - __main__ - INFO - Predict request received. Number of features: 4
2025-12-06 05:35:13,855 - __main__ - INFO - Prediction: 2, Confidence: 0.9600
2025-12-06 05:35:13,855 - __main__ - INFO - Predict request received. Number of features: 4
2025-12-06 05:35:13,860 - __main__ - INFO - Prediction: 2, Confidence: 0.6500
2025-12-06 05:35:24,234 - __main__ - INFO - Predict request received. Number of features: 4
2025-12-06 05:35:24,253 - __main__ - INFO - Prediction: 2, Confidence: 0.8700
```

### 5. Test with Client

In another terminal:

```bash
python -m client.client
```

**Expected output:**
```
=== Health Check ===
Status: ok
Model Version: v1.0.0
========================================

Test 1:
2025-12-06 05:35:13,830 - __main__ - INFO - Sending Predict request with features: [5.1, 3.5, 1.4, 0.2]

=== Prediction ===
Prediction: 0
Confidence: 1.0000
Model Version: v1.0.0
========================================

...

========================================
Would you like to make a custom prediction? (y/n)
y
Enter features separated by commas (e.g.: 1.0,2.0,3.0,4.0):
1,2,5,6
2025-12-06 05:35:24,232 - __main__ - INFO - Sending Predict request with features: [1.0, 2.0, 5.0, 6.0]

=== Prediction ===
Prediction: 2
Confidence: 0.8700
Model Version: v1.0.0
========================================
```

## Docker

### Build Image

```bash
docker-compose up -d
```

**Build process:**
```
Creating network "ml_grpc_service_default" with the default driver
Building grpc-server
[+] Building 158.7s (12/12) FINISHED                                                                                                                                docker:default
 => [internal] load build definition from Dockerfile                                                                                                                          0.0s
 => => transferring dockerfile: 817B                                                                                                                                          0.0s
 => [internal] load metadata for docker.io/library/python:3.11-slim                                                                                                           2.9s
 => [internal] load .dockerignore                                                                                                                                             0.0s
 => => transferring context: 421B                                                                                                                                             0.0s
 => [1/7] FROM docker.io/library/python:3.11-slim@sha256:193fdd0bbcb3d2ae612bd6cc3548d2f7c78d65b549fcaa8af75624c47474444d                                                     6.1s
 => => resolve docker.io/library/python:3.11-slim@sha256:193fdd0bbcb3d2ae612bd6cc3548d2f7c78d65b549fcaa8af75624c47474444d                                                     0.0s
 => => sha256:c4116d4d7ea9320db352f6516001262753529edf1e20b2c6609a6b9a49cc6be4 1.75kB / 1.75kB                                                                                0.0s
 => => sha256:040af88f5bce9e9239b7e739e86304d26964d1d55ada56b9297a3d891e91634d 5.48kB / 5.48kB                                                                                0.0s
 => => sha256:0e4bc2bd6656e6e004e3c749af70e5650bac2258243eb0949dea51cb8b7863db 29.78MB / 29.78MB                                                                              4.9s
 => => sha256:22b63e76fde1e200371ed9f3cee91161d192063bcff65c9ab6bf63819810a974 1.29MB / 1.29MB                                                                                1.5s
 => => sha256:b3dd773c329649f22e467ae63d1c612a039a0559dec99ffb9ada904ab5c60c55 14.36MB / 14.36MB                                                                              2.3s 
 => => sha256:193fdd0bbcb3d2ae612bd6cc3548d2f7c78d65b549fcaa8af75624c47474444d 10.37kB / 10.37kB                                                                              0.0s 
 => => sha256:1771569cc1299abc9cc762fc4419523e721b11a3927ef968ae63ba0a4a88f2da 251B / 251B                                                                                    2.3s
 => => extracting sha256:0e4bc2bd6656e6e004e3c749af70e5650bac2258243eb0949dea51cb8b7863db                                                                                     0.4s 
 => => extracting sha256:22b63e76fde1e200371ed9f3cee91161d192063bcff65c9ab6bf63819810a974                                                                                     0.1s 
 => => extracting sha256:b3dd773c329649f22e467ae63d1c612a039a0559dec99ffb9ada904ab5c60c55                                                                                     0.3s
 => => extracting sha256:1771569cc1299abc9cc762fc4419523e721b11a3927ef968ae63ba0a4a88f2da                                                                                     0.0s
 => [internal] load build context                                                                                                                                             2.6s
 => => transferring context: 314.94MB                                                                                                                                         2.5s
 => [2/7] WORKDIR /app                                                                                                                                                        1.9s
 => [3/7] RUN apt-get update &&     apt-get install -y --no-install-recommends         build-essential         python3-dev     && rm -rf /var/lib/apt/lists/*               122.8s
 => [4/7] COPY requirements.txt ./requirements.txt                                                                                                                            0.0s
 => [5/7] RUN pip install --no-cache-dir -r requirements.txt                                                                                                                 20.9s
 => [6/7] COPY . .                                                                                                                                                            1.4s
 => [7/7] RUN chmod +x setup.sh && ./setup.sh                                                                                                                                 1.8s
 => exporting to image                                                                                                                                                        0.8s
 => => exporting layers                                                                                                                                                       0.8s
 => => writing image sha256:abffe3ffbdf4e8778767bb413af9e040a4aa4ea5787e86394b0bb4542d2e1ad7                                                                                  0.0s
 => => naming to docker.io/library/ml_grpc_service_grpc-server                                                                                                                0.0s
Building grpc-client
[+] Building 0.9s (12/12) FINISHED                                                                                                                                  docker:default
 => [internal] load build definition from Dockerfile                                                                                                                          0.0s
 => => transferring dockerfile: 817B                                                                                                                                          0.0s
 => [internal] load metadata for docker.io/library/python:3.11-slim                                                                                                           0.6s
 => [internal] load .dockerignore                                                                                                                                             0.0s
 => => transferring context: 421B                                                                                                                                             0.0s
 => [1/7] FROM docker.io/library/python:3.11-slim@sha256:193fdd0bbcb3d2ae612bd6cc3548d2f7c78d65b549fcaa8af75624c47474444d                                                     0.0s
 => [internal] load build context                                                                                                                                             0.3s
 => => transferring context: 843.98kB                                                                                                                                         0.2s
 => CACHED [2/7] WORKDIR /app                                                                                                                                                 0.0s
 => CACHED [3/7] RUN apt-get update &&     apt-get install -y --no-install-recommends         build-essential         python3-dev     && rm -rf /var/lib/apt/lists/*          0.0s
 => CACHED [4/7] COPY requirements.txt ./requirements.txt                                                                                                                     0.0s
 => CACHED [5/7] RUN pip install --no-cache-dir -r requirements.txt                                                                                                           0.0s
 => CACHED [6/7] COPY . .                                                                                                                                                     0.0s
 => CACHED [7/7] RUN chmod +x setup.sh && ./setup.sh                                                                                                                          0.0s
 => exporting to image                                                                                                                                                        0.0s
 => => exporting layers                                                                                                                                                       0.0s
 => => writing image sha256:abffe3ffbdf4e8778767bb413af9e040a4aa4ea5787e86394b0bb4542d2e1ad7                                                                                  0.0s
 => => naming to docker.io/library/ml_grpc_service_grpc-client                                                                                                                0.0s
Creating ml-grpc-server ... done
Creating ml-grpc-client ... done
```


