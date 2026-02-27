from urllib.parse import urlencode
import httpx
from pydantic import ValidationError
from auth.identity_provider.IdP_Wrapper import IDPWrapper
import jwt
from jwt import PyJWKClient
from typing import Dict, Optional
from datetime import timezone, datetime
from sqlalchemy.orm import Session as DBSession

from auth.identity_provider.claims import Claims
from auth.user.user_service import UserService
from schema.user import User

class MinIdrettWrapper(IDPWrapper):
    def __init__(
        self,
        issuer: str,
        client_id: str,
        redirect_uri: str,
        scope: Optional[str] = None
    ):
        self.issuer = issuer.rstrip("/")
        self.client_id = client_id
        self.redirect_uri = redirect_uri
        self.scope = scope

        self.authorize_endpoint = f"{self.issuer}/protocol/openid-connect/auth"
        self.token_endpoint = f"{self.issuer}/protocol/openid-connect/token"
        self.jwks_uri = f"{self.issuer}/protocol/openid-connect/certs"
        self.jwk_client = PyJWKClient(self.jwks_uri)

    def generate_authorize_url(
        self,
        state: str,
        code_challenge: str
    ) -> str:

        query = {
            "response_type": "code",
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "state": state,
            "code_challenge": code_challenge,
            "code_challenge_method": "S256",
        }

        return f"{self.authorize_endpoint}?{urlencode(query)}"
    
    async def exchange_code_for_token(
        self,
        code: str,
        code_verifier: str
    ) -> Dict[str, str]:

        data = {
            "grant_type": "authorization_code",
            "client_id": self.client_id,
            "code": code,
            "redirect_uri": self.redirect_uri,
            "code_verifier": code_verifier,
        }

        headers = {
            "Content-Type": "application/x-www-form-urlencoded"
        }

        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                self.token_endpoint,
                data=data,
                headers=headers
            )

        if response.status_code != 200:
            raise RuntimeError(
                f"Token endpoint error {response.status_code}: {response.text}"
            )

        return response.json()

    def verify_access_token(self, id_token: str) -> Claims:
        """
        Verify the ID token and return validated Claims object.
        Raises RuntimeError if invalid or expired.
        """

        # Get signing key from JWKS
        signing_key = self.jwk_client.get_signing_key_from_jwt(id_token).key

        # Decode JWT
        try:
            decoded_claims = jwt.decode(
                id_token,
                signing_key,
                algorithms=["RS256"],
                audience=self.client_id,
                issuer=self.issuer,
                options={
                    "require": ["exp", "iat", "sub"],
                    "verify_aud": False
                },
            )
        except jwt.ExpiredSignatureError:
            raise RuntimeError("ID token expired")
        except jwt.InvalidTokenError as e:
            raise RuntimeError(f"Invalid ID token: {e}")
        
        try:
            claims = Claims.model_validate(decoded_claims)
        except ValidationError as e:
            raise RuntimeError(f"ID token claims invalid: {e}")
        
        if claims.azp != self.client_id:
            raise RuntimeError("Token was not issued for this client")

        # Extra sanity check (optional, since Pydantic can handle exp if desired)
        now = datetime.now(tz=timezone.utc).timestamp()
        if claims.exp < now:
            raise RuntimeError("ID token expired")

        return claims
    
    def get_or_create_user(self, claims: Claims, userService: UserService, db: DBSession, ) -> User:
        """
        Given ID token claims, retrieve or create a local user in DB
        """
        user = userService.get_by_idp(idp=claims.iss, sub=claims.sub, db=db)
        if user is None:
            user = userService.create_from_idp(idp=claims.iss, sub=claims.sub,user_name=claims.name, email=claims.email, db=db)
        return user