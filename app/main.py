import os
import time
import logging
import requests
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr
from opentelemetry import trace, metrics
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlite3 import SQLite3Instrumentor
from app.database import get_conn, init_db

# ==============================================================================
# INTERRUPTOR DE DEMOSTRACIÓN EN CLASE (Cambiar a True para push fallido)
# ==============================================================================
SIMULATE_BUG = False

# --- Configuración OpenTelemetry (OTLP) ---
OTLP_ENDPOINT = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "")
OTLP_HEADERS_RAW = os.getenv("OTEL_EXPORTER_OTLP_HEADERS", "")
SERVICE_NAME = os.getenv("OTEL_SERVICE_NAME", "gestion-usuarios-app")

resource = Resource.create({"service.name": SERVICE_NAME})
tracer_provider = TracerProvider(resource=resource)
trace.set_tracer_provider(tracer_provider)

if OTLP_ENDPOINT:
    headers_dict = dict(item.split("=", 1) for item in OTLP_HEADERS_RAW.split(",") if "=" in item)
    span_exporter = OTLPSpanExporter(endpoint=f"{OTLP_ENDPOINT}/v1/traces", headers=headers_dict)
    tracer_provider.add_span_processor(BatchSpanProcessor(span_exporter))

    metric_exporter = OTLPMetricExporter(endpoint=f"{OTLP_ENDPOINT}/v1/metrics", headers=headers_dict)
    reader = PeriodicExportingMetricReader(metric_exporter, export_interval_millis=5000)
    meter_provider = MeterProvider(resource=resource, metric_readers=[reader])
    metrics.set_meter_provider(meter_provider)

SQLite3Instrumentor().instrument()

app = FastAPI(title="Sistema de Gestión de Usuarios - Proyecto Parcial 2")
FastAPIInstrumentor.instrument_app(app)

meter = metrics.get_meter(__name__)
http_requests_counter = meter.create_counter("app_http_requests_total", description="Total HTTP requests")
http_latency_hist = meter.create_histogram("app_http_latency_ms", description="HTTP latency in ms")

@app.on_event("startup")
def startup_event():
    init_db()

def emit_structured_log(level: str, endpoint: str, status_code: int, detail: str):
    if not OTLP_ENDPOINT:
        return
    try:
        base_o2 = OTLP_ENDPOINT.replace("/api/default", "")
        headers_dict = dict(item.split("=", 1) for item in OTLP_HEADERS_RAW.split(",") if "=" in item)
        headers_dict["Content-Type"] = "application/json"
        payload = [{
            "level": level,
            "service": SERVICE_NAME,
            "endpoint": endpoint,
            "statusCode": status_code,
            "message": detail,
            "timestamp": int(time.time() * 1_000_000)
        }]
        requests.post(f"{base_o2}/api/default/app_logs/_json", json=payload, headers=headers_dict, timeout=2)
    except Exception:
        pass

@app.middleware("http")
async def telemetry_middleware(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration_ms = round((time.time() - start) * 1000, 2)
    http_requests_counter.add(1, {"endpoint": request.url.path, "statusCode": str(response.status_code)})
    http_latency_hist.record(duration_ms, {"endpoint": request.url.path})
    emit_structured_log("INFO" if response.status_code < 400 else "ERROR", request.url.path, response.status_code, f"Latency {duration_ms}ms")
    return response

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    role: str = "user"

class LoginRequest(BaseModel):
    email: str
    password: str

class UserUpdateRequest(BaseModel):
    name: str
    email: str
    role: str = "user"

@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    html_file = os.path.join(os.path.dirname(__file__), "static", "index.html")
    with open(html_file, "r", encoding="utf-8") as f:
        return f.read()

@app.get("/health")
def health_check():
    if SIMULATE_BUG:
        raise HTTPException(status_code=500, detail="Error intencional inyectado para prueba de CI/CD")
    return {"status": "healthy", "service": SERVICE_NAME}

@app.post("/api/register", status_code=201)
def register_user(data: RegisterRequest):
    if SIMULATE_BUG:
        raise HTTPException(status_code=500, detail="Fallo simulado en registro")
    if len(data.name.strip()) < 2 or "@" not in data.email or len(data.password) < 6:
        raise HTTPException(status_code=400, detail="Datos de registro inválidos")
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
            (data.name.strip(), data.email.strip().lower(), data.password, data.role)
        )
        conn.commit()
        user_id = cur.lastrowid
        return {"id": user_id, "name": data.name.strip(), "email": data.email.strip().lower(), "role": data.role}
    except Exception:
        raise HTTPException(status_code=409, detail="El correo electrónico ya está registrado")
    finally:
        conn.close()

@app.post("/api/login")
def login_user(data: LoginRequest):
    if SIMULATE_BUG:
        raise HTTPException(status_code=500, detail="Fallo simulado en login")
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, name, email, role FROM users WHERE email = ? AND password = ?",
        (data.email.strip().lower(), data.password)
    )
    row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")
    return {
        "message": "Login exitoso",
        "token": f"jwt-token-{row['id']}-{int(time.time())}",
        "user": dict(row)
    }

@app.get("/api/users")
def list_users():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, name, email, role FROM users ORDER BY id ASC")
    users = [dict(r) for r in cur.fetchall()]
    conn.close()
    return users

@app.get("/api/users/{user_id}")
def get_user(user_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, name, email, role FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return dict(row)

@app.put("/api/users/{user_id}")
def update_user(user_id: int, data: UserUpdateRequest):
    if len(data.name.strip()) < 2 or "@" not in data.email:
        raise HTTPException(status_code=400, detail="Datos de actualización inválidos")
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE id = ?", (user_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    try:
        cur.execute(
            "UPDATE users SET name = ?, email = ?, role = ? WHERE id = ?",
            (data.name.strip(), data.email.strip().lower(), data.role, user_id)
        )
        conn.commit()
    except Exception:
        conn.close()
        raise HTTPException(status_code=409, detail="Email duplicado")
    conn.close()
    return {"id": user_id, "name": data.name.strip(), "email": data.email.strip().lower(), "role": data.role}

@app.delete("/api/users/{user_id}")
def delete_user(user_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE id = ?", (user_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    cur.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
    return {"message": "Usuario eliminado correctamente", "id": user_id}