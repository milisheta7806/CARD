
from datetime import datetime, timedelta, timezone
from hashlib import pbkdf2_hmac
from base64 import b64encode, b64decode
from hmac import compare_digest
from secrets import token_bytes
import re

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field

from backend.core.supabase import supabase_admin
from backend.core.auth import (
    create_access_token,
    get_current_user,
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


# ============================================================
# PASSWORD SECURITY
# ============================================================

HASH_ITERATIONS = 310000


def hash_password(password: str) -> str:
    salt = token_bytes(16)

    password_hash = pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        HASH_ITERATIONS,
    )

    return (
        f"pbkdf2_sha256$"
        f"{HASH_ITERATIONS}$"
        f"{b64encode(salt).decode()}$"
        f"{b64encode(password_hash).decode()}"
    )


def verify_password(
    password: str,
    stored_password: str,
) -> bool:

    if stored_password.startswith("pbkdf2_sha256$"):
        try:
            algorithm, iterations, salt, expected_hash = (
                stored_password.split("$")
            )

            if algorithm != "pbkdf2_sha256":
                return False

            iteration_count = int(iterations)

            if iteration_count <= 0:
                return False

            calculated_hash = pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                b64decode(salt, validate=True),
                iteration_count,
            )

            return compare_digest(
                calculated_hash,
                b64decode(expected_hash, validate=True),
            )

        except (ValueError, TypeError):
            return False

    # Legacy plaintext password compatibility.
    # A successful login upgrades the password to a hash.
    return compare_digest(password, stored_password)


# ============================================================
# REQUEST MODELS
# ============================================================

class SignupRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=128)


class RetentionRequest(BaseModel):
    retention_days: int | None = None


# ============================================================
# COMMON HELPERS
# ============================================================

def validate_email(email: str) -> str:
    email = email.strip().lower()

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email,
    ):
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid email address.",
        )

    return email


def get_user_by_email(email: str):
    # "_" and "%" are wildcards in ILIKE, so escape them to match
    # this exact address only (case-insensitively).
    pattern = (
        email.replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )

    response = (
        supabase_admin
        .table("login")
        .select("id, full_name, email, password")
        .ilike("email", pattern)
        .limit(1)
        .execute()
    )

    return response.data[0] if response.data else None


def get_user_by_id(user_id: str):
    response = (
        supabase_admin
        .table("login")
        .select("id, full_name, email, card_retention_days")
        .eq("id", user_id)
        .limit(1)
        .execute()
    )

    return response.data[0] if response.data else None


def parse_created_at(value: str | datetime) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    else:
        parsed = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)

    return parsed


# ============================================================
# SIGNUP
# ============================================================

