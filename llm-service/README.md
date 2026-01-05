# LLM Service

Ray Serve LLM service that provides an OpenAI-compatible API endpoint for hosting language models. This service is designed to be used by the code review bot for analyzing pull requests.

## Overview

This service uses [Ray Serve LLM](https://docs.ray.io/en/latest/serve/tutorials/deployment-serve-llm/small-size-llm/README.html) to host a coding-focused LLM (default: Qwen/Qwen2.5-Coder-3B-Instruct) and exposes it via an OpenAI-compatible API endpoint at `/v1/chat/completions`.

**Note**: This service is configured to run on CPU. For better performance, you can switch to GPU by updating the deployment configuration.

## Prerequisites

### Local Development
- Python 3.11+
- CPU with sufficient memory (8GB+ recommended)

### Kubernetes Deployment
- Kubernetes cluster (CPU nodes are sufficient)
- kubectl configured

## Quick Start

### Local Development

For local development and testing, you can run the service directly on your machine. **No Kubernetes or Docker needed!**

**Option 1: Quick Start (Simplest)**
```bash
# Install dependencies
pip install -r requirements.txt

# (Optional) Set custom model name (defaults to 3B for faster local development)
# export MODEL_NAME=Qwen/Qwen2.5-Coder-7B-Instruct

# Run the service
serve run src.serve_llm:app --non-blocking

# The service will be available at http://localhost:8000
```

**Option 2: Using Config File (Same as Production Config Format)**
```bash
# Install dependencies
pip install -r requirements.txt

# (Optional) Set environment variables (defaults to 3B model)
# export MODEL_NAME=Qwen/Qwen2.5-Coder-7B-Instruct
# export MAX_MODEL_LEN=8192

# (Optional) Generate/update config file
serve build src.serve_llm:app -o serve_config.yaml

# Deploy using config file
serve deploy serve_config.yaml

# The service will be available at http://localhost:8000
```

**Note**: Both options run locally on your machine. Option 2 uses the same config file format as production, which is useful for testing the config before deploying to Kubernetes.

### Local Kubernetes Deployment (Minikube/Kind)

To run on a **local Kubernetes cluster** (like minikube or kind) using the same production setup:

```bash
# 1. Build Docker image
docker build -t llm-service:latest .

# 2. Load image into local Kubernetes cluster
# For Minikube:
minikube image load llm-service:latest

# For Kind:
kind load docker-image llm-service:latest --name <your-cluster-name>

# 3. Install KubeRay operator (if not already installed)
helm repo add kuberay https://ray-project.github.io/kuberay-helm/
helm repo update
helm install kuberay-operator kuberay/kuberay-operator --namespace kuberay-system --create-namespace

# 4. Deploy RayService (same as production!)
kubectl apply -f kubernetes/rayservice.yaml

# 5. Access the service
kubectl port-forward svc/llm-service-ray-serve-svc 8000:8000
```

This uses the **exact same production setup** (RayService CRD) but on your local Kubernetes cluster.

### Testing the Service

Once the service is running, test it with curl:

```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Authorization: Bearer FAKE_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen-coder",
    "messages": [{"role": "user", "content": "What is 2 + 2?"}]
  }'
```

Or use the OpenAI Python client:

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="FAKE_KEY"  # Placeholder, not validated
)

response = client.chat.completions.create(
    model="qwen-coder",
    messages=[{"role": "user", "content": "Review this code: def add(a, b): return a + b"}],
    stream=True
)

for chunk in response:
    content = chunk.choices[0].delta.content
    if content:
        print(content, end="", flush=True)
```

## Configuration

### Environment Variables

The service can be configured using the following environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `MODEL_NAME` | Hugging Face model identifier | `Qwen/Qwen2.5-Coder-3B-Instruct` |
| `MAX_MODEL_LEN` | Maximum sequence length | `8192` |

**Model Options:**
- `Qwen/Qwen2.5-Coder-3B-Instruct` - Default, smaller model, faster on CPU, less memory (good for local development)
- `Qwen/Qwen2.5-Coder-7B-Instruct` - Better quality, more resources needed
- `Qwen/Qwen2.5-Coder-14B-Instruct` - Larger model, best quality, requires more resources

### Serve Config File

The `serve_config.yaml` file contains production deployment configuration:

- **HTTP options**: Host, port, timeouts
- **Application config**: Import path, route prefix, runtime environment
- **Deployment overrides**: Replicas, resources (optional)

You can generate an initial config file:

```bash
serve build src.serve_llm:app -o serve_config.yaml
```

Then customize it as needed.

## Building Docker Image

Build the Docker image for Kubernetes deployment:

```bash
# From the llm-service directory, build the image
cd llm-service
docker build -t llm-service:latest .
```

**For Local Kubernetes (Minikube/Kind):**

If you're using a local Kubernetes cluster, load the image directly:

```bash
# For Minikube
minikube image load llm-service:latest

