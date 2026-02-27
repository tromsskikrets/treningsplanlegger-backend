from pprint import pprint
from typing import Optional
from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from auth.identity_provider.IDPWrapper_provider import get_IDP_Wrapper
from auth.identity_provider.IdP_Wrapper import IDPWrapper
from auth.pkce.PKCE_store import PKCEStore
from auth.pkce.pkce_store_provider import get_pkce_store
from auth.session.session_store import SessionStore
from auth.session.session_store_provider import get_session_store
from auth.user.user_service import UserService
from auth.user.user_service_provider import get_user_service
from auth.user.user_provider import get_current_user
from environment import ENVIRONMENT
import schema
from database import get_db

SESSION_COOKIE_NAME = "user_session"

router = APIRouter()

    
@router.get("/login", tags=["Auth"])
def login(
    redirect_to: Optional[str],
    pkce: PKCEStore = Depends(get_pkce_store),
    idp: IDPWrapper = Depends(get_IDP_Wrapper)
    ):
    state = pkce.generate_state()
    code_verifier = pkce.generate_verifier()
    code_challenge = pkce.generate_challenge(code_verifier)

    pkce.store(state, code_verifier, redirect_to)

    url = idp.generate_authorize_url(state, code_challenge)

    return RedirectResponse(url)


@router.get("/callback")
async def callback(
    code: str, 
    state: str, 
    db: Session = Depends(get_db), 
    pkce: PKCEStore = Depends(get_pkce_store),
    idp: IDPWrapper = Depends(get_IDP_Wrapper),
    userService: UserService = Depends(get_user_service), 
    sessionStore: SessionStore = Depends(get_session_store)
    ):

    pkce_entry = pkce.pop(state)
    if not pkce_entry:
        raise HTTPException(status_code=400, detail="Invalid or expired state")

    try:
        tokens = await idp.exchange_code_for_token(code, pkce_entry.code_verifier)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Token exchange failed: {e}")

    id_token_claims = idp.verify_access_token(tokens["access_token"])

    user = idp.get_or_create_user(id_token_claims,userService, db)

    session_id, session = sessionStore.create(
        user_id=user.id,
        sub=user.sub
    )

    response = RedirectResponse(
        url=pkce_entry.redirect_to if pkce_entry.redirect_to is not None else "/",
        status_code=302
        )
    
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=session_id,
        httponly=True,
        secure=ENVIRONMENT == "Production",
        samesite="lax",
        expires=session.expires_at,
        path="/",
    )

    return response

@router.post("/logout", tags=["Auth"])
def logout(
    response: Response,
    user_session_id: str | None = Cookie(None, alias=SESSION_COOKIE_NAME),
    sessionstore: SessionStore = Depends(get_session_store),
):
    if user_session_id is None:
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    # Invalidate the session server-side
    sessionstore.delete(user_session_id)

    # Clear the session cookie
    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        path="/",
        secure=ENVIRONMENT == "Production",
        samesite="lax",
    )


    return Response(status_code=status.HTTP_204_NO_CONTENT)




@router.get("/current", response_model=schema.User, tags=["Auth"])
def read_current_user(
    user: schema.User = Depends(get_current_user)
) -> schema.User:
    """
    Retrieve the current authenticated user based on session cookie.
    """

    return user