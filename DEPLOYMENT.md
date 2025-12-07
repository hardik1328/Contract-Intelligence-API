# Deployment & Development Guide

## Local Development

### Prerequisites
- Python 3.11+
- OpenAI API key (free trial available)
- Git

### Setup

```bash
# Clone repository
git clone <repo>
cd contract_intelligence_api

# Windows: Run start.bat
# Linux/Mac: chmod +x start.sh && ./start.sh

# Or manual setup:
python -m venv venv
source venv/Scripts/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env
cp .env.example .env
# Edit .env and add OPENAI_API_KEY=sk-...

# Run
uvicorn app.main:app --reload
```

**Access:**
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/healthz

### Environment Variables

```env
# REQUIRED
OPENAI_API_KEY=sk-your-key

# OPTIONAL (defaults shown)
DATABASE_URL=sqlite:///./contracts.db
UPLOAD_DIR=./uploads
VECTORSTORE_DIR=./vectorstore
LOG_LEVEL=INFO
MAX_UPLOAD_SIZE_MB=50
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
```

---

## Docker Deployment

### Using Docker Compose (Recommended)

```bash
# Build and run
docker-compose up --build

# Run in background
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop
docker-compose down

# Clean up
docker-compose down -v
```

### Custom Docker Build

```bash
# Build image
docker build -t contract-api:latest .

# Run container
docker run -p 8000:8000 \
  -e OPENAI_API_KEY=sk-xxx \
  -v $(pwd)/uploads:/app/uploads \
  -v $(pwd)/vectorstore:/app/vectorstore \
  contract-api:latest

# Run with .env file
docker run -p 8000:8000 \
  --env-file .env \
  -v $(pwd)/uploads:/app/uploads \
  -v $(pwd)/vectorstore:/app/vectorstore \
  contract-api:latest
```

### Docker Compose with Persistent Volume

```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    env_file: .env
    volumes:
      - uploads:/app/uploads
      - vectorstore:/app/vectorstore
      - contracts_db:/app/
    restart: unless-stopped

volumes:
  uploads:
  vectorstore:
  contracts_db:
```

---

## Production Deployment

### Considerations

1. **Authentication**
   ```python
   # Add to main.py
   from fastapi.security import HTTPBearer, HTTPAuthCredential
   
   security = HTTPBearer()
   
   @app.post("/ingest")
   async def ingest_pdfs(
       files: List[UploadFile],
       credentials: HTTPAuthCredential = Depends(security)
   ):
       if credentials.credentials != os.getenv("API_SECRET_KEY"):
           raise HTTPException(status_code=403, detail="Invalid credentials")
       # ... rest of logic
   ```

2. **Rate Limiting**
   ```bash
   pip install slowapi
   ```
   ```python
   from slowapi import Limiter
   from slowapi.util import get_remote_address
   
   limiter = Limiter(key_func=get_remote_address)
   app.state.limiter = limiter
   
   @app.post("/ingest")
   @limiter.limit("10/minute")
   async def ingest_pdfs(...):
       ...
   ```

3. **CORS**
   ```python
   from fastapi.middleware.cors import CORSMiddleware
   
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["https://yourdomain.com"],
       allow_credentials=True,
       allow_methods=["*"],
       allow_headers=["*"],
   )
   ```

4. **HTTPS**
   - Use nginx reverse proxy
   - Set `--ssl-keyfile` and `--ssl-certfile` in uvicorn

### Kubernetes Deployment

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: contract-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: contract-api
  template:
    metadata:
      labels:
        app: contract-api
    spec:
      containers:
      - name: api
        image: contract-api:latest
        ports:
        - containerPort: 8000
        env:
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: openai-key
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /healthz
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: contract-api-service
spec:
  selector:
    app: contract-api
  type: LoadBalancer
  ports:
  - port: 80
    targetPort: 8000
```

```bash
# Deploy
kubectl apply -f deployment.yaml

# Check status
kubectl get pods
kubectl logs <pod-name>
```

### AWS Deployment (ECS)

```bash
# Build and push image
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account>.dkr.ecr.us-east-1.amazonaws.com