@router.post("/signup")
def signup(data: SignupRequest):

    try:
        full_name = data.full_name.strip()
        email = validate_email(data.email)

        if len(full_name) < 2:
            raise HTTPException(
                status_code=400,
                detail="Please enter a valid full name.",
            )

        existing_user = get_user_by_email(email)

        if existing_user:
            raise HTTPException(
                status_code=409,
                detail="Account already exists with this email.",
            )

        hashed_password = hash_password(data.password)

        response = (
            supabase_admin
            .table("login")
            .insert({
                "full_name": full_name,
                "email": email,
                "password": hashed_password,
            })
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=500,
                detail="Unable to create account.",
            )

        user = response.data[0]

        return {
            "success": True,
            "message": "Account created successfully.",
            "user": {
                "id": user["id"],
                "full_name": user["full_name"],
                "email": user["email"],
            },
            # Sign the new user in straight away.
            "access_token": create_access_token(str(user["id"])),
            "token_type": "bearer",
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("SIGNUP ERROR:", repr(exc))

        raise HTTPException(
            status_code=500,
            detail="Unable to create account. Please try again.",
        )


# ============================================================
# LOGIN
# ============================================================

@router.post("/login")
def login(data: LoginRequest):

    try:
        email = validate_email(data.email)

        user = get_user_by_email(email)

        if not user:
            raise HTTPException(
                status_code=401,
                detail="Incorrect email or password.",
            )

        stored_password = user.get("password") or ""

        if not verify_password(
            data.password,
            stored_password,
        ):
            raise HTTPException(
                status_code=401,
                detail="Incorrect email or password.",
            )

        # Upgrade legacy plaintext passwords after successful login.
        if not stored_password.startswith("pbkdf2_sha256$"):

            supabase_admin.table("login").update({
                "password": hash_password(data.password),
            }).eq(
                "id",
                user["id"],
            ).execute()

        access_token = create_access_token(
            str(user["id"])
        )

        return {
            "success": True,
            "message": "Login successful.",
            "user": {
                "id": user["id"],
                "email": user["email"],
                "full_name": user["full_name"],
            },
            "access_token": access_token,
            "token_type": "bearer",
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("LOGIN ERROR:", repr(exc))

        raise HTTPException(
            status_code=500,
            detail="Unable to login. Please try again.",
        )


# ============================================================
# CURRENT USER (used by the app to verify the saved session)
# ============================================================

@router.get("/me")
def me(
    current_user: dict = Depends(get_current_user),
):
    return {
        "success": True,
        "user": {
            "id": current_user["id"],
            "email": current_user["email"],
            "full_name": current_user["full_name"],
        },
    }


# ============================================================
# LOGOUT
# ============================================================

@router.post("/logout")
def logout(
    current_user: dict = Depends(get_current_user),
):
    # The frontend must clear its stored JWT token.
    # This endpoint does not delete the account or revoke
    # an already-issued JWT on the server.

    return {
        "success": True,
        "message": "Logout successful.",
        "user_id": str(current_user["id"]),
    }


# ============================================================
# GET CARD RETENTION
# ============================================================

@router.get("/retention")
def get_retention(
    current_user: dict = Depends(get_current_user),
):

    try:
        user = get_user_by_id(
            str(current_user["id"])
        )

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found.",
            )

        return {
            "success": True,
            "retention_days": user.get(
                "card_retention_days"
            ),
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("GET RETENTION ERROR:", repr(exc))

        raise HTTPException(
            status_code=500,
            detail="Unable to get retention settings.",
        )


# ============================================================
# UPDATE CARD RETENTION
# ============================================================

@router.put("/retention")
def update_retention(
    data: RetentionRequest,
    current_user: dict = Depends(get_current_user),
):

    try:
        retention_days = data.retention_days

        if retention_days not in (1, 7, 30, None):
            raise HTTPException(
                status_code=400,
                detail="Retention must be 1, 7, 30 days or Never.",
            )

        user_id = str(current_user["id"])

        # Update only the authenticated user's preference.
        user_response = (
            supabase_admin
            .table("login")
            .update({
                "card_retention_days": retention_days,
            })
            .eq("id", user_id)
            .execute()
        )

        if not user_response.data:
            raise HTTPException(
                status_code=404,
                detail="User not found.",
            )

        # Fetch only this user's cards.
        cards_response = (
            supabase_admin
            .table("business_cards")
            .select("id, created_at")
            .eq("user_id", user_id)
            .execute()
        )

        now = datetime.now(timezone.utc)

        for card in cards_response.data or []:

            if retention_days is None:
                expires_at = None

            else:
                created_at = card.get("created_at")

                if not created_at:
                    continue

                created_datetime = parse_created_at(
                    created_at
                )

                expires_at = (
                    created_datetime
                    + timedelta(days=retention_days)
                ).isoformat()

            (
                supabase_admin
                .table("business_cards")
                .update({
                    "expires_at": expires_at,
                })
                .eq("id", card["id"])
                .eq("user_id", user_id)
                .execute()
            )

        # Delete expired cards belonging only to this user.
        if retention_days is not None:

            (
                supabase_admin
                .table("business_cards")
                .delete()
                .eq("user_id", user_id)
                .lte(
                    "expires_at",
                    now.isoformat(),
                )
                .execute()
            )

        return {
            "success": True,
            "message": "Card retention setting updated successfully.",
            "retention_days": retention_days,
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("UPDATE RETENTION ERROR:", repr(exc))

        raise HTTPException(
            status_code=500,
            detail="Unable to update retention settings.",
        )
