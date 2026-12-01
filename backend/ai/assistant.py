from __future__ import annotations

import os
import re
from typing import Any, Dict, List


KNOWLEDGE_TOPICS: List[Dict[str, Any]] = [
    {
        "keywords": ["savings account", "bank account", "jan dhan", "pmjdy", "ಖಾತೆ", "ಉಳಿತಾಯ ಖಾತೆ", "बचत खाता"],
        "lesson_slug": "banking-savings-account",
        "en": {
            "answer": (
                "A savings account is a safe place in a bank or post office where your family can keep money, "
                "earn modest bank interest, and withdraw cash whenever needed using a passbook, ATM card, or UPI. "
                "Unlike keeping cash in a box at home, money in a bank is protected against theft or fire."
            ),
            "example": "For example, if you deposit ₹10,000 after harvest into a savings account, it stays safe and earns small interest until sowing season.",
            "follow_ups": [
                "How do I open a zero-balance Jan Dhan account?",
                "What documents do I need for a bank account?",
                "How does a bank passbook help me track money?",
            ],
        },
        "kn": {
            "answer": (
                "ಉಳಿತಾಯ ಖಾತೆ (Savings Account) ಎಂದರೆ ನಿಮ್ಮ ಕುಟುಂಬದ ಹಣವನ್ನು ಬ್ಯಾಂಕ್ ಅಥವಾ ಅಂಚೆ ಕಚೇರಿಯಲ್ಲಿ ಸುರಕ್ಷಿತವಾಗಿ ಇಡುವ ಸ್ಥಳವಾಗಿದೆ. "
                "ಇದರಲ್ಲಿ ಹಣ ಸುರಕ್ಷಿತವಾಗಿರುತ್ತದೆ, ಸ್ವಲ್ಪ ಬಡ್ಡಿ ಸಿಗುತ್ತದೆ, ಮತ್ತು ಅಗತ್ಯವಿದ್ದಾಗ ಪಾಸ್‌ಬುಕ್, ಎಟಿಎಂ ಅಥವಾ ಯುಪಿಐ ಮೂಲಕ ಹಣ ಪಡೆಯಬಹುದು."
            ),
            "example": "ಉದಾಹರಣೆಗೆ, ಸುಗ್ಗಿಯ ನಂತರ ₹10,000 ಹಣವನ್ನು ಮನೆಯಲ್ಲಿ ಇಡುವ ಬದಲು ಉಳಿತಾಯ ಖಾತೆಯಲ್ಲಿಟ್ಟರೆ ಅದು ಕಳ್ಳತನ ಅಥವಾ ಹಾನಿಯಿಂದ ಸುರಕ್ಷಿತವಾಗಿರುತ್ತದೆ.",
            "follow_ups": [
                "ಜನ ಧನ್ ಖಾತೆ ತೆರೆಯುವುದು ಹೇಗೆ?",
                "ಬ್ಯಾಂಕ್ ಖಾತೆಗೆ ಯಾವ ದಾಖಲೆಗಳು ಬೇಕು?",
            ],
        },
    },
    {
        "keywords": ["upi", "digital payment", "gpay", "phonepe", "paytm", "qr", "pin", "ಯುಪಿಐ", "ಡಿಜಿಟಲ್"],
        "lesson_slug": "digital-payments-upi",
        "en": {
            "answer": (
                "UPI (Unified Payments Interface) lets you send or receive money directly between bank accounts using a mobile phone, "
                "QR code, or phone number—even for ₹10 at a village shop. Remember one golden rule: you ONLY enter your UPI PIN when SENDING money, NEVER to receive money."
            ),
            "example": "When a buyer pays you ₹2,500 for vegetables via UPI, the money arrives automatically—you never need to enter your PIN or click a link to receive it.",
            "follow_ups": [
                "Why should I never enter my UPI PIN to receive money?",
                "What if I send money to the wrong UPI ID?",
            ],
        },
        "kn": {
            "answer": (
                "ಯುಪಿಐ (UPI) ಎಂದರೆ ನಿಮ್ಮ ಮೊಬೈಲ್ ಫೋನ್ ಬಳಸಿ ಒಂದು ಬ್ಯಾಂಕ್ ಖಾತೆಯಿಂದ ಇನ್ನೊಂದು ಖಾತೆಗೆ ತಕ್ಷಣ ಹಣ ಕಳುಹಿಸುವ ಅಥವಾ ಪಡೆಯುವ ವ್ಯವಸ್ಥೆ. "
                "ಮುಖ್ಯ ನಿಯಮ: ಹಣ ಕಳುಹಿಸುವಾಗ ಮಾತ್ರ UPI PIN ನಮೂದಿಸಬೇಕು. ಹಣ ಪಡೆಯಲು ಎಂದಿಗೂ PIN ಹಾಕಬಾರದು!"
            ),
            "example": "ಉದಾಹರಣೆಗೆ, ವ್ಯಾಪಾರಿಯೊಬ್ಬರು ತರಕಾರಿಗೆ ₹2,500 ಯುಪಿಐ ಮೂಲಕ ಕಳುಹಿಸಿದರೆ, ಹಣ ತಾನಾಗಿಯೇ ಖಾತೆಗೆ ಬರುತ್ತದೆ—ನೀವು PIN ಹಾಕುವ ಅಗತ್ಯವಿಲ್ಲ.",
            "follow_ups": [
                "ನಕಲಿ ಯುಪಿಐ ವಿನಂತಿಯನ್ನು ಗುರುತಿಸುವುದು ಹೇಗೆ?",
                "ಮೊಬೈಲ್ ಬ್ಯಾಂಕಿಂಗ್ ಸುರಕ್ಷತೆ ನಿಯಮಗಳು ಯಾವುವು?",
            ],
        },
    },
    {
        "keywords": ["kcc", "kisan credit", "crop loan", "ಕಿಸಾನ್", "ಕೆಸಿಸಿ", "ಬೆಳೆ ಸಾಲ", "किसान क्रेडिट"],
        "lesson_slug": "schemes-kcc-pmkisan",
        "en": {
            "answer": (
                "The Kisan Credit Card (KCC) is a government-supported bank credit facility for farmers to buy seeds, fertilisers, pesticides, "
                "and meet short-term crop or allied activity expenses at lower institutional interest rates than private moneylenders."
            ),
            "example": "Instead of borrowing ₹30,000 from a local lender at 24%–36% per year, an eligible farmer with a KCC can access seasonal bank credit at regulated bank rates and repay after harvest.",
            "follow_ups": [
                "What documents are usually needed for KCC?",
                "How is KCC different from an informal moneylender loan?",
            ],
        },
        "kn": {
            "answer": (
                "ಕಿಸಾನ್ ಕ್ರೆಡಿಟ್ ಕಾರ್ಡ್ (KCC) ರೈತರಿಗೆ ಬೀಜ, ಗೊಬ್ಬರ, ಕೀಟನಾಶಕ ಮತ್ತು ಕೃಷಿ ವೆಚ್ಚಗಳನ್ನು ಭರಿಸಲು ಬ್ಯಾಂಕ್ ಮೂಲಕ ಕಡಿಮೆ ಬಡ್ಡಿದರದಲ್ಲಿ ಸಾಲ ಪಡೆಯುವ ಯೋಜನೆಯಾಗಿದೆ."
            ),
            "example": "ಖಾಸಗಿ ಸಾಲಗಾರರಿಂದ ಹೆಚ್ಚು ಬಡ್ಡಿಗೆ ಸಾಲ ಪಡೆಯುವ ಬದಲು, ಅರ್ಹ ರೈತರು KCC ಮೂಲಕ ಕಡಿಮೆ ಬಡ್ಡಿದರದಲ್ಲಿ ಬೆಳೆ ಸಾಲ ಪಡೆದು ಸುಗ್ಗಿಯ ನಂತರ ಮರುಪಾವತಿ ಮಾಡಬಹುದು.",
            "follow_ups": [
                "KCC ಗೆ ಅರ್ಜಿ ಸಲ್ಲಿಸುವುದು ಹೇಗೆ?",
                "PM-KISAN ಯೋಜನೆ ಎಂದರೇನು?",
            ],
        },
    },
    {
        "keywords": ["emi", "interest", "loan", "repayment", "ಬಡ್ಡಿ", "ಸಾಲ", "ಇಎಂಐ", "ब्याज"],
        "lesson_slug": "loans-interest-emi",
        "en": {
            "answer": (
                "Loan interest is the extra cost paid to borrow money. An EMI (Equated Monthly Instalment) is a fixed monthly payment "
                "that includes both part of your borrowed amount (principal) and the interest. Lower interest rates and shorter loan periods reduce total interest paid."
            ),
            "example": "On a ₹50,000 loan at 10% annual interest for 12 months, the monthly EMI is about ₹4,396, and total interest is around ₹2,750. At 24% interest, total interest jumps to roughly ₹6,736!",
            "follow_ups": [
                "How do processing fees affect total loan cost?",
                "What happens if a loan EMI is delayed?",
            ],
        },
        "kn": {
            "answer": (
                "ಸಾಲದ ಬಡ್ಡಿ ಎಂದರೆ ಸಾಲ ಪಡೆದ ಹಣಕ್ಕೆ ಬ್ಯಾಂಕ್‌ಗೆ ನೀಡುವ ಹೆಚ್ಚುವರಿ ಶುಲ್ಕ. EMI (ಸಮಾನ ಮಾಸಿಕ ಕಂತು) ಎಂದರೆ ಪ್ರತಿ ತಿಂಗಳು ಕಟ್ಟುವ ನಿಗದಿತ ಹಣ, ಇದರಲ್ಲಿ ಅಸಲು ಮತ್ತು ಬಡ್ಡಿ ಎರಡೂ ಸೇರಿರುತ್ತವೆ."
            ),
            "example": "ಉದಾಹರಣೆಗೆ ₹50,000 ಸಾಲವನ್ನು ವಾರ್ಷಿಕ 10% ಬಡ್ಡಿಯಲ್ಲಿ 12 ತಿಂಗಳಿಗೆ ತೆಗೆದುಕೊಂಡರೆ ತಿಂಗಳ EMI ಸುಮಾರು ₹4,396 ಆಗುತ್ತದೆ. ಕಡಿಮೆ ಬಡ್ಡಿದರ ಎಂದರೆ ಕಡಿಮೆ ಒಟ್ಟು ವೆಚ್ಚ.",
            "follow_ups": [
                "LoanLens ನಲ್ಲಿ ಎರಡು ಸಾಲಗಳನ್ನು ಹೋಲಿಸುವುದು ಹೇಗೆ?",
                "ಕಂತು ತಡವಾದರೆ ಏನಾಗುತ್ತದೆ?",
            ],
        },
    },
    {
        "keywords": ["budget", "farming expense", "harvest", "seasonal", "ಬಜೆಟ್", "ಖರ್ಚು", "ಸುಗ್ಗಿ"],
        "lesson_slug": "agricultural-financial-planning",
        "en": {
            "answer": (
                "A farmer household budget separates farming costs (seeds, fertiliser, labour) from family expenses (food, school, health) "
                "and plans for the waiting months between sowing and harvest. When harvest money arrives, divide it into 3 buckets: next season's seeds, emergency savings, and monthly household living."
            ),
            "example": "If you receive ₹90,000 at harvest and wait 5 months for the next crop, keep ₹20,000 for next sowing and ₹10,000 for emergencies first, leaving ₹12,000/month for household needs.",
            "follow_ups": [
                "How can Smart Budget track my waiting-period cashflow?",
                "How much should I keep in an emergency fund?",
            ],
        },
        "kn": {
            "answer": (
                "ರೈತ ಕುಟುಂಬ ಬಜೆಟ್‌ನಲ್ಲಿ ಕೃಷಿ ವೆಚ್ಚ (ಬೀಜ, ಗೊಬ್ಬರ, ಕೂಲಿ) ಮತ್ತು ಮನೆ ವೆಚ್ಚ (ಆಹಾರ, ಶಿಕ್ಷಣ, ಆರೋಗ್ಯ) ಬೇರೆ ಬೇರೆಯಾಗಿ ಬರೆಯಬೇಕು. "
                "ಸುಗ್ಗಿಯ ಹಣ ಬಂದ ತಕ್ಷಣ ಮುಂದಿನ ಬೆಳೆಗೆ, ತುರ್ತು ನಿಧಿಗೆ ಮತ್ತು ತಿಂಗಳ ಮನೆ ಖರ್ಚಿಗೆ ಹಂಚಿ ಇಡಬೇಕು."
            ),
            "example": "ಸುಗ್ಗಿಯಲ್ಲಿ ₹90,000 ಬಂದರೆ, ಮೊದಲು ₹20,000 ಮುಂದಿನ ಬಿತ್ತನೆಗೆ ಮತ್ತು ₹10,000 ತುರ್ತು ನಿಧಿಗೆ ತೆಗೆದಿಟ್ಟರೆ ಉಳಿದ ಹಣವನ್ನು ತಿಂಗಳ ಖರ್ಚಿಗೆ ಸುಲಭವಾಗಿ ಬಳಸಬಹುದು.",
            "follow_ups": [
                "Smart Budget ನಲ್ಲಿ ಋತುಮಾನದ ಆದಾಯ ಸೇರಿಸುವುದು ಹೇಗೆ?",
            ],
        },
    },
    {
        "keywords": ["emergency", "savings", "ತುರ್ತು", "ಉಳಿತಾಯ", "आपातकालीन"],
        "lesson_slug": "savings-emergency-funds",
        "en": {
            "answer": (
                "An emergency fund is money kept safely aside ONLY for sudden problems like illness, crop loss, or livestock injury. "
                "Start small—even ₹100 a week builds up—and aim over time for 2 to 3 months of essential household expenses so you do not have to borrow urgently at high interest."
            ),
            "example": "If your family needs ₹7,000 per month for essentials, building an emergency buffer of ₹14,000–₹21,000 protects you during a medical surprise.",
            "follow_ups": [
                "How do I start an emergency goal in Savings Planner?",
            ],
        },
        "kn": {
            "answer": (
                "ತುರ್ತು ನಿಧಿ (Emergency Fund) ಎಂದರೆ ಅನಾರೋಗ್ಯ, ಬೆಳೆ ಹಾನಿ ಅಥವಾ ಅನಿರೀಕ್ಷಿತ ವೆಚ್ಚ ಬಂದಾಗ ಬಳಸಲು ಪ್ರತ್ಯೇಕವಾಗಿ ಉಳಿಸುವ ಹಣ. "
                "ವಾರಕ್ಕೆ ₹100–₹200 ಉಳಿಸಿದರೂ ನಿಧಾನವಾಗಿ ದೊಡ್ಡ ರಕ್ಷಣೆ ಸಿಗುತ್ತದೆ."
            ),
            "example": "ಮನೆ ತಿಂಗಳ ಅಗತ್ಯ ಖರ್ಚು ₹7,000 ಇದ್ದರೆ, ಕನಿಷ್ಠ ₹14,000 ರಿಂದ ₹21,000 ತುರ್ತು ನಿಧಿ ಇದ್ದರೆ ತುರ್ತು ಸಂದರ್ಭದಲ್ಲಿ ಹೆಚ್ಚಿನ ಬಡ್ಡಿಗೆ ಸಾಲ ಮಾಡಬೇಕಾಗುವುದಿಲ್ಲ.",
            "follow_ups": [
                "Savings Planner ನಲ್ಲಿ ಗುರಿ ರಚಿಸುವುದು ಹೇಗೆ?",
            ],
        },
    },
    {
        "keywords": ["fraud", "scam", "otp", "fake", "sms", "link", "1930", "ವಂಚನೆ", "ಓಟಿಪಿ", "ನಕಲಿ", "धोखाधड़ी"],
        "lesson_slug": "financial-fraud-awareness",
        "en": {
            "answer": (
                "Never share your OTP, UPI PIN, ATM PIN, or password with anyone—even if the caller claims to be from a bank, government office, or customer care. "
                "Banks never ask for OTP or PIN over phone or SMS links. If you suspect cyber fraud in India, call helpline 1930 immediately or report on cybercrime.gov.in (verify current official details)."
            ),
            "example": "An SMS saying 'Your KYC expired, click bit.ly/xxx and enter OTP to avoid account block' is a classic scam. Delete it and visit your bank branch directly if unsure.",
            "follow_ups": [
                "How can I test a suspicious SMS in FraudShield?",
                "What should I do if I accidentally clicked a scam link?",
            ],
        },
        "kn": {
            "answer": (
                "ಯಾವುದೇ ಕಾರಣಕ್ಕೂ ನಿಮ್ಮ OTP, UPI PIN, ATM PIN ಅಥವಾ ಪಾಸ್‌ವರ್ಡ್ ಅನ್ನು ಯಾರಿಗೂ ಹೇಳಬೇಡಿ—ಬ್ಯಾಂಕ್ ಅಧಿಕಾರಿ ಎಂದು ಕರೆ ಮಾಡಿದರೂ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ. "
                "ಸೈಬರ್ ವಂಚನೆ ಅನುಮಾನ ಬಂದರೆ ತಕ್ಷಣ ಸಹಾಯವಾಣಿ 1930 ಗೆ ಕರೆ ಮಾಡಿ ಅಥವಾ cybercrime.gov.in ನಲ್ಲಿ ದೂರು ನೀಡಿ (ಅಧಿಕೃತ ವಿವರಗಳನ್ನು ಪರಿಶೀಲಿಸಿ)."
            ),
            "example": "'ನಿಮ್ಮ KYC ಮುಗಿದಿದೆ, ಲಿಂಕ್ ಒತ್ತಿ OTP ಹಾಕಿ' ಎಂಬ ಸಂದೇಶ ಬಂದರೆ ಅದು ವಂಚನೆ. ಅಂತಹ ಲಿಂಕ್ ಒತ್ತಬೇಡಿ, ನೇರವಾಗಿ ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಶಾಖೆಗೆ ಭೇಟಿ ನೀಡಿ.",
            "follow_ups": [
                "FraudShield ನಲ್ಲಿ ಅನುಮಾನಾಸ್ಪದ ಸಂದೇಶ ಪರೀಕ್ಷಿಸುವುದು ಹೇಗೆ?",
            ],
        },
    },
    {
        "keywords": ["insurance", "crop insurance", "pmfby", "fasal bima", "ವಿಮೆ", "ಬೆಳೆ ವಿಮೆ", "बीमा"],
        "lesson_slug": "insurance-awareness",
        "en": {
            "answer": (
                "Insurance helps protect your family or crops against big unexpected losses in exchange for a small regular premium. "
                "Crop insurance schemes like PMFBY help farmers manage weather and yield risks, while low-cost life and accident schemes (like PMJJBY and PMSBY) protect families."
            ),
            "example": "Paying a small crop insurance premium before sowing helps reduce severe financial loss if unseasonal rain damages the harvest.",
            "follow_ups": [
                "What schemes exist for farmers in Banking & Schemes?",
            ],
        },
        "kn": {
            "answer": (
                "ವಿಮೆ (Insurance) ಎಂದರೆ ಸಣ್ಣ ವಾರ್ಷಿಕ ಕಂತು ಕಟ್ಟಿ ದೊಡ್ಡ ಅನಿರೀಕ್ಷಿತ ನಷ್ಟದಿಂದ ಕುಟುಂಬ ಅಥವಾ ಬೆಳೆಯನ್ನು ರಕ್ಷಿಸುವ ವ್ಯವಸ್ಥೆ. "
                "ಪ್ರಧಾನಮಂತ್ರಿ ಫಸಲ್ ಬಿಮಾ ಯೋಜನೆ (PMFBY) ಬೆಳೆ ನಷ್ಟದಿಂದ ರಕ್ಷಣೆ ನೀಡಲು ಸಹಾಯ ಮಾಡುತ್ತದೆ."
            ),
            "example": "ಬಿತ್ತನೆ ಸಮಯದಲ್ಲಿ ಸಣ್ಣ ಬೆಳೆ ವಿಮಾ ಕಂತು ಕಟ್ಟಿದರೆ, ಅಕಾಲಿಕ ಮಳೆಯಿಂದ ಬೆಳೆ ಹಾನಿಯಾದಾಗ ಆರ್ಥಿಕ ನಷ್ಟವನ್ನು ಕಡಿಮೆ ಮಾಡಬಹುದು.",
            "follow_ups": [
                "Banking & Schemes ನಲ್ಲಿ ಸರ್ಕಾರಿ ಯೋಜನೆಗಳನ್ನು ನೋಡುವುದು ಹೇಗೆ?",
            ],
        },
    },
]


