from urllib.parse import unquote, urlparse

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Depends,
)

from backend.core.auth import get_current_user
from backend.core.supabase import (
    CARD_LOGOS_BUCKET,
    create_logo_signed_url,
)

from backend.models.card import (
    CardCreate,
    UrlRequest,
)

from backend.services.card_service import (
    create_card,
    get_all_cards,
    delete_card,
)

from backend.services.scanner_service import process_scan
from backend.services.pdf_service import process_pdf

from backend.services.enrichment_service import (
    process_url,
    enrich_business_card,
)


router = APIRouter(
    prefix="/api/cards",
    tags=["Business Cards"],
)


# ============================================================
# COMPANY LOGO LINKS
# ============================================================

# The logo bucket is private. The database keeps the storage path;
# the browser needs a temporary signed link to display it.

def _with_logo_url(card: dict, user_id: str) -> dict:
    """Return the card with its logo path turned into a viewable link."""

    path = card.get("company_logo")

    if not path or path.startswith(("http://", "https://", "data:")):
        return card

    try:
        url = create_logo_signed_url(path, user_id, expires_in=3600)

    except Exception as e:
        print("LOGO LINK ERROR:", repr(e))
        url = None

    return {**card, "company_logo": url}


def _logo_storage_path(value: str, user_id: str) -> str:
    """Turn a signed link sent back by the browser into its storage path."""

    marker = f"/{CARD_LOGOS_BUCKET}/"
    url_path = unquote(urlparse(value).path)

    if marker in url_path:
        path = url_path.split(marker, 1)[1]

        if path.startswith(f"{user_id}/logos/") and ".." not in path:
            return path

    return value


# ============================================================
# SAFE WEBSITE ENRICHMENT
# ============================================================

async def _safe_enrich_card(card: dict) -> dict:
    """
    Enrich missing business-card information.

    If enrichment fails, return the original card.
    """

    try:
        enriched_card = await enrich_business_card(card)
        return enriched_card

    except Exception as e:
        print("ENRICHMENT ERROR:", repr(e))
        return card


# ============================================================
# SCAN BUSINESS CARD - FRONT + BACK
# JWT AUTHENTICATION REQUIRED
# ============================================================

@router.post("/scan")
async def scan_card(
    front_file: UploadFile = File(...),
    back_file: UploadFile | None = File(None),
    current_user: dict = Depends(get_current_user),
):
    """
    Scan a business card using front and optional back images.

    The authenticated user's ID is passed to scanner_service
    for user-specific company logo storage.
    """

    try:
        user_id = str(current_user["id"])

        print("SCANNING CARD - USER ID:", user_id)

        # Read front image
        front_bytes = await front_file.read()

        if not front_bytes:
            raise HTTPException(
                status_code=400,
                detail="Front-side image is empty",
            )

        front_mime_type = (
            front_file.content_type or "image/jpeg"
        )

        # Read optional back image
        back_bytes = None
        back_mime_type = "image/jpeg"

        if back_file is not None:
            temp_back_bytes = await back_file.read()

            if temp_back_bytes:
                back_bytes = temp_back_bytes
                back_mime_type = (
                    back_file.content_type or "image/jpeg"
                )

        # Process both sides and pass authenticated user ID
        card = process_scan(
            front_bytes=front_bytes,
            back_bytes=back_bytes,
            front_mime_type=front_mime_type,
            back_mime_type=back_mime_type,
            user_id=user_id,
        )

        # Enrich card information
        card = await _safe_enrich_card(card)

        print(
            "COMPANY LOGO:",
            bool(card.get("company_logo")),
        )

        return {
            "success": True,
            "message": "Business card processed successfully",
            "card": _with_logo_url(card, user_id),
        }

    except HTTPException:
        raise

    except RuntimeError as e:
        print("SCAN ERROR:", repr(e))

        error_message = str(e)

        if "Gemini API quota exceeded" in error_message:
            raise HTTPException(
                status_code=503,
                detail=error_message,
            ) from e

        raise HTTPException(
            status_code=500,
            detail=error_message,
        ) from e

    except Exception as e:
        print("SCAN ERROR:", repr(e))

        raise HTTPException(
            status_code=500,
            detail=str(e),
        ) from e


