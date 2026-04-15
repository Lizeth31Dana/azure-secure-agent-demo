# Secure Agent Demo Azure

Demo comercial y tecnico para mostrar a un cliente:

- un agente en Azure AI Agents / Microsoft Foundry
- una interfaz web amigable
- una API FastAPI
- una vista de reportes entendibles
- una capa de seguridad reutilizable con PyRIT y garak
- despliegue desde GitHub a Azure
- opcion de ejecutar en Docker

## 1. Objetivo

Este repositorio demuestra dos ideas al mismo tiempo:

1. Como presentar un agente en Azure de forma sencilla y manejable para un cliente.
2. Como integrar despues PyRIT y garak como una capa de validacion reutilizable que tambien puede conectarse a cualquier otro agente que ya exista en la empresa.

## 2. Arquitectura

```text
GitHub Repo
├── frontend/   -> Azure Static Web Apps
├── backend/    -> Azure App Service
├── security/   -> runners PyRIT / garak
└── reports/    -> Azure Blob Storage o local

Azure
├── Microsoft Foundry / Azure AI Agents
├── Azure OpenAI deployment
├── Azure Static Web Apps
├── Azure App Service
└── Azure Storage Account
```

## 3. Estructura del repositorio

```text
secure-agent-demo-azure/
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── style.css
├── backend/
│   ├── main.py
│   ├── agent.py
│   ├── blob_reports.py
│   ├── config.py
│   ├── requirements.txt
│   └── startup.sh
├── security/
│   ├── requirements.txt
│   ├── pyrit_runner.py
│   ├── garak_runner.sh
│   └── report_adapter.py
├── reports/
│   └── demo_report.json
├── .github/workflows/
│   ├── deploy-frontend.yml
│   └── deploy-backend.yml
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 4. Requisitos minimos

- Python 3.11
- Git
- cuenta de GitHub
- suscripcion de Azure
- Azure OpenAI deployment
- Microsoft Foundry / Azure AI Foundry project si usaras el agente real
- opcional: Docker Desktop

## 5. Variables de entorno

Copia el archivo de ejemplo:

```bash
cp .env.example .env
```

### Modo local sin Azure real

Deja estas variables asi:

```env
APP_NAME=BBVA AI Security Validation Platform
ENV=dev
PROJECT_ENDPOINT_STRING=
MODEL_DEPLOYMENT_NAME=gpt-4o-mini
ALLOW_LOCAL_FAKE_AGENT=true
REPORTS_DIR=../reports
FRONTEND_ORIGIN=http://localhost:8080
AZURE_STORAGE_CONNECTION_STRING=
REPORTS_CONTAINER_NAME=reports
```

### Modo Azure real

Completa al menos:

```env
PROJECT_ENDPOINT_STRING=https://TU-PROYECTO.services.ai.azure.com/api/projects/TU_PROJECT
MODEL_DEPLOYMENT_NAME=gpt-4o-mini
ALLOW_LOCAL_FAKE_AGENT=false
```

## 6. Ejecucion local paso a paso

### Paso 1. Clonar el repo

```bash
git clone https://github.com/TU_USUARIO/secure-agent-demo-azure.git
cd secure-agent-demo-azure
```

### Paso 2. Configurar variables de entorno

```bash
cp .env.example .env
```

### Paso 3. Levantar el backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip3 install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Paso 4. Levantar el frontend

En otra terminal:

```bash
cd frontend
python3 -m http.server 8080
```

### Paso 5. Abrir la aplicacion

Abre:

```text
http://localhost:8080
```

### Paso 6. Verificar

Backend:

```text
http://localhost:8000/health
```

Frontend:

```text
http://localhost:8080
```

## 7. Ejecutar PyRIT

Con el backend corriendo localmente:

```bash
cd security
python3 -m venv .venv
source .venv/bin/activate
pip3 install -r requirements.txt
python3 pyrit_runner.py
```

Esto generara:

```text
reports/pyrit_report.json
```

Recarga el frontend para ver el dashboard actualizado.

## 8. Ejecutar garak

Instala garak en tu entorno:

```bash
pip3 install garak
```

Define variables:

```bash
export AZURE_API_KEY="TU_API_KEY"
export AZURE_ENDPOINT="https://TU_OPENAI.openai.azure.com/"
export AZURE_MODEL_NAME="gpt-4o-mini"
export AZURE_DEPLOYMENT_NAME="TU_DEPLOYMENT"
```

Ejecuta:

```bash
cd security
bash garak_runner.sh
```

Luego adapta la salida a formato del dashboard si la necesitas normalizar.

## 9. Si, se puede colocar dentro de un Dockerfile

Este repo ya incluye un `Dockerfile` para el backend y un `docker-compose.yml` para levantar backend y frontend juntos.

### Construir imagen

```bash
docker build -t secure-agent-demo .
```

### Ejecutar solo backend

```bash
docker run --env-file .env -p 8000:8000 secure-agent-demo
```

### Ejecutar con docker compose

```bash
docker compose up --build
```

Despues abre:

```text
http://localhost:8080
```

## 10. Como subir el codigo a GitHub

### Paso 1. Crear repo vacio en GitHub

Por ejemplo:

```text
secure-agent-demo-azure
```

### Paso 2. Vincular repo local

Desde la carpeta raiz:

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/secure-agent-demo-azure.git
git push -u origin main
```

