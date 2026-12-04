from aiogram import Router

from app.handlers.start import router as start_router


def build_root_router() -> Router:
    """Assemble all feature routers into a single root router."""
    root = Router(name="root")
    root.include_router(start_router)
    return root