# ============================================================
# PDF BUSINESS CARD SCAN - MULTIPLE PDFs
# JWT AUTHENTICATION REQUIRED
# ============================================================

@router.post("/pdf")
async def process_card_pdf(
    files: list[UploadFile] = File(...),
    current_user: dict = Depends(get_current_user),
):
    """
    Process one or multiple business-card PDFs.

    Page 1 -> Front
    Page 2 -> Back

    Each PDF is processed independently.

    Company logos are stored under the authenticated user's
    storage folder.
    """

    try:
        user_id = str(current_user["id"])

        print("PDF SCAN - USER ID:", user_id)

        if not files:
            raise HTTPException(
                status_code=400,
                detail="Please upload at least one PDF file",
            )

        extracted_cards: list[dict] = []

        for index, file in enumerate(files):
            print("\n" + "=" * 60)
            print(f"PROCESSING PDF {index + 1}/{len(files)}")
            print(f"PDF NAME: {file.filename}")
            print("=" * 60)

            # Validate file type
            filename = (file.filename or "").lower()
            content_type = (file.content_type or "").lower()

            if (
                content_type != "application/pdf"
                and not filename.endswith(".pdf")
            ):
                print(f"Skipping invalid file: {file.filename}")
                continue

            # Read PDF
            file_bytes = await file.read()

            if not file_bytes:
                print(f"Skipping empty PDF: {file.filename}")
                continue

            # Convert PDF into images
            try:
                pdf_data = process_pdf(
                    file_bytes=file_bytes,
                )

            except Exception as e:
                print(
                    f"PDF PROCESSING ERROR [{file.filename}]:",
                    repr(e),
                )
                continue

            # Extract front and back pages
            front_bytes = pdf_data.get("front_bytes")
            back_bytes = pdf_data.get("back_bytes")

            front_mime_type = pdf_data.get(
                "front_mime_type",
                "image/jpeg",
            )

            back_mime_type = pdf_data.get(
                "back_mime_type",
                "image/jpeg",
            )

            if not front_bytes:
                print(
                    f"No front page extracted from: {file.filename}"
                )
                continue

            # Scan card and pass authenticated user ID
            try:
                card = process_scan(
                    front_bytes=front_bytes,
                    back_bytes=back_bytes,
                    front_mime_type=front_mime_type,
                    back_mime_type=back_mime_type,
                    user_id=user_id,
                )

            except Exception as e:
                print(
                    f"CARD SCAN ERROR [{file.filename}]:",
                    repr(e),
                )
                continue

            # Enrich card
            card = await _safe_enrich_card(card)

            # Add PDF information
            card["source_type"] = "pdf"
            card["original_file_url"] = None
            card["_pdf_filename"] = file.filename

            extracted_cards.append(card)

            print(f"PDF {index + 1} processed successfully")
            print("QR CODES:", card.get("qr_codes", []))
            print(
                "QR COUNT:",
                len(card.get("qr_codes", [])),
            )
            print(
                "COMPANY LOGO:",
                bool(card.get("company_logo")),
            )

        if not extracted_cards:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Could not extract any business cards "
                    "from the uploaded PDFs"
                ),
            )

        extracted_cards = [
            _with_logo_url(card, user_id)
            for card in extracted_cards
        ]

        print("\n" + "=" * 60)
        print("TOTAL PDFS RECEIVED:", len(files))
        print("TOTAL CARDS EXTRACTED:", len(extracted_cards))
        print("=" * 60)

        return {
            "success": True,
            "message": (
                f"{len(extracted_cards)} business card"
                f"{'s' if len(extracted_cards) != 1 else ''} "
                "processed successfully"
            ),
            "cards": extracted_cards,
            "card": extracted_cards[0],
            "count": len(extracted_cards),
        }

    except HTTPException:
        raise

    except RuntimeError as e:
        print("PDF SCAN ERROR:", repr(e))

        error_message = str(e)

        if "Gemini API quota exceeded" in error_message:
            raise HTTPException(
                status_code=503,
                detail=error_message,
            ) from e

        raise HTTPException(
            status_code=500,
            detail=error_message,
        ) from e

    except Exception as e:
        print("PDF SCAN ERROR:", repr(e))

        raise HTTPException(
            status_code=500,
            detail=str(e),
        ) from e


