from fastapi import APIRouter

import schemas
from services.seed import BANKING_TOPICS_SEED, GOVT_SCHEMES_SEED

router = APIRouter(prefix="/api/schemes", tags=["Banking & Schemes"])


@router.get("")
def get_banking_and_schemes():
    return {
        "banking_topics": BANKING_TOPICS_SEED,
        "schemes": GOVT_SCHEMES_SEED,
        "verification_notice": (
            "Scheme summaries are compiled for financial education from official Indian government portals. "
            "Always verify current benefits, dates, and final eligibility on the official .gov.in website or your bank/CSC."
        ),
    }


@router.post("/schemebridge")
def run_schemebridge(payload: schemas.SchemeBridgePayload):
    matched = []
    for s in GOVT_SCHEMES_SEED:
        if payload.occupation not in s["target_occupations"]:
            continue
        if s["requires_land"] and not payload.owns_or_cultivates_land:
            continue
        matched.append(
            {
                "id": s["id"],
                "name": s["name"],
                "name_kn": s["name_kn"],
                "category": s["category"],
                "purpose": s["purpose"],
                "benefits": s["benefits"],
                "official_url": s["official_url"],
                "match_note": (
                    f"Potentially relevant in {payload.state} for {payload.occupation} "
                    f"({payload.farming_category})."
                ),
            }
        )

    return {
        "profile_checked": payload.model_dump(),
        "matched_schemes": matched,
        "preliminary_disclaimer": (
            "Preliminary Educational Result Only: SchemeBridge gives an initial indication based on your answers. "
            "Final eligibility, subsidy amounts, and rules MUST be verified through the official scheme portal (.gov.in), "
            "your bank branch, or an authorised Common Service Centre (CSC)."
        ),
    }
