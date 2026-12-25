
from datetime import datetime, timedelta, timezone

import jwt

from fastapi import Header, HTTPException

from backend.core.config import settings
from backend.core.supabase import supabase_admin


# ============================================================
# JWT CONFIGURATION
# ============================================================

ALGORITHM = "HS256"
TOKEN_EXPIRE_DAYS = 7


# ============================================================
# CREATE JWT TOKEN
# ============================================================

def create_access_token(user_id: str) -> str:
    """
    Generate a signed JWT access token.

    The token contains:
    - sub: User ID
    - iat: Issued-at timestamp
    - exp: Expiration timestamp
    """

    if not user_id:
        raise ValueError("User ID is required to create a token")

    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(days=TOKEN_EXPIRE_DAYS),
    }

    return jwt.encode(
        payload,
        settings.jwt_secret,
        algorithm=ALGORITHM,
    )


# ============================================================
# VERIFY JWT AND GET CURRENT USER
# ============================================================

def get_current_user(
    authorization: str | None = Header(default=None),
) -> dict:
    """
    Verify the Bearer JWT and return the authenticated user.

    Every protected API endpoint should use:

        current_user: dict = Depends(get_current_user)

    The user is fetched from the login table instead of
    trusting user information supplied by the frontend.
    """

    # ========================================================
    # VALIDATE AUTHORIZATION HEADER
    # ========================================================

    if not authorization:
        raise HTTPException(
            status_code=401,
            detail="Login required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    parts = authorization.strip().split()

    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication header.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = parts[1].strip()

    if not token:
        raise HTTPException(
            status_code=401,
            detail="Authentication token is missing.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # ========================================================
    # VERIFY JWT SIGNATURE AND CLAIMS
    # ========================================================

    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[ALGORITHM],
            options={
                "require": ["sub", "iat", "exp"],
                "verify_signature": True,
                "verify_exp": True,
                "verify_iat": True,
            },
        )

        user_id = payload.get("sub")

        if not isinstance(user_id, str) or not user_id.strip():
            raise HTTPException(
                status_code=401,
                detail="Invalid login session.",
                headers={"WWW-Authenticate": "Bearer"},
            )

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="Login session expired. Please login again.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid login session.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # ========================================================
    # FETCH AUTHENTICATED USER FROM SUPABASE
    # ========================================================

    try:
        response = (
            supabase_admin
            .table("login")
            .select(
                "id, full_name, email, card_retention_days"
            )
            .eq("id", user_id)
            .limit(1)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=401,
                detail="User account not found.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        current_user = response.data[0]

        # ====================================================
        # VERIFY RETURNED USER ID
        # ====================================================

        if str(current_user.get("id")) != user_id:
            raise HTTPException(
                status_code=401,
                detail="User authentication failed.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return current_user

    except HTTPException:
        raise

    except Exception as e:
        print(
            "AUTHENTICATION DATABASE ERROR:",
            repr(e),
        )

        raise HTTPException(
            status_code=503,
            detail=(
                "Unable to verify your account. "
                "Please try again."
            ),
        ) from e