async def ask_voice_saathi(
    question: str,
    language_code: str = "en",
    learning_level: str = "Beginner",
    explanation_mode: str = "simple",
) -> Dict[str, Any]:
    """Answer user's free-form financial question via external LLM (if key set) or built-in rural KB."""
    q_clean = question.strip()
    q_lower = q_clean.lower()

    # Safety guard: refuse or warn if user shares digits resembling OTP/PIN/card
    if re.search(r"\b(my otp is|my pin is|cvv|card number)\b", q_lower):
        msg = (
            "Please do NOT share OTPs, PINs, passwords, or card numbers here or with anyone. "
            "DHANADISHA never asks for banking credentials. If someone requested them, it may be fraud—call 1930 (official India cybercrime helpline) to verify and report."
        )
        return {
            "answer": msg,
            "example": "Keep OTPs and UPI PINs strictly private.",
            "follow_ups": ["How do I recognise fake bank calls?"],
            "recommended_lesson_slug": "financial-fraud-awareness",
            "source": "safety_guard",
            "disclaimer": "Educational information only, not personalised financial or banking advice.",
        }

    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    if gemini_key:
        try:
            import httpx

            system_instruction = (
                "You are Voice Saathi in DHANADISHA, a friendly rural Indian financial literacy educator. "
                f"Respond in language code '{language_code}' (use native script, e.g. Kannada script for 'kn', Devanagari for 'hi'/'mr'). "
                f"User level: {learning_level}, mode: {explanation_mode}. "
                "Use simple, warm, step-by-step rural examples. Never pretend to be a bank employee, "
                "never ask for OTP/PIN/passwords, never guarantee investment returns, and note this is educational guidance."
            )
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={gemini_key}"
            payload = {
                "contents": [{"parts": [{"text": f"{system_instruction}\n\nUser question: {q_clean}"}]}]
            }
            async with httpx.AsyncClient(timeout=12.0) as client:
                resp = await client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    text = (
                        data.get("candidates", [{}])[0]
                        .get("content", {})
                        .get("parts", [{}])[0]
                        .get("text", "")
                        .strip()
                    )
                    if text:
                        return {
                            "answer": text,
                            "example": "",
                            "follow_ups": [
                                "Can you give a village farming example?",
                                "Which DHANADISHA module should I open next?",
                            ],
                            "recommended_lesson_slug": "basics-money-management",
                            "source": "gemini_ai",
                            "disclaimer": "Educational guidance only, not personalised professional financial advice.",
                        }
        except Exception:
            pass  # Fall through cleanly to local educational knowledge base

    # Local knowledge-base matching
    lang_key = "kn" if language_code == "kn" else "en"
    for topic in KNOWLEDGE_TOPICS:
        if any(kw in q_lower for kw in topic["keywords"]):
            block = topic[lang_key]
            return {
                "answer": block["answer"],
                "example": block["example"],
                "follow_ups": block["follow_ups"],
                "recommended_lesson_slug": topic["lesson_slug"],
                "source": "local_knowledge_base",
                "disclaimer": (
                    "ಶೈಕ್ಷಣಿಕ ಮಾಹಿತಿ ಮಾತ್ರ—ವೈಯಕ್ತಿಕ ಆರ್ಥಿಕ ಸಲಹೆಯಲ್ಲ."
                    if lang_key == "kn"
                    else "Educational guidance only, not personalised professional financial advice."
                ),
            }

    # General fallback response in Kannada or English
    if lang_key == "kn":
        return {
            "answer": (
                f"ನಿಮ್ಮ ಪ್ರಶ್ನೆ ('{q_clean}') ಕುರಿತು ಸರಳ ಮಾರ್ಗದರ್ಶನ: ಹಣಕಾಸಿನ ನಿರ್ಧಾರ ತೆಗೆದುಕೊಳ್ಳುವ ಮುನ್ನ ಆದಾಯ ಮತ್ತು ಖರ್ಚನ್ನು ಬರೆದಿಡಿ, "
                "ಕನಿಷ್ಠ 10% ತುರ್ತು ಉಳಿತಾಯಕ್ಕೆ ತೆಗೆದಿಡಿ, ಬ್ಯಾಂಕ್ ಸಾಲದ ಬಡ್ಡಿದರವನ್ನು ಖಾಸಗಿ ಸಾಲದೊಂದಿಗೆ ಹೋಲಿಸಿ, ಮತ್ತು OTP/PIN ಯಾರಿಗೂ ಹಂಚಬೇಡಿ."
            ),
            "example": "ಉದಾಹರಣೆಗೆ, ಪ್ರತಿ ವಾರ ₹100 ಉಳಿಸಿದರೆ ವರ್ಷಕ್ಕೆ ₹5,200 ತುರ್ತು ನಿಧಿ ಸಿದ್ಧವಾಗುತ್ತದೆ.",
            "follow_ups": [
                "ಉಳಿತಾಯ ಖಾತೆ ಎಂದರೇನು?",
                "UPI ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ?",
                "ಕಿಸಾನ್ ಕ್ರೆಡಿಟ್ ಕಾರ್ಡ್ (KCC) ಎಂದರೇನು?",
            ],
            "recommended_lesson_slug": "basics-money-management",
            "source": "local_fallback",
            "disclaimer": "ಶೈಕ್ಷಣಿಕ ಮಾಹಿತಿ ಮಾತ್ರ—ವೈಯಕ್ತಿಕ ಬ್ಯಾಂಕ್ ಅಥವಾ ಹಣಕಾಸು ಸಲಹೆಯಲ್ಲ.",
        }

    return {
        "answer": (
            f"Regarding '{q_clean}': A strong rural household money plan rests on four steps—(1) separate farming costs from daily home spending, "
            "(2) keep a dedicated emergency reserve, (3) compare total loan cost before borrowing, and (4) never share OTPs or UPI PINs. "
            "Try asking about Savings Accounts, UPI, KCC, EMI, Budgeting, Insurance, or Fraud Protection."
        ),
        "example": "For example, using Smart Budget to plan for the 4-month wait between sowing and harvest helps avoid emergency high-interest loans.",
        "follow_ups": [
            "What is a savings account?",
            "How does UPI work?",
            "What is Kisan Credit Card?",
            "How do I calculate EMI?",
        ],
        "recommended_lesson_slug": "basics-money-management",
        "source": "local_fallback",
        "disclaimer": "Educational guidance only. DHANADISHA does not replace verified bank advice.",
    }


