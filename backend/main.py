from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
 
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup code runs before yield
    logger.info("Starting up %s...", settings.app_name)
    yield
    # Shutdown code runs after yield
    await manager.stop_all_listeners()
    await close_redis()
 
app = FastAPI(title=settings.app_name, lifespan=lifespan)
 
app.add_middleware(CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
 
app.include_router(auth_router.router)
app.include_router(messages.router)
app.include_router(media.router)
 
@app.get("/health")
async def health_check():
    return {"status": "ok", "app": settings.app_name}
