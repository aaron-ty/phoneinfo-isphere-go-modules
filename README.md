# Sfera Phone Service

A FastAPI-based microservice for parsing and enriching phone number information, following Domain-Driven Design principles and corporate standardization requirements of SMK-RK.

## Overview

This service provides comprehensive phone number parsing and enrichment capabilities, including:

- **Phone Number Validation & Parsing**: Using Google's libphonenumber library
- **Rossvyaz Data Enhancement**: Enhanced Russian phone number data via Hasura GraphQL
- **Multi-Query Support**: Process multiple phone numbers in a single request
- **Sfera-Compliant Responses**: Standardized response format across all SMK-RK services

### Hasura Integration

This service integrates with Hasura GraphQL to enhance Russian phone numbers with Rossvyaz database information. The Rossvyaz database contains detailed information about Russian phone number ranges, including operators, regions, and region codes.

**For detailed information about Hasura setup, configuration, and Rossvyaz data schema, please refer to [HASURA.md](HASURA.md).**

## Project Structure

```
sfera-phone-service/
├── api/
│   └── v1/
│       ├── __init__.py
│       └── endpoints.py              # FastAPI route handlers
├── controllers/
│   └── __init__.py                   # Main controller logic
├── core/
│   ├── __init__.py
│   ├── config.py                     # Application settings
│   └── logging.py                    # Logging configuration
├── domain/
│   ├── __init__.py
│   ├── models.py                     # Pydantic models
│   └── services.py                   # Domain services
├── infrastructure/
│   ├── __init__.py
│   ├── hasura_client.py              # Hasura GraphQL client
│   └── validator_client.py           # Validator service client
├── services/
│   ├── __init__.py
│   └── phone_service.py              # Core phone parsing logic
├── main.py                           # FastAPI application entry point
├── requirements.txt                  # Python dependencies
├── .env.example                      # Environment variables template
└── README.md                         # This file
```

## Quick Start

### Prerequisites

- Python 3.8+
- FastAPI & Uvicorn
- Hasura instance with Rossvyaz data (optional, for Russian number enhancement)
## 🛠️ Installation & Setup
# 🐳 Running with Docker (recommended for stability)

## Development

```bash
docker-compose -f docker-compose.dev.yml build
docker-compose -f docker-compose.dev.yml up
# or detached:
docker-compose -f docker-compose.dev.yml up -d
```

## Production

```bash
docker-compose -f docker-compose.prod.yml build
docker-compose -f docker-compose.prod.yml up
# or detached:
docker-compose -f docker-compose.prod.yml up -d
```

### Running localy Installation

1. **Clone and setup environment:**
```bash
git clone <repository>
cd sfera-phone-service
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. **Run the service:**
```bash
# Development mode
MODE=dev uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Production mode
MODE=prod uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Environment Configuration

Create a `.env` file with the following variables:

```env
# Server settings
HOST=0.0.0.0
PORT=8000
# when Debug is 'True' or 'None' then we will have only terminal logs when its 'False' then we will have a file created at src/logs/sfera_phone_service.log
DEBUG=True
# if you want to keep the log file set to false else True
KEEP=True

# External services
VALIDATOR_URL=http://validator-service/api/v1/validate
HASURA_ENDPOINT=http://hasura.hasura/v1/graphql
HASURA_ADMIN_SECRET=your_hasura_secret_here

# Logging
LOG_LEVEL=INFO
LOG_FILE=sfera_phone_service.log
```

## API Documentation

### Base URL
```
http://localhost:8000
```

### Interactive Documentation
Once running, access:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---
### Health Check

