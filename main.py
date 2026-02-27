from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from auth.user.user_provider import require_role
from auth.user.user_roles import UserRole
from endpoints import activity, image, misc, session, auth, user
from extractor.endpoints import extractor
from translation_service import translation_service


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=['Auth'])
app.include_router(activity.router, prefix="/api/activities", tags=['Activity'])
app.include_router(image.router, prefix="/api/images", tags=['Image'])
app.include_router(misc.router, prefix="/api", tags=['Misc'])
app.include_router(session.router, prefix="/api/sessions", tags=['Session'])
app.include_router(translation_service.router, prefix="/api/translation", tags=['Translation'])
app.include_router(extractor.router, prefix="/api/upload", tags=['Upload'], dependencies=[Depends(require_role(UserRole.MODERATOR))])
app.include_router(user.router, prefix="/api/user", tags=["User"])

