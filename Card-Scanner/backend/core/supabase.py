
from uuid import uuid4

from supabase import create_client, Client

from backend.core.config import settings


# ============================================================
# NORMAL SUPABASE CLIENT
# ============================================================

# Uses the normal Supabase API key.
# Keep this client for operations that should not require
# service-role privileges.

supabase: Client = create_client(
    settings.supabase_url,
    settings.supabase_key,
)


# ============================================================
# SERVER-ONLY ADMIN CLIENT
# ============================================================

# This client uses the service-role secret.
# NEVER expose this key to the frontend.

supabase_admin: Client = create_client(
    settings.supabase_url,
    settings.supabase_secret_key,
)


# ============================================================
# STORAGE CONFIGURATION
# ============================================================

CARD_LOGOS_BUCKET = "card-logos"


# ============================================================
# GENERATE USER-SPECIFIC STORAGE PATH
# ============================================================

def get_user_logo_path(
    user_id: str,
    file_name: str,
) -> str:
    """
    Generate a storage path belonging to one user.

    Example:
        user-id/logos/uuid.png
    """

    if not user_id or not str(user_id).strip():
        raise ValueError("Valid user ID is required")

    if not file_name or "/" in file_name or "\\" in file_name:
        raise ValueError("Invalid logo filename")

    return f"{user_id}/logos/{file_name}"


# ============================================================
# UPLOAD COMPANY LOGO
# ============================================================

def upload_company_logo(
    logo_bytes: bytes,
    user_id: str,
) -> str | None:
    """
    Upload a company logo into the authenticated user's
    private storage folder.

    Returns the storage path, NOT a public URL.

    Example:
        user-id/logos/uuid.png

    The frontend should not use this path as a public URL.
    A backend endpoint must generate a short-lived signed URL
    after verifying ownership.
    """

    if not logo_bytes:
        return None

    if not user_id or not str(user_id).strip():
        raise ValueError("Authenticated user ID is required")

    file_name = f"{uuid4()}.png"

    file_path = get_user_logo_path(
        user_id=str(user_id),
        file_name=file_name,
    )

    try:
        supabase_admin.storage.from_(
            CARD_LOGOS_BUCKET
        ).upload(
            path=file_path,
            file=logo_bytes,
            file_options={
                "content-type": "image/png",
                "upsert": "false",
            },
        )

        print("COMPANY LOGO UPLOADED")
        print("USER ID:", user_id)
        print("STORAGE PATH:", file_path)

        return file_path

    except Exception as e:
        print("COMPANY LOGO UPLOAD ERROR:", repr(e))
        raise RuntimeError("Failed to upload company logo") from e


# ============================================================
# CREATE SIGNED LOGO URL
# ============================================================

def create_logo_signed_url(
    file_path: str,
    user_id: str,
    expires_in: int = 300,
) -> str | None:
    """
    Generate a short-lived signed URL only for a logo
    stored inside the authenticated user's folder.
    """

    if not user_id or not str(user_id).strip():
        raise ValueError("Authenticated user ID is required")

    expected_prefix = f"{user_id}/logos/"

    if not file_path or not file_path.startswith(expected_prefix):
        raise PermissionError(
            "You do not have permission to access this logo"
        )

    if expires_in < 1 or expires_in > 3600:
        raise ValueError(
            "Signed URL expiration must be between 1 and 3600 seconds"
        )

    try:
        response = (
            supabase_admin.storage
            .from_(CARD_LOGOS_BUCKET)
            .create_signed_url(
                file_path,
                expires_in,
            )
        )

        if isinstance(response, dict):
            return (
                response.get("signedURL")
                or response.get("signedUrl")
            )

        return None

    except Exception as e:
        print("SIGNED LOGO URL ERROR:", repr(e))
        raise RuntimeError("Unable to generate logo URL") from e


# ============================================================
# DELETE COMPANY LOGO
# ============================================================

def delete_company_logo(
    file_path: str,
    user_id: str,
) -> bool:
    """
    Delete a company logo only from the authenticated
    user's storage folder.
    """

    if not user_id or not str(user_id).strip():
        raise ValueError("Authenticated user ID is required")

    expected_prefix = f"{user_id}/logos/"

    if not file_path or not file_path.startswith(expected_prefix):
        raise PermissionError(
            "You cannot delete another user's logo"
        )

    try:
        response = (
            supabase_admin.storage
            .from_(CARD_LOGOS_BUCKET)
            .remove([file_path])
        )

        return bool(response)

    except Exception as e:
        print("COMPANY LOGO DELETE ERROR:", repr(e))
        raise RuntimeError("Failed to delete company logo") from e
