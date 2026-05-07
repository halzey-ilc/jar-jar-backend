from django.conf import settings
from google.auth.transport import requests
from google.oauth2 import id_token


class GoogleTokenError(Exception):
    pass


def verify_google_id_token(token: str) -> dict:
    if not settings.GOOGLE_CLIENT_IDS:
        raise GoogleTokenError("GOOGLE_CLIENT_ID is not configured.")

    last_error = None

    for client_id in settings.GOOGLE_CLIENT_IDS:
        try:
            id_info = id_token.verify_oauth2_token(
                token,
                requests.Request(),
                client_id,
            )
        except ValueError as exc:
            last_error = exc
            continue

        if not id_info.get("sub"):
            raise GoogleTokenError("Google token does not contain subject.")

        if not id_info.get("email"):
            raise GoogleTokenError("Google token does not contain email.")

        return id_info

    raise GoogleTokenError(f"Invalid Google ID token. {last_error}")