# 🚀 Fraud Validation API

REST API para el microservicio de validación de fraude que reemplaza el módulo legacy COBOL `VALFRAUD.cpy`.

## 📋 Tabla de Contenidos

- [Características](#características)
- [Inicio Rápido](#inicio-rápido)
- [Endpoints de la API](#endpoints-de-la-api)
- [Ejemplos de Uso](#ejemplos-de-uso)
- [Despliegue](#despliegue)
- [Configuración](#configuración)

## ✨ Características

- ✅ **API REST completa** con FastAPI
- ✅ **Documentación automática** (Swagger/OpenAPI)
- ✅ **Validación de datos** con Pydantic
- ✅ **Manejo de errores** estructurado
- ✅ **CORS habilitado** para integración frontend
- ✅ **Health check** endpoint
- ✅ **Procesamiento por lotes** (batch)
- ✅ **Containerizado** con Docker
- ✅ **Listo para producción**

## 🚀 Inicio Rápido

### Opción 1: Con Docker (Recomendado)

```bash
# Construir y ejecutar con Docker Compose
docker-compose up -d

# La API estará disponible en http://localhost:8000
```

### Opción 2: Instalación Local

```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar el servidor
uvicorn modern_microservice.api.main:app --reload

# O usar el script directo
python -m modern_microservice.api.main
```

### Acceder a la Documentación

Una vez que el servidor esté corriendo:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## 📡 Endpoints de la API

### 1. Health Check

**GET** `/health`

Verifica el estado del servicio.

**Respuesta:**
```json
{
  "status": "healthy",
  "service": "fraud-validation",
  "version": "1.0.0",
  "config": {
    "high_risk_threshold": "5000.00",
    "allowed_low_risk_types": ["FUND"]
  }
}
```

### 2. Validar Transacción

**POST** `/api/v1/validate`

Valida una transacción individual contra las reglas de detección de fraude.

**Request Body:**
```json
{
  "transaction_id": "TRX001",
  "origin_account": "ACC001",
  "destination_account": "ACC002",
  "amount": "3000.00",
  "transaction_type": "FUND",
  "client_id": "C001",
  "client_name": "John Doe",
  "is_fraud_protected": false
}
```

**Respuesta (Aprobada):**
```json
{
  "is_approved": true,
  "response_code": 0,
  "message": "Low-risk FUND transaction approved",
  "reason": null,
  "metadata": {
    "amount": "3000.00",
    "transaction_type": "FUND",
    "risk_level": "LOW"
  }
}
```

**Respuesta (Rechazada):**
```json
{
  "is_approved": false,
  "response_code": 403,
  "message": "Transaction rejected: HIGH AMOUNT WITHOUT PROTECTION",
  "reason": "HIGH AMOUNT WITHOUT PROTECTION",
  "metadata": {
    "amount": "6000.00",
    "threshold": "5000.00",
    "risk_level": "HIGH"
  },
  "updated_client": {
    "client_id": "C001",
    "name": "John Doe",
    "is_fraud_protected": true
  }
}
```

### 3. Validación por Lotes

**POST** `/api/v1/validate/batch`

Valida múltiples transacciones en una sola petición (máximo 100).

**Request Body:**
```json
{
  "transactions": [
    {
      "transaction_id": "TRX001",
      "origin_account": "ACC001",
      "destination_account": "ACC002",
      "amount": "3000.00",
      "transaction_type": "FUND",
      "client_id": "C001",
      "client_name": "John Doe",
      "is_fraud_protected": false
    },
    {
      "transaction_id": "TRX002",
      "origin_account": "ACC003",
      "destination_account": "ACC004",
      "amount": "6000.00",
      "transaction_type": "FUND",
      "client_id": "C002",
      "client_name": "Jane Smith",
      "is_fraud_protected": true
    }
  ]
}
```

**Respuesta:**
```json
{
  "results": [
    {
      "is_approved": true,
      "response_code": 0,
      "message": "Low-risk FUND transaction approved",
      "reason": null
    },
    {
      "is_approved": true,
      "response_code": 0,
      "message": "High-risk transaction approved for protected client",
      "reason": null
    }
  ],
  "summary": {
    "total": 2,
    "approved": 2,
    "rejected": 0,
    "errors": 0
  }
}
```

### 4. Obtener Configuración

**GET** `/api/v1/config`

Obtiene la configuración actual de detección de fraude.

**Respuesta:**
```json
{
  "high_risk_threshold": "5000.00",
  "allowed_low_risk_types": ["FUND"],
  "enable_fraud_protection_on_rejection": true,
  "max_transaction_amount": "999999.99",
  "min_transaction_amount": "0.01"
}
```

## 💡 Ejemplos de Uso

### Ejemplo con cURL

```bash
# Validar una transacción
curl -X POST "http://localhost:8000/api/v1/validate" \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "TRX001",
    "origin_account": "ACC001",
    "destination_account": "ACC002",
    "amount": "3000.00",
    "transaction_type": "FUND",
    "client_id": "C001",
    "client_name": "John Doe",
    "is_fraud_protected": false
  }'
```

### Ejemplo con Python

```python
import requests

# Endpoint de la API
url = "http://localhost:8000/api/v1/validate"

# Datos de la transacción
transaction = {
    "transaction_id": "TRX001",
    "origin_account": "ACC001",
    "destination_account": "ACC002",
    "amount": "3000.00",
    "transaction_type": "FUND",
    "client_id": "C001",
    "client_name": "John Doe",
    "is_fraud_protected": False
}

# Hacer la petición
response = requests.post(url, json=transaction)

# Procesar la respuesta
if response.status_code == 200:
    result = response.json()
    if result["is_approved"]:
        print(f"✅ Transacción aprobada: {result['message']}")
    else:
        print(f"❌ Transacción rechazada: {result['reason']}")
else:
    print(f"Error: {response.status_code}")
```

### Ejemplo con JavaScript/Node.js

```javascript
const axios = require('axios');

// Endpoint de la API
const url = 'http://localhost:8000/api/v1/validate';

// Datos de la transacción
const transaction = {
  transaction_id: 'TRX001',
  origin_account: 'ACC001',
  destination_account: 'ACC002',
  amount: '3000.00',
  transaction_type: 'FUND',
  client_id: 'C001',
  client_name: 'John Doe',
  is_fraud_protected: false
};

// Hacer la petición
axios.post(url, transaction)
  .then(response => {
    const result = response.data;
    if (result.is_approved) {
      console.log(`✅ Transacción aprobada: ${result.message}`);
    } else {
      console.log(`❌ Transacción rechazada: ${result.reason}`);
    }
  })
  .catch(error => {
    console.error('Error:', error.message);
  });
```

## 🐳 Despliegue

### Docker Compose (Desarrollo)

```bash
# Iniciar el servicio
docker-compose up -d

# Ver logs
docker-compose logs -f

# Detener el servicio
docker-compose down
```

### Docker (Producción)

```bash
# Construir la imagen
docker build -t fraud-validation-api:1.0.0 .

# Ejecutar el contenedor
docker run -d \
  --name fraud-validation-api \
  -p 8000:8000 \
  -e LOG_LEVEL=INFO \
  fraud-validation-api:1.0.0

# Ver logs
docker logs -f fraud-validation-api
```

### Kubernetes

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: fraud-validation-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: fraud-validation-api
  template:
    metadata:
      labels:
        app: fraud-validation-api
    spec:
      containers:
      - name: api
        image: fraud-validation-api:1.0.0
        ports:
        - containerPort: 8000
        env:
        - name: LOG_LEVEL
          value: "INFO"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: fraud-validation-api
spec:
  selector:
    app: fraud-validation-api
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

## ⚙️ Configuración

### Variables de Entorno

Crea un archivo `.env` basado en `.env.example`:

```bash
cp .env.example .env
```

Variables disponibles:

| Variable | Descripción | Default |
|----------|-------------|---------|
| `HOST` | Host del servidor | `0.0.0.0` |
| `PORT` | Puerto del servidor | `8000` |
| `LOG_LEVEL` | Nivel de logging | `INFO` |
| `HIGH_RISK_THRESHOLD` | Umbral de alto riesgo | `5000.00` |
| `ENABLE_FRAUD_PROTECTION_ON_REJECTION` | Auto-habilitar protección | `true` |
| `CORS_ORIGINS` | Orígenes CORS permitidos | `*` |

### Configuración Personalizada

```python
from modern_microservice import FraudValidationService, FraudConfig
from decimal import Decimal

# Crear configuración personalizada
config = FraudConfig(
    high_risk_threshold=Decimal("10000.00"),
    enable_fraud_protection_on_rejection=True
)

# Usar en el servicio
service = FraudValidationService(config=config)
```

## 📊 Códigos de Respuesta

| Código | Significado | Descripción |
|--------|-------------|-------------|
| `0` | Aprobado | Transacción aprobada |
| `400` | Bad Request | Datos de entrada inválidos |
| `403` | Forbidden | Transacción rechazada (fraude detectado) |
| `500` | Internal Error | Error interno del servidor |

## 🔒 Reglas de Negocio

La API implementa las siguientes reglas de detección de fraude:

1. **R1**: Transacciones > $5000 son de alto riesgo
2. **R2**: Alto riesgo SIN protección → **RECHAZADO** (403)
3. **R3**: Alto riesgo CON protección → **APROBADO** (0)
4. **R4**: Bajo riesgo con tipo inválido → **RECHAZADO** (403)
5. **R5**: Bajo riesgo tipo FUND → **APROBADO** (0)

## 🧪 Testing

### Pruebas con Swagger UI

1. Abre http://localhost:8000/docs
2. Expande el endpoint `/api/v1/validate`
3. Click en "Try it out"
4. Modifica el JSON de ejemplo
5. Click en "Execute"

### Pruebas Automatizadas

```bash
# Instalar dependencias de testing
pip install pytest pytest-asyncio httpx

# Ejecutar tests
pytest tests/ -v

# Con cobertura
pytest tests/ --cov=modern_microservice --cov-report=html
```

## 📚 Documentación Adicional

- [Documentación del Microservicio](modern_microservice/README.md)
- [Plan de Refactorización](analysis/refactoring-plan.md)
- [Análisis de Dependencias](analysis/dependency-analysis-report.md)

## 🤝 Soporte

Para reportar problemas o solicitar características:

1. Revisa la documentación en `/docs`
2. Verifica el health check en `/health`
3. Consulta los logs del contenedor

## 📝 Licencia

MIT License - Ver archivo LICENSE para más detalles.

---

**Desarrollado por**: Synapse-Z Team  
**Versión**: 1.0.0  
**Última actualización**: 2026-05-03