# ============================================================
# PROCESS BUSINESS CARD FROM URL
# JWT AUTHENTICATION REQUIRED
# ============================================================

@router.post("/url")
async def process_card_url(
    request: UrlRequest,
    current_user: dict = Depends(get_current_user),
):
    """
    Process a company website URL and enrich
    available company information.
    """

    try:
        card = process_url(request.url)

        # Keep website URL available for enrichment
        card["website_url"] = request.url

        # Enrich card information
        card = await _safe_enrich_card(card)

        return {
            "success": True,
            "message": "URL processed successfully",
            "card": card,
        }

    except HTTPException:
        raise

    except Exception as e:
        print("URL ERROR:", repr(e))

        raise HTTPException(
            status_code=500,
            detail=str(e),
        ) from e


# ============================================================
# SAVE BUSINESS CARD
# JWT AUTHENTICATION REQUIRED
# ============================================================

@router.post("")
async def save_business_card(
    card: CardCreate,
    current_user: dict = Depends(get_current_user),
):
    """
    Save a business card for the authenticated user.

    user_id is always taken from the verified JWT.
    It is never accepted from the frontend request.
    """

    try:
        print("SAVE CARD - USER ID:", current_user["id"])
        print("SAVE CARD - QR CODES:", card.qr_codes)
        print("SAVE CARD - QR COUNT:", len(card.qr_codes or []))
        print("SAVE CARD - QR RAW:", card.qr_raw)

        card_data = card.model_dump(exclude_none=True)

        user_id = str(current_user["id"])

        # Store the permanent path, not the temporary link.
        if card_data.get("company_logo"):
            card_data["company_logo"] = _logo_storage_path(
                card_data["company_logo"], user_id
            )

        # QR backward compatibility
        qr_codes = card_data.get("qr_codes")
        qr_raw = card_data.get("qr_raw")

        if qr_codes:
            card_data["qr_codes"] = [
                qr.strip()
                for qr in qr_codes
                if isinstance(qr, str) and qr.strip()
            ]

            if card_data["qr_codes"] and not qr_raw:
                card_data["qr_raw"] = card_data["qr_codes"][0]

        saved_card = create_card(
            card_data,
            str(current_user["id"]),
        )

        print("SAVED CARD ID:", saved_card.get("id"))
        print("SAVED CARD USER ID:", saved_card.get("user_id"))
        print("SAVED QR CODES:", saved_card.get("qr_codes"))

        return {
            "success": True,
            "message": "Business card saved successfully",
            "card": _with_logo_url(saved_card, user_id),
        }

    except Exception as e:
        print("SAVE CARD ERROR:", repr(e))

        raise HTTPException(
            status_code=500,
            detail="Failed to save business card",
        ) from e


# ============================================================
# GET ALL CARDS FOR AUTHENTICATED USER
# JWT AUTHENTICATION REQUIRED
# ============================================================

@router.get("")
async def get_business_cards(
    current_user: dict = Depends(get_current_user),
):
    """
    Return only business cards belonging to
    the authenticated user.
    """

    try:
        user_id = str(current_user["id"])

        cards = [
            _with_logo_url(card, user_id)
            for card in get_all_cards(user_id)
        ]

        return {
            "success": True,
            "message": "Business cards fetched successfully",
            "data": cards,
        }

    except Exception as e:
        print("GET CARDS ERROR:", repr(e))

        raise HTTPException(
            status_code=500,
            detail="Failed to fetch business cards",
        ) from e


# ============================================================
# DELETE BUSINESS CARD
# JWT AUTHENTICATION REQUIRED
# ============================================================

@router.delete("/{card_id}")
async def remove_business_card(
    card_id: str,
    current_user: dict = Depends(get_current_user),
):
    """
    Delete a card only if it belongs to
    the authenticated user.
    """

    try:
        user_id = str(current_user["id"])

        deleted = delete_card(
            card_id,
            user_id,
        )

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Business card not found",
            )

        return {
            "success": True,
            "message": "Business card deleted successfully",
            "data": None,
        }

    except HTTPException:
        raise

    except Exception as e:
        print("DELETE CARD ERROR:", repr(e))

        raise HTTPException(
            status_code=500,
            detail="Failed to delete business card",
        ) from e