docker build -t contract-api:latest .
docker tag contract-api:latest <account>.dkr.ecr.us-east-1.amazonaws.com/contract-api:latest
docker push <account>.dkr.ecr.us-east-1.amazonaws.com/contract-api:latest
```

Then create ECS task definition and service in AWS console.

---

## Monitoring & Logging

### Structured Logging

```python
# In app/main.py
import logging
import json

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
        }
        return json.dumps(log_data)

logger = logging.getLogger(__name__)
handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logger.addHandler(handler)
```

### Metrics with Prometheus

```bash
pip install prometheus-client
```

```python
from prometheus_client import Counter, Histogram, generate_latest, REGISTRY
from fastapi.responses import PlainTextResponse

ingest_count = Counter('contract_ingest_total', 'Total PDFs ingested')
extraction_duration = Histogram('extraction_duration_seconds', 'Extraction processing time')

@app.post("/ingest")
async def ingest_pdfs(...):
    ingest_count.inc(len(files))
    # ...

@app.get("/metrics")
async def prometheus_metrics():
    return PlainTextResponse(generate_latest(REGISTRY))
```

### Tracing with LangSmith

```bash
pip install langsmith
```

```python
import os
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = "<your-key>"
os.environ["LANGCHAIN_PROJECT"] = "contract-intelligence"
```

---

## Database Migration

### SQLite to PostgreSQL

```bash
pip install psycopg2-binary
```

```python
# Update DATABASE_URL in .env
DATABASE_URL=postgresql://user:password@localhost/contract_db

# The ORM will handle table creation
```

### Backup

```bash
# SQLite
cp contracts.db contracts.db.backup

# PostgreSQL
pg_dump -U user contract_db > backup.sql

# Restore
psql -U user contract_db < backup.sql
```

---

## Performance Tuning

### Database Indexing

```python
# In app/db/database.py
class Document(Base):
    __tablename__ = "documents"
    
    id = Column(String, primary_key=True, index=True)
    filename = Column(String, index=True)
    upload_date = Column(DateTime, index=True)  # Add index for queries
    status = Column(String, index=True)
```

### Caching Strategy

```bash
pip install redis
```

```python
from redis import Redis
import pickle

redis_client = Redis(host='localhost', port=6379, db=0)

# In extraction_service.py
def extract_fields(self, document_id: str, text: str):
    cache_key = f"extraction:{document_id}"
    
    # Check cache
    cached = redis_client.get(cache_key)
    if cached:
        return pickle.loads(cached)
    
    # Extract and cache
    result = self._do_extraction(text)
    redis_client.setex(cache_key, 86400, pickle.dumps(result))  # 24h TTL
    return result
```

### Connection Pooling

```python
# In app/db/database.py
engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=40,
    pool_recycle=3600,
)
```

---

## Testing

### Unit Tests

```bash
pytest tests/ -v
pytest tests/ --cov=app --cov-report=html
```

### Load Testing

```bash
pip install locust
```

```python
# locustfile.py
from locust import HttpUser, task, between

class ContractAPIUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def healthz(self):
        self.client.get("/healthz")
    
    @task
    def metrics(self):
        self.client.get("/metrics")
```

```bash
locust -f locustfile.py -u 100 -r 10
```

---

## Troubleshooting

### Common Issues

1. **Out of Memory**
   - Reduce `CHUNK_SIZE` in .env
   - Use PostgreSQL instead of SQLite
   - Enable memory limits in Docker

2. **Slow PDF Processing**
   - Use async processing with Celery
   - Increase timeout limits
   - Batch process documents

3. **OpenAI API Errors**
   - Check API key and rate limits
   - Implement exponential backoff
   - Use error logging and monitoring

4. **Vector Store Issues**
   - Clear `vectorstore/` directory and re-ingest
   - Check disk space
   - Monitor memory usage

---

## Support

- Issues: <repo>/issues
- Docs: http://localhost:8000/docs
- OpenAI Support: platform.openai.com/account/billing/overview
