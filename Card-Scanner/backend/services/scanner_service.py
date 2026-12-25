
from typing import Any, Optional

from backend.services.image_processing_service import (
    detect_qr_codes,
    crop_card,
    crop_normalized_region,
    categorize_qr,
)

from backend.services.vlm_service import (
    extract_business_card,
)

from backend.core.supabase import (
    upload_company_logo,
)


# ============================================================
# QR CODE HELPERS
# ============================================================

def _normalize_qr_value(value: Any) -> Optional[str]:
    if value is None:
        return None

    if not isinstance(value, str):
        value = str(value)

    value = value.strip()

    return value or None


def _append_unique_qr(
    qr_list: list[str],
    value: Any,
) -> None:
    normalized = _normalize_qr_value(value)

    if normalized and normalized not in qr_list:
        qr_list.append(normalized)


def _extract_qr_values(qr_data: Any) -> list[str]:
    results: list[str] = []

    if not qr_data:
        return results

    if isinstance(qr_data, str):
        _append_unique_qr(results, qr_data)
        return results

    if isinstance(qr_data, (list, tuple)):
        for item in qr_data:
            if isinstance(item, str):
                _append_unique_qr(results, item)

            elif isinstance(item, dict):
                possible_values = [
                    item.get("data"),
                    item.get("raw"),
                    item.get("url"),
                    item.get("content"),
                ]

                for value in possible_values:
                    if value:
                        _append_unique_qr(results, value)
                        break

        return results

    if isinstance(qr_data, dict):
        possible_values = [
            qr_data.get("data"),
            qr_data.get("raw"),
            qr_data.get("url"),
            qr_data.get("content"),
        ]

        for value in possible_values:
            if value:
                _append_unique_qr(results, value)
                break

    return results


# ============================================================
# SAFE IMAGE EXTRACTION
# ============================================================