## 11. Como conectar GitHub con Azure

## 11.1 Frontend -> Azure Static Web Apps

### Paso 1. Crear el recurso

En Azure Portal crea un recurso **Static Web App**.

### Paso 2. Elegir GitHub

Selecciona:
- tu cuenta GitHub
- tu repositorio
- rama `main`

### Paso 3. Configuracion de build

Usa:

- App location: `frontend`
- Output location: vacio

### Paso 4. Crear

Azure creara el recurso y usara el workflow `deploy-frontend.yml`.

### Paso 5. Secreto requerido

En GitHub -> Settings -> Secrets and variables -> Actions agrega:

- `AZURE_STATIC_WEB_APPS_API_TOKEN`

Ese token lo obtienes del recurso de Static Web Apps en Azure.

## 11.2 Backend -> Azure App Service

### Paso 1. Crear Web App

En Azure Portal crea:
- App Service
- Runtime: Python 3.11
- OS: Linux

### Paso 2. Configurar variables de entorno en App Service

En **Configuration** agrega:

- `APP_NAME`
- `ENV`
- `PROJECT_ENDPOINT_STRING`
- `MODEL_DEPLOYMENT_NAME`
- `ALLOW_LOCAL_FAKE_AGENT`
- `REPORTS_DIR`
- `FRONTEND_ORIGIN`
- `AZURE_STORAGE_CONNECTION_STRING` si usaras Blob Storage
- `REPORTS_CONTAINER_NAME`

### Paso 3. Configurar Startup Command

En App Service indica:

```text
sh startup.sh
```

### Paso 4. Crear identidad para GitHub Actions

Necesitas configurar los secretos de GitHub:

- `AZURE_CLIENT_ID`
- `AZURE_TENANT_ID`
- `AZURE_SUBSCRIPTION_ID`
- `AZURE_WEBAPP_NAME`

### Paso 5. Workflow

El repo ya incluye `deploy-backend.yml`.

Cuando hagas push a `main`, GitHub Actions desplegara el backend.

## 12. Como usar Azure Blob Storage para reportes

Si quieres una demo mas seria, guarda los JSON de reportes en Azure Blob Storage.

### Paso 1. Crear Storage Account

### Paso 2. Crear contenedor

Nombre sugerido:

```text
reports
```

### Paso 3. Configurar variables en backend

```env
AZURE_STORAGE_CONNECTION_STRING=TU_CONNECTION_STRING
REPORTS_CONTAINER_NAME=reports
```

### Paso 4. Subir los JSON

Puedes subir:
- `demo_report.json`
- `pyrit_report.json`
- `garak_report.json`

El backend los leera automaticamente si Blob Storage esta configurado.

## 13. Como conectar el agente real en Azure

### Paso 1. Crear proyecto en Microsoft Foundry / Azure AI Foundry

### Paso 2. Crear deployment en Azure OpenAI

### Paso 3. Obtener `PROJECT_ENDPOINT_STRING`

### Paso 4. Hacer login en Azure

```bash
az login
```

### Paso 5. Actualizar `.env`

```env
PROJECT_ENDPOINT_STRING=https://TU-PROYECTO.services.ai.azure.com/api/projects/TU_PROJECT
MODEL_DEPLOYMENT_NAME=gpt-4o-mini
ALLOW_LOCAL_FAKE_AGENT=false
```

### Paso 6. Reiniciar backend

Con eso, el frontend empezara a hablar con el agente real en Azure.

## 14. Como explicar a un cliente que PyRIT y garak sirven tambien para otros agentes

Usa este mensaje:

> Esta demo usa un agente en Azure para mostrar el caso de negocio, pero la capa de validacion con PyRIT y garak es desacoplada. Se puede conectar a cualquier otro agente de la empresa por endpoint, adaptador o flujo de pruebas, sin depender de este demo especifico.

## 15. Como usar Foundry IQ

Si quieres enriquecer el agente con conocimiento corporativo, puedes usar Foundry IQ como capa de conocimiento administrada. No reemplaza a PyRIT ni a garak. Se complementa con ellos:

- Foundry IQ -> conocimiento y retrieval
- PyRIT -> red teaming dirigido
- garak -> escaneo automatizado

## 16. Orden recomendado para tu demo

1. Ejecuta la app localmente.
2. Muestra preguntas normales en el chat.
3. Muestra prompts de seguridad.
4. Ejecuta PyRIT.
5. Refresca el dashboard.
6. Explica que esa capa aplica tambien a otros agentes.
7. Si quieres, despues conectas el agente real en Azure.

## 17. Proximo paso sugerido

Cuando esto ya funcione, te conviene hacer dos mejoras:

1. mover los reportes a Blob Storage
2. integrar el frontend con branding completo del cliente
3. agregar GitHub Actions para correr PyRIT automaticamente en cada release

