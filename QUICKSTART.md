# 🚀 Guía de Inicio Rápido - Fraud Validation API

Esta guía te ayudará a poner en marcha la API de validación de fraude en menos de 5 minutos.

## 📋 Prerrequisitos

Elige una de las siguientes opciones:

### Opción A: Con Docker (Recomendado)
- Docker instalado
- Docker Compose instalado

### Opción B: Sin Docker
- Python 3.11 o superior
- pip (gestor de paquetes de Python)

## 🎯 Opción A: Inicio Rápido con Docker

### Paso 1: Clonar o navegar al proyecto

```bash
cd "d:/BOB Hackathon/Z-Synapse"
```

### Paso 2: Construir y ejecutar con Docker Compose

```bash
docker-compose up -d
```

### Paso 3: Verificar que está funcionando

```bash
# Verificar el health check
curl http://localhost:8000/health

# O abrir en el navegador
# http://localhost:8000/health
```

### Paso 4: Acceder a la documentación interactiva

Abre tu navegador en:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

¡Listo! La API está corriendo en http://localhost:8000

---

## 🐍 Opción B: Inicio Rápido sin Docker

### Paso 1: Navegar al proyecto

```bash
cd "d:/BOB Hackathon/Z-Synapse"
```

### Paso 2: Crear entorno virtual (opcional pero recomendado)

```bash
# Windows PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1

# Windows CMD
python -m venv venv
venv\Scripts\activate.bat

# Linux/Mac
python -m venv venv
source venv/bin/activate
```

### Paso 3: Instalar dependencias

```bash
pip install -r requirements.txt
```

### Paso 4: Ejecutar el servidor

```bash
# Opción 1: Con uvicorn directamente
uvicorn modern_microservice.api.main:app --reload --host 0.0.0.0 --port 8000

# Opción 2: Ejecutar el módulo
python -m modern_microservice.api.main
```

### Paso 5: Verificar que está funcionando

Abre tu navegador en:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

---

## 🧪 Probar la API

### Prueba 1: Health Check

```bash
curl http://localhost:8000/health
```

**Respuesta esperada:**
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

### Prueba 2: Validar una transacción de bajo riesgo (APROBADA)

```bash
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

**Respuesta esperada:**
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

### Prueba 3: Validar una transacción de alto riesgo sin protección (RECHAZADA)

```bash
curl -X POST "http://localhost:8000/api/v1/validate" \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "TRX002",
    "origin_account": "ACC003",
    "destination_account": "ACC004",
    "amount": "6000.00",
    "transaction_type": "FUND",
    "client_id": "C002",
    "client_name": "Jane Smith",
    "is_fraud_protected": false
  }'
```

**Respuesta esperada:**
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
    "client_id": "C002",
    "name": "Jane Smith",
    "is_fraud_protected": true
  }
}
```

### Prueba 4: Usar la interfaz Swagger

1. Abre http://localhost:8000/docs
2. Expande el endpoint **POST /api/v1/validate**
3. Click en **"Try it out"**
4. Modifica el JSON de ejemplo si lo deseas
5. Click en **"Execute"**
6. Revisa la respuesta

---

## 📊 Endpoints Disponibles

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/` | Información básica de la API |
| GET | `/health` | Health check del servicio |
| GET | `/docs` | Documentación Swagger UI |
| GET | `/redoc` | Documentación ReDoc |
| POST | `/api/v1/validate` | Validar una transacción |
| POST | `/api/v1/validate/batch` | Validar múltiples transacciones |
| GET | `/api/v1/config` | Obtener configuración actual |

---

## 🛑 Detener el Servicio

### Con Docker:
```bash
docker-compose down
```

### Sin Docker:
Presiona `Ctrl+C` en la terminal donde está corriendo el servidor.

---

## 🔧 Solución de Problemas

### Error: "Puerto 8000 ya está en uso"

**Solución 1**: Cambiar el puerto
```bash
# Con Docker
# Editar docker-compose.yml y cambiar "8000:8000" a "8001:8000"

# Sin Docker
uvicorn modern_microservice.api.main:app --port 8001
```

**Solución 2**: Detener el proceso que usa el puerto
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

### Error: "Module not found"

```bash
# Asegúrate de estar en el directorio correcto
cd "d:/BOB Hackathon/Z-Synapse"

# Reinstala las dependencias
pip install -r requirements.txt
```

### Error: "Docker daemon not running"

```bash
# Inicia Docker Desktop (Windows/Mac)
# O inicia el servicio Docker (Linux)
sudo systemctl start docker
```

---

## 📚 Próximos Pasos

1. **Explorar la documentación**: http://localhost:8000/docs
2. **Leer la documentación completa**: [API_README.md](API_README.md)
3. **Revisar el código fuente**: [modern_microservice/](modern_microservice/)
4. **Configurar variables de entorno**: Copiar `.env.example` a `.env`
5. **Integrar con tu aplicación**: Ver ejemplos en [API_README.md](API_README.md)

---

## 💡 Ejemplos de Integración

### Python
```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/validate",
    json={
        "transaction_id": "TRX001",
        "origin_account": "ACC001",
        "destination_account": "ACC002",
        "amount": "3000.00",
        "transaction_type": "FUND",
        "client_id": "C001",
        "client_name": "John Doe",
        "is_fraud_protected": False
    }
)

result = response.json()
print(f"Aprobada: {result['is_approved']}")
```

### JavaScript/Node.js
```javascript
const axios = require('axios');

const response = await axios.post(
  'http://localhost:8000/api/v1/validate',
  {
    transaction_id: 'TRX001',
    origin_account: 'ACC001',
    destination_account: 'ACC002',
    amount: '3000.00',
    transaction_type: 'FUND',
    client_id: 'C001',
    client_name: 'John Doe',
    is_fraud_protected: false
  }
);

console.log(`Aprobada: ${response.data.is_approved}`);
```

---

## 🆘 Soporte

Si encuentras algún problema:

1. Revisa la sección de **Solución de Problemas** arriba
2. Consulta la documentación completa en [API_README.md](API_README.md)
3. Verifica los logs:
   - Con Docker: `docker-compose logs -f`
   - Sin Docker: Revisa la salida de la terminal

---

**¡Felicidades! 🎉 Tu API de validación de fraude está lista para usar.**