def analyze_suspicious_message(message_text: str, language_code: str = "en") -> Dict[str, Any]:
    """Rule-based educational analyzer for suspicious SMS / WhatsApp / call transcripts."""
    text = message_text.strip()
    lower = text.lower()
    warnings: List[Dict[str, str]] = []

    checks = [
        (
            r"\b(otp|one time password|pin|upi pin|atm pin|cvv|mpin|password)\b",
            "Requests sensitive credential (OTP / PIN / Password)",
            "ಸೂಕ್ಷ್ಮ ಮಾಹಿತಿ (OTP / PIN / ಪಾಸ್‌ವರ್ಡ್) ಕೇಳುತ್ತಿದೆ",
            "Banks and government offices NEVER ask you to share an OTP, UPI PIN, or password.",
        ),
        (
            r"(http://|https://|bit\.ly|tinyurl|cutt\.ly|shorturl|\.xyz|\.top|click here|verify now)",
            "Contains suspicious or unverified link",
            "ಅಪರಿಚಿತ ಅಥವಾ ಅನುಮಾನಾಸ್ಪದ ಲಿಂಕ್ ಇದೆ",
            "Unknown or shortened links often lead to fake lookalike banking websites designed to steal credentials.",
        ),
        (
            r"\b(block|blocked|suspend|suspended|deactivate|freeze|urgent|immediately|within 24 hours|today only|last warning)\b",
            "Creates false urgency or threat",
            "ತಕ್ಷಣ ಕ್ರಮ ಕೈಗೊಳ್ಳುವಂತೆ ಭಯ ಹುಟ್ಟಿಸುತ್ತಿದೆ",
            "Scammers rush you with threats like 'account will be blocked today' so you act without checking with your bank.",
        ),
        (
            r"\b(lottery|prize|won|winner|jackpot|cashback|free gift|reward|congratulations|crore|lakh)\b",
            "Promises unexpected prize, reward, or easy money",
            "ಅನಿರೀಕ್ಷಿತ ಬಹುಮಾನ ಅಥವಾ ಉಚಿತ ಹಣದ ಆಮಿಷ ಒಡ್ಡುತ್ತಿದೆ",
            "Legitimate banks or schemes do not announce sudden lottery prizes requiring fees or link clicks.",
        ),
        (
            r"\b(kyc|pan update|aadhaar update|electricity|bill disconnect|pm kisan.*click|instant loan.*fee|processing fee first)\b",
            "Possible impersonation (KYC / Subsidy / Instant Loan fee)",
            "ನಕಲಿ KYC / ಸಬ್ಸಿಡಿ / ತಕ್ಷಣ ಸಾಲದ ಸೋಗು ಹಾಕಿರುವ ಸಾಧ್ಯತೆ",
            "Always verify KYC updates or scheme benefits directly at your bank branch or official .gov.in portal.",
        ),
        (
            r"\b(receive money.*pin|enter pin to get|scan qr to receive)\b",
            "Asks for PIN/QR scan to RECEIVE money",
            "ಹಣ ಪಡೆಯಲು PIN ಹಾಕಲು ಅಥವಾ QR ಸ್ಕ್ಯಾನ್ ಮಾಡಲು ಹೇಳುತ್ತಿದೆ",
            "You NEVER enter a UPI PIN or scan a QR code to receive money—doing so actually SENDS money out.",
        ),
    ]

    for pattern, label_en, label_kn, detail in checks:
        if re.search(pattern, lower):
            warnings.append(
                {
                    "flag": label_kn if language_code == "kn" else label_en,
                    "reason": detail,
                }
            )

    risk_level = "High Caution" if len(warnings) >= 2 else ("Suspicious Signs Found" if len(warnings) == 1 else "No Common Red Flags Detected")

    safe_steps = [
        "Do NOT click any links or call phone numbers printed inside an unknown SMS.",
        "Never share OTP, UPI PIN, ATM PIN, or bank passwords with anyone.",
        "If unsure, visit your nearest bank branch or call the official helpline printed on the back of your debit card/passbook.",
        "To report suspected financial cyber fraud in India, call helpline 1930 or visit cybercrime.gov.in (verify current official details).",
    ]

    return {
        "risk_level": risk_level,
        "warning_count": len(warnings),
        "warnings": warnings,
        "safe_next_steps": safe_steps,
        "disclaimer": (
            "Important: Automated text analysis checks for common warning signs only and CANNOT guarantee "
            "whether any message is genuine or safe."
        ),
    }
