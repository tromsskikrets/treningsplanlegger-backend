
from auth.identity_provider.MinIdrett_Wrapper import MinIdrettWrapper

from environment import OIDC_ISSUER, OIDC_CLIENT_ID, OIDC_REDIRECT_URL


_idp_wrapper = MinIdrettWrapper(
    issuer=OIDC_ISSUER,
    client_id=OIDC_CLIENT_ID,
    redirect_uri=OIDC_REDIRECT_URL,
)


def get_IDP_Wrapper():
    return _idp_wrapper