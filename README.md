# Code Review Bot

A monorepo project for an automated code review bot that uses Ray Serve LLM to host an LLM service for analyzing pull requests.

## Project Status

✅ **Phase 1 Complete**: LLM hosting service implemented

The LLM service is ready for deployment. See [llm-service/README.md](./llm-service/README.md) for detailed setup and usage instructions.

## Project Structure

```
code-review-ray/
├── llm-service/          # ✅ Ray Serve LLM hosting service (implemented)
│   ├── src/             # Application code
│   ├── kubernetes/      # Kubernetes deployment manifests
│   ├── serve_config.yaml # Production deployment config
│   └── README.md        # Service documentation
└── code-review-service/   # 🚧 GitHub webhook handler & review logic (future)
```

## Quick Start

### LLM Service

The LLM service provides an OpenAI-compatible API endpoint for hosting language models.

**Local Development:**
```bash
cd llm-service
pip install -r requirements.txt
# (Optional) Set custom model (defaults to 3B for faster local development)
# export MODEL_NAME=Qwen/Qwen2.5-Coder-7B-Instruct
serve run src.serve_llm:app --non-blocking
```

**Note**: The service uses Qwen coding models and runs on CPU by default. See [llm-service/README.md](./llm-service/README.md) for details.

**Kubernetes Deployment (Production-Grade with RayService CRD):**
```bash
cd llm-service

# 1. Install KubeRay operator (if not already installed)
helm repo add kuberay https://ray-project.github.io/kuberay-helm/
helm repo update
helm install kuberay-operator kuberay/kuberay-operator --namespace kuberay-system --create-namespace

# 2. Build Docker image
docker build -t llm-service:latest .

# 3. Load image into local Kubernetes (for minikube/kind)
# For Minikube:
minikube image load llm-service:latest
# For Kind:
# kind load docker-image llm-service:latest --name <your-cluster-name>

# 4. Deploy RayService
kubectl apply -f kubernetes/rayservice.yaml
```

**Note**: This uses RayService CRD with KubeRay operator for production-grade deployment. See [llm-service/README.md](./llm-service/README.md) for detailed instructions.

See [llm-service/README.md](./llm-service/README.md) for complete documentation.

## Documentation

- [LLM Service README](./llm-service/README.md) - Service setup and usage guide

## References

- [Ray Serve LLM Documentation](https://docs.ray.io/en/latest/serve/tutorials/deployment-serve-llm/small-size-llm/README.html)

