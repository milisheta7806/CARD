
from datetime import datetime, timedelta, timezone
from typing import Any

from backend.core.supabase import supabase_admin


TABLE_NAME = "business_cards"
USER_TABLE_NAME = "login"

ALLOWED_RETENTION_DAYS = (1, 7, 30)


# ============================================================
# VALIDATE USER ID
# ============================================================

def _validate_user_id(user_id: str) -> str:
    """
    Validate the authenticated user's ID.

    Never accept an arbitrary user ID from frontend input.
    The API must pass the ID obtained from the verified JWT.
    """

    if not user_id or not isinstance(user_id, str):
        raise ValueError("A valid authenticated user ID is required")

    user_id = user_id.strip()

    if not user_id:
        raise ValueError("User ID cannot be empty")

    return user_id


# ============================================================
# QR CODE NORMALIZATION
# ============================================================

def _normalize_qr_codes(qr_codes: Any) -> list[str]:
    """
    Normalize QR codes before saving.

    Rules:
    - None -> []
    - Ignore empty values
    - Convert values to strings
    - Remove duplicate QR codes
    - Preserve original order
    """

    if not qr_codes:
        return []

    if not isinstance(qr_codes, (list, tuple)):
        qr_codes = [qr_codes]

    normalized: list[str] = []

    for qr in qr_codes:
        if qr is None:
            continue

        value = str(qr).strip()

        if value and value not in normalized:
            normalized.append(value)

    return normalized


# ============================================================
# GET USER CARD RETENTION SETTINGS
# ============================================================

def _get_retention_days(user_id: str) -> int | None:
    """
    Read card retention settings for one user only.
    """

    response = (
        supabase_admin
        .table(USER_TABLE_NAME)
        .select("card_retention_days")
        .eq("id", user_id)
        .limit(1)
        .execute()
    )

    if not response.data:
        raise ValueError("Authenticated user account was not found")

    retention_days = response.data[0].get("card_retention_days")

    if retention_days is None:
        return None

    try:
        retention_days = int(retention_days)
    except (TypeError, ValueError):
        return None

    if retention_days not in ALLOWED_RETENTION_DAYS:
        return None

    return retention_days


# ============================================================
# CREATE BUSINESS CARD
# ============================================================

def create_card(
    card_data: dict,
    user_id: str,
) -> dict:
    """
    Save a business card for the authenticated user.

    The user_id is assigned by the backend.
    Any user_id supplied in card_data is overwritten.
    """

    user_id = _validate_user_id(user_id)

    if not isinstance(card_data, dict):
        raise ValueError("Card data must be a dictionary")

    # Copy input to avoid modifying the caller's object.
    data = dict(card_data)

    # Never trust a user_id supplied by the frontend.
    data["user_id"] = user_id

    # ========================================================
    # CARD RETENTION
    # ========================================================

    retention_days = _get_retention_days(user_id)

    if retention_days is not None:
        expires_at = (
            datetime.now(timezone.utc)
            + timedelta(days=retention_days)
        )

        data["expires_at"] = expires_at.isoformat()

    else:
        data["expires_at"] = None

    # ========================================================
    # QR CODE NORMALIZATION
    # ========================================================

    qr_codes = _normalize_qr_codes(
        data.get("qr_codes")
    )

    data["qr_codes"] = qr_codes

    if qr_codes and not data.get("qr_raw"):
        data["qr_raw"] = qr_codes[0]

    # ========================================================
    # DEBUG LOG
    # ========================================================

    print("SAVE CARD - USER ID:", user_id)
    print("SAVE CARD - QR COUNT:", len(qr_codes))

    # ========================================================
    # INSERT INTO SUPABASE
    # ========================================================

    response = (
        supabase_admin
        .table(TABLE_NAME)
        .insert(data)
        .execute()
    )

    if not response.data:
        raise RuntimeError("Failed to save business card")

    saved_card = response.data[0]

    # ========================================================
    # VERIFY OWNERSHIP OF INSERTED RECORD
    # ========================================================

    if str(saved_card.get("user_id")) != user_id:
        raise RuntimeError(
            "Saved business card ownership verification failed"
        )

    print("SAVED CARD ID:", saved_card.get("id"))
    print("SAVED CARD USER ID:", saved_card.get("user_id"))

    return saved_card