# For Kind
kind load docker-image llm-service:latest --name <your-cluster-name>
```

**Note**: The deployment is configured to use `llm-service:latest` without a registry. For production deployments with a remote cluster, you'll need to push the image to a container registry and update the image name in `kubernetes/rayservice.yaml`.

## Kubernetes Deployment (Production-Grade with RayService CRD)

This deployment uses **RayService CRD with KubeRay operator** for production-grade features:

✅ **Automatic health checks** - RayService monitors and restarts unhealthy pods  
✅ **Graceful shutdown** - Zero-downtime updates and scaling  
✅ **Better Ray integration** - Native Ray cluster management  
✅ **Automatic service creation** - RayService creates services automatically  
✅ **Ray dashboard access** - Built-in dashboard for monitoring  
✅ **Production-ready** - Designed for production workloads

**Why RayService CRD?** For production deployments, RayService CRD provides better reliability, observability, and Ray-native features compared to standard Kubernetes Deployment.

### Prerequisites

Before deploying the RayService, ensure:

1. **KubeRay operator** must be installed in your cluster (see installation steps below)
2. **Docker image** must be built and available (`llm-service:latest`)
   - For local Kubernetes: Load image into your cluster (minikube/kind)
   - For remote Kubernetes: Push image to a container registry and update image name in `rayservice.yaml`

### 1. Install KubeRay Operator

Install the KubeRay operator in your Kubernetes cluster:

```bash
# Install KubeRay operator using Helm (recommended)
helm repo add kuberay https://ray-project.github.io/kuberay-helm/
helm repo update
helm install kuberay-operator kuberay/kuberay-operator --namespace kuberay-system --create-namespace

# Verify installation
kubectl get pods -n kuberay-system
```

**Alternative installation methods:**
- Using kubectl: See [KubeRay Installation Guide](https://docs.ray.io/en/latest/cluster/kubernetes/getting-started.html)
- Using Kustomize: See KubeRay documentation

### 2. Build Docker Image

Build the Docker image (see [Building Docker Image](#building-docker-image) section above).

**For Local Kubernetes (Minikube/Kind):**
```bash
# For Minikube
minikube image load llm-service:latest

# For Kind
kind load docker-image llm-service:latest --name <your-cluster-name>
```

### 3. Update RayService Manifest (Optional)

Edit `kubernetes/rayservice.yaml` if needed:

- Adjust resource requests/limits based on your CPU and memory availability
- For CPU usage: Current settings (4-8 CPU, 8-16Gi memory) should work for most models
- For GPU usage: Uncomment GPU resources in workerGroupSpecs
- Adjust worker replicas (minReplicas, maxReplicas) for autoscaling
- Update image name if using a container registry

### 4. Deploy RayService

Deploy the RayService to your Kubernetes cluster:

```bash
# Deploy the RayService
kubectl apply -f kubernetes/rayservice.yaml

# Check RayService status
kubectl get rayservice llm-service

# Check Ray cluster
kubectl get raycluster

# Check pods
kubectl get pods -l ray.io/cluster=llm-service

# View logs
kubectl logs -l ray.io/cluster=llm-service -f
```

### 5. Access the Service

RayService automatically creates a Kubernetes service. Access it:

```bash
# Get the service name (usually llm-service-ray-serve-svc)
kubectl get svc | grep llm-service

# Port forward for local testing
kubectl port-forward svc/llm-service-ray-serve-svc 8000:8000

# Then access at http://localhost:8000
```

**For external access**, update the `service` section in `rayservice.yaml`:
```yaml
service:
  type: LoadBalancer  # or NodePort
```


## Monitoring

### Health Checks

The service exposes health check endpoints:

- Health: `GET http://localhost:8000/-/health`
- Metrics: `GET http://localhost:8000/-/metrics`

### Ray Serve Dashboard

Access the Ray Serve dashboard for detailed metrics:

- **Local**: `http://localhost:8265` (when running locally with `serve run` or `serve deploy`)
- **Kubernetes (RayService)**: Port forward to the Ray dashboard service:
  ```bash
  kubectl port-forward svc/llm-service-ray-dashboard 8265:8265
  ```
  Then access at `http://localhost:8265`

### LLM-Specific Metrics

With `log_engine_metrics=True` (enabled by default), you can monitor:

- Time to First Token (TTFT)
- Time Per Output Token (TPOT)
- Token throughput
- GPU cache utilization
- Request latency

## Troubleshooting

### Service Not Starting

1. **Check logs**:
   ```bash
   # Local
   serve status
   
   # Kubernetes
   kubectl logs -l app=llm-service
   ```

2. **Verify CPU/memory resources**:
   - Check available resources: `kubectl describe node`
   - Ensure sufficient CPU and memory for the model
   - For CPU inference, ensure you have at least 4-8 CPU cores and 8-16Gi memory

## References

- [Ray Serve LLM Documentation](https://docs.ray.io/en/latest/serve/tutorials/deployment-serve-llm/small-size-llm/README.html)
- [Ray Serve Production Guide](https://docs.ray.io/en/latest/serve/production-guide/config.html)
- [Ray Serve API Reference](https://docs.ray.io/en/latest/serve/api/index.html)