Check service health and status.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.000Z",
  "service": "Sfera Phone Service"
}
```

---
## API Endpoints

### 1. Search Multiple Queries

Process multiple queries of different types (phones, emails, etc.) with automatic type detection.

**Endpoint:** `POST /api/v1/search`

**Request:**
```json
{
  "queries": [
    "+79772776278",
    "test@example.com",
    "+380965221930"
  ]
}
```

**Response:**
```json
{
  "results": [
    {
      "headers": {
        "sender": "sfera.phone.service"
      },
      "body": {
        "source": "+79772776278",
        "type": "mobile",
        "provider": "MegaFon",
        "phone": "+79772776278",
        "country_code": "7",
        "country": "RU",
        "city_code": "977",
        "city": "Moscow",
        "number": "2776278",
        "timezone": "Europe/Moscow",
        "region": ["Moscow", "Moscow Oblast"],
        "region_code": 77
      },
      "extra": {
        "request_data": "+79772776278",
        "clean_data": "+79772776278",
        "processing_timestamp": "2024-01-15T10:30:00.000Z",
        "status": "success",
        "validator_used": true,
        "rossvyaz_enhancement": {
          "status": "success",
          "rossvyaz_enhancement_applied": true,
          "details": {
            "enhancements_applied": [
              "provider:  -> MegaFon",
              "regions: None -> ['Moscow', 'Moscow Oblast']",
              "city: Moscow -> Moscow, Moscow Oblast",
              "region_code: None -> 77"
            ]
          }
        }
      }
    },
    {
      "headers": {
        "sender": "sfera.phone.service"
      },
      "body": {
        "error": "Unsupported data type: email"
      },
      "extra": {
        "request_data": "test@example.com",
        "clean_data": "test@example.com",
        "processing_timestamp": "2024-01-15T10:30:00.000Z",
        "status": "unsupported_type",
        "validator_used": true,
        "rossvyaz_enhancement": {
          "status": "not_applicable",
          "reason": "Data type email not supported for Rossvyaz enhancement"
        }
      }
    }
  ],
  "timestamp": "2024-01-15T10:30:00.000Z"
}
```

**Status Codes:**
- `200`: Always returns 200, errors are included in response body

---

### 2. Direct Phone Parsing

Parse a single phone number directly (bypasses validator type detection).

**Endpoint:** `POST /api/v1/phones/parse`

**Request:**
```json
{
  "phone": "+79772776278"
}
```

**Response - Success:**
```json
{
  "headers": {
    "sender": "sfera.phone.service"
  },
  "body": {
    "source": "+79772776278",
    "type": "mobile",
    "provider": "MegaFon",
    "phone": "+79772776278",
    "country_code": "7",
    "country": "RU",
    "city_code": "977",
    "city": "Moscow",
    "number": "2776278",
    "timezone": "Europe/Moscow",
    "region": ["Moscow", "Moscow Oblast"],
    "region_code": 77
  },
  "extra": {
    "request_data": "+79772776278",
    "processing_timestamp": "2024-01-15T10:30:00.000Z",
    "status": "success",
    "validator_used": false,
    "rossvyaz_enhancement": {
      "status": "success",
      "rossvyaz_enhancement_applied": true
    }
  }
}
```

**Response - Enhancement Failed:**
```json
{
  "headers": {
    "sender": "sfera.phone.service"
  },
  "body": {
    "source": "+79772776278",
    "type": "mobile",
    "phone": "+79772776278",
    "country_code": "7",
    "country": "RU",
    "city_code": "977",
    "number": "2776278",
    "timezone": "Europe/Moscow"
  },
  "extra": {
    "request_data": "+79772776278",
    "processing_timestamp": "2024-01-15T10:30:00.000Z",
    "status": "success",
    "validator_used": false,
    "rossvyaz_enhancement": {
      "status": "failed",
      "rossvyaz_enhancement_applied": false,
      "rossvyaz_enhancement_error": "Rossvyaz enhancement failed: Hasura HTTP error for phone +79772776278: Connection timeout",
      "details": {
        "reason": "connection_error",
        "phone": "+79772776278",
        "hasura_endpoint": "http://hasura.hasura/v1/graphql",
        "hasura_configured": true
      }
    }
  }
}
```

**Status Codes:**
- `200`: Success
- `422`: Validation error (invalid phone format)

---

## Response Format

All responses follow the Sfera standard format:

```json
{
  "headers": {
    "sender": "sfera.phone.service"
  },
  "body": {
    // Main data or error information
  },
  "extra": {
    // Additional metadata and processing information
  }
}
```

### Body Fields (Phone Success)

| Field | Type | Description |
|-------|------|-------------|
| `source` | string | Original phone input |
| `type` | string | Phone type (mobile, fixed line, etc.) |
| `provider` | string | Carrier/operator name |
| `phone` | string | E164 formatted phone number |
| `country_code` | string | Country calling code |
| `country` | string | Country code (ISO 3166-1) |
| `city_code` | string | City/area code |
| `city` | string | Geographic location |
| `number` | string | Local number part |
| `extension` | string | Phone extension |
| `timezone` | string | Timezone |
| `region` | string[] | Geographic regions (Rossvyaz) |
| `region_code` | integer | Region code (Rossvyaz) |

### Extra Fields

| Field | Type | Description |
|-------|------|-------------|
| `request_data` | string | Original input data |
| `clean_data` | string | Cleaned/validated data |
| `processing_timestamp` | string | ISO timestamp of processing |
| `status` | string | Processing status |
| `validator_used` | boolean | Whether validator service was used |
| `rossvyaz_enhancement` | object | Rossvyaz enhancement details |

### Rossvyaz Enhancement Status

| Status | Description |
|--------|-------------|
| `success` | Enhancement applied successfully |
| `failed` | Enhancement failed (see error details) |
| `not_applicable` | Not a Russian number or unsupported type |
| `not_attempted` | Enhancement not attempted |

## Error Handling

The service uses a comprehensive error handling strategy:

1. **Always HTTP 200 for Search**: Search endpoint always returns 200, with errors in response body
2. **Structured Error Responses**: All errors follow Sfera format with detailed metadata
3. **Fallback Mechanisms**: Validator failures trigger fallback type detection
4. **Graceful Degradation**: Service continues operating when external services are unavailable

### Common Error Scenarios

**Validator Service Unavailable:**
```json
{
  "headers": {"sender": "sfera.phone.service"},
  "body": {
    "source": "+79772776278",
    "type": "mobile",
    "phone": "+79772776278",
    "country_code": "7",
    "country": "RU"
  },
  "extra": {
    "status": "success",
    "validator_used": false,
    "rossvyaz_enhancement": {
      "status": "failed",
      "error": "Hasura endpoint not configured"
    }
  }
}
```

**Invalid Phone Number:**
```json
{
  "headers": {"sender": "sfera.phone.service"},
  "body": {
    "error": "Invalid phone number"
  },
  "extra": {
    "status": "error",
    "request_data": "invalid-phone"
  }
}
```

### Logging
Logs are written to both file (`sfera_phone_service.log`) and console. Log levels are configurable via environment variables.


## Monitoring

- **Health Endpoint**: `GET /api/v1/health`
- **Log Files**: Check `sfera_phone_service.log` for detailed processing logs
- **Metrics**: Built-in FastAPI metrics available at `/metrics`

## Support

For issues and questions:
1. Check the logs in `sfera_phone_service.log`
2. Verify Hasura configuration (see [HASURA.md](HASURA.md))
3. Ensure Validator service is accessible
4. Validate environment variables are properly set


**Note**: For detailed information about Hasura setup, Rossvyaz database schema, and enhancement configuration, please refer to [HASURA.md](HASURA.md).