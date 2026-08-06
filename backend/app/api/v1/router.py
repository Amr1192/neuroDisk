from fastapi import APIRouter

from app.api.v1 import auth, chats, core, documents, health, uploads

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(documents.router)
api_router.include_router(chats.router)
api_router.include_router(uploads.router)
api_router.include_router(core.users_router)
api_router.include_router(core.projects_router)
api_router.include_router(core.search_router)
api_router.include_router(core.analytics_router)
api_router.include_router(core.settings_router)
api_router.include_router(core.notifications_router)
api_router.include_router(core.bookmarks_router)
api_router.include_router(core.admin_router)
