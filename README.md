
---

# Sfera Phone Service

**FastAPI microservice for phone number parsing and enrichment**, built for high-scale, enterprise SaaS environments. Implements domain-driven design (DDD) principles and SMK-RK corporate standards, handling millions of requests while integrating external validation and enrichment services.

Key capabilities:

* Accurate **phone number parsing & validation** (Google libphonenumber)
* **Rossvyaz enrichment** for Russian numbers via Hasura GraphQL
* Batch processing of multiple queries in a single request
* Standardized, **Sfera-compliant API responses** for consistent enterprise integration

---

## Why This Exists

Many corporate systems ingest phone numbers from multiple sources with inconsistent formats and incomplete data. Sfera Phone Service:

* Ensures data is **validated, standardized, and enriched**
* Provides a **centralized service** for all phone-related lookups
* Handles **failures gracefully**, with structured fallback and logging

This isn’t a toy project—it’s production-grade backend infrastructure designed for reliability, observability, and scale.

---

## Architecture Highlights

* **Domain-Driven Design**: Separates controllers, services, and domain logic
* **Asynchronous Pipelines**: Handles multiple phone queries efficiently
* **Microservice Integration**: Connects to Hasura GraphQL and validator services
* **Scalable & Fault-Tolerant**: Runs on Docker, can scale horizontally via Kubernetes
* **Observability**: Centralized logging, health checks, and metrics endpoints
* **Security**: JWT-based auth, role-based access control

**Tech Stack:** Python, FastAPI, Uvicorn, Docker, PostgreSQL, Redis, Hasura GraphQL

---

## Example Usage

**Batch query multiple numbers:**

```json
POST /api/v1/search
{
  "queries": ["+79772776278", "+380965221930"]
}
```

Returns structured results including type, provider, country, city, and Rossvyaz enrichment details.

**Single number parse:**

```json
POST /api/v1/phones/parse
{
  "phone": "+79772776278"
}
```

Response includes validation, enrichment, timezone, and regional metadata.

---

## Observability & Reliability

* **Health Check**: `GET /api/v1/health`
* **Logging**: Configurable file & console logging
* **Metrics**: FastAPI metrics available at `/metrics`
* **Error Handling**: Structured errors, graceful degradation when external services fail

---

## Quick Start (Optional for Dev)

```bash
git clone <repo>
cd sfera-phone-service
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Full setup instructions, Docker deployment, and Hasura integration are in [SETUP.md](SETUP.md).

---
