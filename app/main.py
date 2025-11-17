from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1 import adoption_aplication
from app.api.v1 import donations
from app.api.v1 import vaccines
from app.api.v1 import pets

app = FastAPI(
    title="PETS-BACKEND-FASTAPI",
    version=settings.app_version,
    description="API con FastAPI y PostgreSQL",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Cambiar despuesss
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)





# Pet Router
app.include_router(
    pets.router,
    prefix=settings.API_V1_PREFIX,
    tags=["pets"]
)


# Vaccine Router
app.include_router(
    vaccines.router,
    prefix=settings.API_V1_PREFIX,
    tags=["vaccines"]
)


# Donation Router
app.include_router(
    donations.router,
    prefix=settings.API_V1_PREFIX,
    tags=["donations"]
)


# AdoptionAplication Router
app.include_router(
    adoption_aplication.router,
    prefix=settings.API_V1_PREFIX,
    tags=["adoption_applications"]
)

@app.get("/")
async def root():
    return {
        "message": f"Bienvenido a {settings.app_name}",
        "version": settings.app_version,
        "docs": "/docs"
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}