def _safe_extract(
    image_bytes: bytes,
    mime_type: str,
) -> dict[str, Any]:

    if not image_bytes:
        return {}

    # ========================================================
    # 1. CROP CARD
    # ========================================================

    try:
        card_bytes = crop_card(
            file_bytes=image_bytes
        )

        if not card_bytes:
            card_bytes = image_bytes

    except Exception as exc:
        print(
            "Card crop failed, using original image:",
            repr(exc),
        )
        card_bytes = image_bytes

    # ========================================================
    # 2. LOCAL QR DETECTION
    # ========================================================

    all_raw_qrs: list[str] = []

    # Detect QR codes in cropped card.

    try:
        cropped_qrs = detect_qr_codes(card_bytes)

        for value in _extract_qr_values(cropped_qrs):
            _append_unique_qr(all_raw_qrs, value)

    except Exception as exc:
        print(
            "QR detection on cropped image failed:",
            repr(exc),
        )

    # Detect QR codes in original image.

    try:
        original_qrs = detect_qr_codes(image_bytes)

        for value in _extract_qr_values(original_qrs):
            _append_unique_qr(all_raw_qrs, value)

    except Exception as exc:
        print(
            "QR detection on original image failed:",
            repr(exc),
        )

    print(
        "QR CODES DETECTED BY IMAGE SCANNER:",
        all_raw_qrs,
    )

    print(
        "IMAGE QR COUNT:",
        len(all_raw_qrs),
    )

    # ========================================================
    # 3. GEMINI VLM EXTRACTION
    # ========================================================

    extracted: dict[str, Any] = {}

    try:
        gemini_result = extract_business_card(
            file_bytes=card_bytes,
            mime_type=mime_type or "image/jpeg",
        )

        if isinstance(gemini_result, dict):
            extracted = gemini_result
        else:
            print(
                "Gemini returned an unexpected response type:",
                type(gemini_result).__name__,
            )

    except Exception as exc:
        # IMPORTANT:
        # Gemini failure must not stop local QR extraction.

        print(
            "Gemini VLM unavailable. "
            "Continuing with local QR detection:",
            repr(exc),
        )

        extracted = {}

    # ========================================================
    # 4. LOGO CROPPING
    # ========================================================

    logo_bytes = None

    logo_bbox = extracted.get("logo_bbox")

    if logo_bbox:
        try:
            logo_bytes = crop_normalized_region(
                file_bytes=card_bytes,
                bbox=logo_bbox,
            )

        except Exception as exc:
            print(
                "Logo crop failed:",
                repr(exc),
            )

    extracted["_company_logo_bytes"] = logo_bytes

    # ========================================================
    # 5. GEMINI QR EXTRACTION
    # ========================================================

    for field in ("qr_content", "qr_codes"):
        gemini_values = _extract_qr_values(
            extracted.get(field)
        )

        for value in gemini_values:
            _append_unique_qr(all_raw_qrs, value)

    gemini_qr_details = extracted.get("qr_details")

    if isinstance(gemini_qr_details, list):
        for detail in gemini_qr_details:
            if not isinstance(detail, dict):
                continue

            for value in (
                detail.get("raw"),
                detail.get("url"),
            ):
                if value:
                    _append_unique_qr(all_raw_qrs, value)
                    break

    # ========================================================
    # 6. CATEGORIZE EVERY QR
    # ========================================================

    qr_details: list[dict[str, Any]] = []

    for qr in all_raw_qrs:
        try:
            detail = categorize_qr(qr)

            if isinstance(detail, dict):
                # Ensure the original QR value is preserved.
                detail.setdefault("raw", qr)
                qr_details.append(detail)
            else:
                qr_details.append({
                    "raw": qr,
                    "type": "other",
                    "label": "QR Code",
                    "url": qr,
                })

        except Exception as exc:
            print(
                "QR categorization failed:",
                qr,
                repr(exc),
            )

            qr_details.append({
                "raw": qr,
                "type": "other",
                "label": "QR Code",
                "url": qr,
            })

    # ========================================================
    # 7. STORE FINAL QR DATA
    # ========================================================

    extracted["qr_raw"] = (
        qr_details[0].get("raw")
        if qr_details
        else None
    )

    extracted["qr_codes"] = [
        detail.get("raw")
        for detail in qr_details
        if detail.get("raw")
    ]

    extracted["qr_details"] = qr_details

    # Remove temporary/legacy field.

    extracted.pop("qr_content", None)

    print(
        "FINAL QR CODES FROM IMAGE + GEMINI:",
        extracted["qr_codes"],
    )

    print(
        "FINAL QR COUNT:",
        len(extracted["qr_codes"]),
    )

    return extracted


# ============================================================
# MERGE FRONT + BACK
# ============================================================