# ============================================================
# DELETE EXPIRED BUSINESS CARDS
# ============================================================

def delete_expired_cards(user_id: str) -> int:
    """
    Delete expired cards belonging only to the specified user.

    Cards belonging to other users are never affected.
    """

    user_id = _validate_user_id(user_id)

    now = datetime.now(timezone.utc).isoformat()

    response = (
        supabase_admin
        .table(TABLE_NAME)
        .delete()
        .eq("user_id", user_id)
        .not_.is_("expires_at", "null")
        .lte("expires_at", now)
        .execute()
    )

    deleted_count = len(response.data or [])

    if deleted_count:
        print(
            "EXPIRED CARDS DELETED:",
            deleted_count,
            "USER ID:",
            user_id,
        )

    return deleted_count


# ============================================================
# GET USER'S BUSINESS CARDS
# ============================================================

def get_all_cards(user_id: str) -> list[dict]:
    """
    Fetch only active business cards belonging to one user.

    Expired cards are removed before fetching.
    """

    user_id = _validate_user_id(user_id)

    # Remove expired cards belonging to this user.
    delete_expired_cards(user_id)

    # Fetch only this user's cards.
    response = (
        supabase_admin
        .table(TABLE_NAME)
        .select("*")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .execute()
    )

    return response.data or []


# ============================================================
# GET ONE BUSINESS CARD
# ============================================================

def get_card_by_id(
    card_id: str,
    user_id: str,
) -> dict | None:
    """
    Retrieve a card only when it belongs to the user.

    A card owned by another user returns None.
    """

    user_id = _validate_user_id(user_id)

    if not card_id or not str(card_id).strip():
        raise ValueError("A valid card ID is required")

    response = (
        supabase_admin
        .table(TABLE_NAME)
        .select("*")
        .eq("id", str(card_id))
        .eq("user_id", user_id)
        .limit(1)
        .execute()
    )

    if not response.data:
        return None

    return response.data[0]


# ============================================================
# UPDATE BUSINESS CARD
# ============================================================

def update_card(
    card_id: str,
    user_id: str,
    card_data: dict,
) -> dict | None:
    """
    Update a card only if it belongs to the authenticated user.

    Ownership fields cannot be changed through this function.
    """

    user_id = _validate_user_id(user_id)

    if not card_id or not str(card_id).strip():
        raise ValueError("A valid card ID is required")

    if not isinstance(card_data, dict):
        raise ValueError("Card data must be a dictionary")

    data = dict(card_data)

    # Prevent ownership manipulation.
    data.pop("id", None)
    data.pop("user_id", None)
    data.pop("created_at", None)

    if "qr_codes" in data:
        qr_codes = _normalize_qr_codes(data["qr_codes"])
        data["qr_codes"] = qr_codes

        if qr_codes and not data.get("qr_raw"):
            data["qr_raw"] = qr_codes[0]

    if not data:
        raise ValueError("No valid card fields provided for update")

    response = (
        supabase_admin
        .table(TABLE_NAME)
        .update(data)
        .eq("id", str(card_id))
        .eq("user_id", user_id)
        .execute()
    )

    if not response.data:
        return None

    return response.data[0]


# ============================================================
# DELETE USER'S BUSINESS CARD
# ============================================================

def delete_card(
    card_id: str,
    user_id: str,
) -> bool:
    """
    Delete a card only when both its ID and owner match.

    Another user's card cannot be deleted by changing card_id.
    """

    user_id = _validate_user_id(user_id)

    if not card_id or not str(card_id).strip():
        raise ValueError("A valid card ID is required")

    response = (
        supabase_admin
        .table(TABLE_NAME)
        .delete()
        .eq("id", str(card_id))
        .eq("user_id", user_id)
        .execute()
    )

    return bool(response.data)
