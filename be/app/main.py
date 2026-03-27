from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import auth, rooms, guests, reservations, ws

app = FastAPI(title="StayEase API")

# Configuramos CORS para permitir que Flask consuma nuestra API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5000", "http://fe:5000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registramos todos los routers (nuestros endpoints)
app.include_router(auth.router)
app.include_router(rooms.router)
app.include_router(guests.router)
app.include_router(reservations.router)
app.include_router(ws.router)

# Endpoint de prueba para el healthcheck
@app.get("/health")
def health():
    return {"status": "ok"}