def _merge_card_data(
    front_data: dict[str, Any],
    back_data: dict[str, Any],
) -> dict[str, Any]:

    fields = [
        "owner_name",
        "designation",
        "company_name",
        "address",
        "email",
        "phone",
        "gst_number",
        "website_url",
        "instagram_url",
        "facebook_url",
        "linkedin_url",
    ]

    merged: dict[str, Any] = {}

    # ========================================================
    # NORMAL FIELDS
    # ========================================================

    for field in fields:
        front_value = front_data.get(field)
        back_value = back_data.get(field)

        if front_value not in (None, ""):
            merged[field] = front_value

        elif back_value not in (None, ""):
            merged[field] = back_value

        else:
            merged[field] = None

    # ========================================================
    # QR CODES FROM FRONT + BACK
    # ========================================================

    qr_codes: list[str] = []

    for value in _extract_qr_values(
        front_data.get("qr_codes", [])
    ):
        _append_unique_qr(qr_codes, value)

    for value in _extract_qr_values(
        back_data.get("qr_codes", [])
    ):
        _append_unique_qr(qr_codes, value)

    # ========================================================
    # QR DETAILS FROM FRONT + BACK
    # ========================================================

    merged_qr_details: list[dict[str, Any]] = []

    for source_data in (front_data, back_data):
        source_details = source_data.get("qr_details", [])

        if not isinstance(source_details, list):
            continue

        for detail in source_details:
            if not isinstance(detail, dict):
                continue

            raw = _normalize_qr_value(
                detail.get("raw")
            )

            if not raw:
                continue

            if any(
                item.get("raw") == raw
                for item in merged_qr_details
            ):
                continue

            merged_qr_details.append(detail)

    # ========================================================
    # ENSURE EVERY QR HAS DETAILS
    # ========================================================

    detail_raw_values = {
        detail.get("raw")
        for detail in merged_qr_details
        if detail.get("raw")
    }

    for qr in qr_codes:
        if qr in detail_raw_values:
            continue

        try:
            detail = categorize_qr(qr)

            if not isinstance(detail, dict):
                raise ValueError("Invalid QR categorization result")

            detail.setdefault("raw", qr)

        except Exception as exc:
            print(
                "QR categorization during merge failed:",
                qr,
                repr(exc),
            )

            detail = {
                "raw": qr,
                "type": "other",
                "label": "QR Code",
                "url": qr,
            }

        merged_qr_details.append(detail)

    # Include any additional QR values from details.

    for detail in merged_qr_details:
        _append_unique_qr(
            qr_codes,
            detail.get("raw"),
        )

    merged["qr_codes"] = qr_codes
    merged["qr_details"] = merged_qr_details

    merged["qr_raw"] = (
        qr_codes[0]
        if qr_codes
        else None
    )

    print("MERGED QR CODES:", merged["qr_codes"])
    print("MERGED QR COUNT:", len(merged["qr_codes"]))
    print("MERGED QR DETAILS:", merged["qr_details"])

    # ========================================================
    # COMPANY LOGO
    # ========================================================

    front_logo_bytes = front_data.get(
        "_company_logo_bytes"
    )

    back_logo_bytes = back_data.get(
        "_company_logo_bytes"
    )

    if front_logo_bytes:
        merged["_company_logo_bytes"] = front_logo_bytes

    elif back_logo_bytes:
        merged["_company_logo_bytes"] = back_logo_bytes

    else:
        merged["_company_logo_bytes"] = None

    return merged


# ============================================================
# MAIN SCAN FUNCTION
# ============================================================

def process_scan(
    front_bytes: bytes,
    back_bytes: Optional[bytes] = None,
    front_mime_type: str = "image/jpeg",
    back_mime_type: str = "image/jpeg",
    user_id: Optional[str] = None,
) -> dict[str, Any]:

    if not front_bytes:
        raise ValueError(
            "Front-side business card image is required"
        )

    # ========================================================
    # FRONT SIDE
    # ========================================================

    front_data = _safe_extract(
        image_bytes=front_bytes,
        mime_type=front_mime_type,
    )

    # ========================================================
    # BACK SIDE
    # ========================================================

    back_data: dict[str, Any] = {}

    if back_bytes:
        back_data = _safe_extract(
            image_bytes=back_bytes,
            mime_type=back_mime_type,
        )

    # ========================================================
    # MERGE FRONT + BACK
    # ========================================================

    merged_data = _merge_card_data(
        front_data=front_data,
        back_data=back_data,
    )

    # ========================================================
    # GET CROPPED LOGO BYTES
    # ========================================================

    logo_bytes = merged_data.pop(
        "_company_logo_bytes",
        None,
    )

    # ========================================================
    # UPLOAD LOGO TO SUPABASE STORAGE
    # ========================================================

    company_logo_url: str | None = None

    if logo_bytes:

        if not user_id:
            # Do not upload an ownerless logo.
            print(
                "Company logo upload skipped: "
                "authenticated user_id was not provided."
            )

        else:
            try:
                company_logo_url = upload_company_logo(
                    logo_bytes=logo_bytes,
                    user_id=str(user_id),
                )

            except Exception as exc:
                print(
                    "Company logo upload failed:",
                    repr(exc),
                )

                company_logo_url = None

    else:
        print("No logo available for upload")

    # ========================================================
    # FINAL RESPONSE
    # ========================================================

    return {
        **merged_data,
        "company_logo": company_logo_url,
        "front_image_url": None,
        "back_image_url": None,
        "source_type": "scan",
        "original_file_url": None,
    }
