from fastapi import APIRouter

import schemas
from ai.assistant import ask_voice_saathi

router = APIRouter(prefix="/api/assistant", tags=["Voice Saathi"])


@router.post("/ask")
async def ask_assistant(payload: schemas.VoiceSaathiPayload):
    return await ask_voice_saathi(
        question=payload.question,
        language_code=payload.language_code,
        learning_level=payload.learning_level,
        explanation_mode=payload.explanation_mode,
    )
