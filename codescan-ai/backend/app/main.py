from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .database import engine, Base
from .routes.auth import router as auth_router
from .routes.webhook import router as webhook_router
from .routes.stripe_routes import router as stripe_router
from .auth import get_current_user
from .models import User

Base.metadata.create_all(bind=engine)

app = FastAPI(title="JWT Auth API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(webhook_router)
app.include_router(stripe_router)


class UserResponse(BaseModel):
    id: int
    email: str
    subscription_tier: str
    review_count: int

    class Config:
        from_attributes = True


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_user)):
    return current_user
