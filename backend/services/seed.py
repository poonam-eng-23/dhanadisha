from __future__ import annotations

import json
from pathlib import Path
from sqlalchemy.orm import Session

import models
from calculations.engine import calculate_loan_emi

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
LESSONS_SEED_PATH = ROOT_DIR / "data" / "lessons" / "lessons_seed.json"

ASSESSMENT_QUESTIONS_SEED = [
    {
        "category": "Banking knowledge",
        "difficulty": "Beginner",
        "question_en": {
            "prompt": "Why is keeping money in a bank savings account safer than keeping cash in a box at home?",
            "options": [
                "It is protected from theft/damage and earns modest bank interest",
                "The bank doubles the cash every month",
                "You never need to verify your identity",
            ],
            "explanation": "A savings account safeguards cash against theft or loss and earns modest interest.",
        },
        "question_kn": {
            "prompt": "ಮನೆಯಲ್ಲಿ ಹಣ ಇಡುವುದಕ್ಕಿಂತ ಬ್ಯಾಂಕ್ ಉಳಿತಾಯ ಖಾತೆಯಲ್ಲಿ ಇಡುವುದು ಏಕೆ ಸುರಕ್ಷಿತ?",
            "options": [
                "ಕಳ್ಳತನ/ಹಾನಿಯಿಂದ ರಕ್ಷಣೆ ಸಿಗುತ್ತದೆ ಮತ್ತು ಸ್ವಲ್ಪ ಬಡ್ಡಿ ಬರುತ್ತದೆ",
                "ಬ್ಯಾಂಕ್ ಪ್ರತಿ ತಿಂಗಳು ಹಣ ದ್ವಿಗುಣಗೊಳಿಸುತ್ತದೆ",
                "ಯಾವುದೇ ಗುರುತಿನ ಚೀಟಿ ಬೇಕಾಗಿಲ್ಲ",
            ],
            "explanation": "ಬ್ಯಾಂಕ್ ಉಳಿತಾಯ ಖಾತೆಯಲ್ಲಿ ಹಣ ಸುರಕ್ಷಿತವಾಗಿರುತ್ತದೆ ಮತ್ತು ಬಡ್ಡಿ ಸಿಗುತ್ತದೆ.",
        },
        "correct_index": 0,
    },
    {
        "category": "Banking knowledge",
        "difficulty": "Beginner",
        "question_en": {
            "prompt": "What does a bank passbook show you?",
            "options": [
                "Record of all deposits, withdrawals, and balance",
                "Only your Aadhaar address",
                "Tomorrow's crop market price",
            ],
            "explanation": "Updating your passbook prints every deposit, withdrawal, DBT credit, and current balance.",
        },
        "question_kn": {
            "prompt": "ಬ್ಯಾಂಕ್ ಪಾಸ್‌ಬುಕ್ ಏನು ತೋರಿಸುತ್ತದೆ?",
            "options": [
                "ಎಲ್ಲಾ ಜಮೆ, ಖರ್ಚು ಮತ್ತು ಖಾತೆಯ ಬ್ಯಾಲೆನ್ಸ್ ವಿವರ",
                "ಕೇವಲ ಆಧಾರ್ ವಿಳಾಸ",
                "ನಾಳಿನ ಬೆಳೆ ಬೆಲೆ",
            ],
            "explanation": "ಪಾಸ್‌ಬುಕ್ ಖಾತೆಯ ಎಲ್ಲಾ ವ್ಯವಹಾರ ಮತ್ತು ಉಳಿದ ಬ್ಯಾಲೆನ್ಸ್ ತೋರಿಸುತ್ತದೆ.",
        },
        "correct_index": 0,
    },
    {
        "category": "Savings awareness",
        "difficulty": "Beginner",
        "question_en": {
            "prompt": "What is the main purpose of an emergency fund?",
            "options": [
                "To cover sudden medical or farm emergencies without high-interest borrowing",
                "To buy festival fireworks",
                "To lend to strangers",
            ],
            "explanation": "An emergency reserve keeps your family out of costly emergency debt.",
        },
        "question_kn": {
            "prompt": "ತುರ್ತು ನಿಧಿಯ (Emergency Fund) ಮುಖ್ಯ ಉದ್ದೇಶವೇನು?",
            "options": [
                "ಅನಿರೀಕ್ಷಿತ ಆಸ್ಪತ್ರೆ ಅಥವಾ ಕೃಷಿ ತುರ್ತು ಖರ್ಚನ್ನು ಹೆಚ್ಚಿನ ಬಡ್ಡಿ ಸಾಲವಿಲ್ಲದೆ ನಿಭಾಯಿಸಲು",
                "ಹಬ್ಬದ ಪಟಾಕಿ ಖರೀದಿಸಲು",
                "ಅಪರಿಚಿತರಿಗೆ ಸಾಲ ಕೊಡಲು",
            ],
            "explanation": "ತುರ್ತು ನಿಧಿ ಆಪತ್ತಿನ ಸಮಯದಲ್ಲಿ ದುಬಾರಿ ಸಾಲದಿಂದ ರಕ್ಷಿಸುತ್ತದೆ.",
        },
        "correct_index": 0,
    },
    {
        "category": "Savings awareness",
        "difficulty": "Intermediate",
        "question_en": {
            "prompt": "If your goal is ₹12,000 for seeds in 6 months and you already saved ₹3,000, how much must you save per month?",
            "options": ["₹1,500", "₹2,000", "₹3,000"],
            "explanation": "Remaining goal = ₹12,000 − ₹3,000 = ₹9,000. ₹9,000 ÷ 6 months = ₹1,500/month.",
        },
        "question_kn": {
            "prompt": "6 ತಿಂಗಳಲ್ಲಿ ₹12,000 ಬೀಜಕ್ಕಾಗಿ ಬೇಕಿದ್ದು ಈಗಾಗಲೇ ₹3,000 ಉಳಿಸಿದ್ದರೆ, ತಿಂಗಳಿಗೆ ಎಷ್ಟು ಉಳಿಸಬೇಕು?",
            "options": ["₹1,500", "₹2,000", "₹3,000"],
            "explanation": "ಬಾಕಿ ಗುರಿ ₹9,000 ÷ 6 ತಿಂಗಳು = ತಿಂಗಳಿಗೆ ₹1,500.",
        },
        "correct_index": 0,
    },
    {
        "category": "Budgeting",
        "difficulty": "Beginner",
        "question_en": {
            "prompt": "Why should a farming household separate agricultural expenses from home kitchen expenses?",
            "options": [
                "To know the true crop profit and avoid spending next season's seed money",
                "Banks forbid buying food and seeds in the same week",
                "It reduces rainfall",
            ],
            "explanation": "Separating farm and home expenses prevents accidental spending of sowing capital.",
        },
        "question_kn": {
            "prompt": "ರೈತ ಕುಟುಂಬವು ಕೃಷಿ ಖರ್ಚು ಮತ್ತು ಮನೆ ಖರ್ಚನ್ನು ಏಕೆ ಬೇರೆ ಬೇರೆಯಾಗಿ ಬರೆಯಬೇಕು?",
            "options": [
                "ನಿಜವಾದ ಬೆಳೆ ಲಾಭ ತಿಳಿಯಲು ಮತ್ತು ಮುಂದಿನ ಬೀಜದ ಹಣ ಖರ್ಚಾಗದಂತೆ ತಡೆಯಲು",
                "ಬ್ಯಾಂಕ್ ಅನುಮತಿ ನೀಡುವುದಿಲ್ಲ",
                "ಮಳೆ ಕಡಿಮೆಯಾಗುತ್ತದೆ",
            ],
            "explanation": "ಬೇರೆ ಲೆಕ್ಕ ಇಡುವುದರಿಂದ ಕೃಷಿ ಲಾಭ ಮತ್ತು ಮನೆ ಖರ್ಚಿನ ಸ್ಪಷ್ಟ ಚಿತ್ರಣ ಸಿಗುತ್ತದೆ.",
        },
        "correct_index": 0,
    },
    {
        "category": "Budgeting",
        "difficulty": "Intermediate",
        "question_en": {
            "prompt": "Your monthly income is ₹15,000 and total expenses are ₹12,000. What is your savings percentage?",
            "options": ["20%", "10%", "25%"],
            "explanation": "Remaining balance = ₹3,000. ₹3,000 ÷ ₹15,000 × 100 = 20%.",
        },
        "question_kn": {
            "prompt": "ತಿಂಗಳ ಆದಾಯ ₹15,000 ಮತ್ತು ಖರ್ಚು ₹12,000 ಇದ್ದರೆ ಉಳಿತಾಯ ಶೇಕಡಾವಾರು ಎಷ್ಟು?",
            "options": ["20%", "10%", "25%"],
            "explanation": "ಉಳಿತಾಯ ₹3,000 ÷ ₹15,000 × 100 = 20%.",
        },
        "correct_index": 0,
    },
    {
        "category": "Loan understanding",
        "difficulty": "Intermediate",
        "question_en": {
            "prompt": "Which loan option generally costs LESS over one year for ₹50,000?",
            "options": [
                "A formal bank loan at 10% per annum",
                "An informal loan at 3% per month (36% per annum)",
                "Both cost exactly the same",
            ],
            "explanation": "3% per month equals 36% per year—over three times costlier than a 10% annual bank loan.",
        },
        "question_kn": {
            "prompt": "₹50,000 ಸಾಲಕ್ಕೆ ಒಂದು ವರ್ಷದಲ್ಲಿ ಯಾವ ಆಯ್ಕೆಯ ಬಡ್ಡಿ ವೆಚ್ಚ ಕಡಿಮೆ?",
            "options": [
                "ವಾರ್ಷಿಕ 10% ಬಡ್ಡಿಯ ಬ್ಯಾಂಕ್ ಸಾಲ",
                "ತಿಂಗಳಿಗೆ 3% (ವಾರ್ಷಿಕ 36%) ಬಡ್ಡಿಯ ಖಾಸಗಿ ಸಾಲ",
                "ಎರಡೂ ಒಂದೇ",
            ],
            "explanation": "ತಿಂಗಳಿಗೆ 3% ಎಂದರೆ ವಾರ್ಷಿಕ 36% ಬಡ್ಡಿ, ಇದು 10% ಬ್ಯಾಂಕ್ ಸಾಲಕ್ಕಿಂತ ಮೂರು ಪಟ್ಟು ಹೆಚ್ಚು.",
        },
        "correct_index": 0,
    },
    {
        "category": "Loan understanding",
        "difficulty": "Intermediate",
        "question_en": {
            "prompt": "Besides the interest rate, what else adds to the total borrowing cost of a loan?",
            "options": ["Upfront processing charges and penalties", "Your passbook colour", "The day of the week you visit"],
            "explanation": "Processing charges and late-payment penalties increase total borrowing cost.",
        },
        "question_kn": {
            "prompt": "ಬಡ್ಡಿ ದರದ ಜೊತೆಗೆ ಸಾಲದ ಒಟ್ಟು ವೆಚ್ಚವನ್ನು ಹೆಚ್ಚಿಸುವ ಇನ್ನೊಂದು ಅಂಶ ಯಾವುದು?",
            "options": ["ಸಂಸ್ಕರಣಾ ಶುಲ್ಕ (Processing charges) ಮತ್ತು ದಂಡ", "ಪಾಸ್‌ಬುಕ್ ಬಣ್ಣ", "ಬ್ಯಾಂಕ್‌ಗೆ ಹೋದ ವಾರದ ದಿನ"],
            "explanation": "ಪ್ರೊಸೆಸಿಂಗ್ ಶುಲ್ಕ ಮತ್ತು ತಡವಾದ ಕಂತಿನ ದಂಡ ಒಟ್ಟು ವೆಚ್ಚವನ್ನು ಹೆಚ್ಚಿಸುತ್ತವೆ.",
        },
        "correct_index": 0,
    },
    {
        "category": "Digital payments",
        "difficulty": "Beginner",
        "question_en": {
            "prompt": "When using UPI, when should you enter your UPI PIN?",
            "options": [
                "ONLY when sending money out of your account",
                "Whenever someone promises to send you a prize",
                "Both when sending and receiving money",
            ],
            "explanation": "Receiving money never requires a PIN; entering your PIN approves money leaving your account.",
        },
        "question_kn": {
            "prompt": "UPI ಬಳಸುವಾಗ ನೀವು ಯಾವಾಗ UPI PIN ನಮೂದಿಸಬೇಕು?",
            "options": [
                "ನಿಮ್ಮ ಖಾತೆಯಿಂದ ಹಣ ಕಳುಹಿಸುವಾಗ ಮಾತ್ರ",
                "ಬಹುಮಾನ ಬರುತ್ತದೆ ಎಂದು ಹೇಳಿದಾಗ",
                "ಹಣ ಕಳುಹಿಸುವಾಗ ಮತ್ತು ಪಡೆಯುವಾಗ ಎರಡೂ ಬಾರಿ",
            ],
            "explanation": "ಹಣ ಪಡೆಯಲು PIN ಬೇಕಾಗಿಲ್ಲ; ಹಣ ಕಳುಹಿಸಲು ಮಾತ್ರ PIN ಹಾಕಬೇಕು.",
        },
        "correct_index": 0,
    },
    {
        "category": "Digital payments",
        "difficulty": "Beginner",
        "question_en": {
            "prompt": "Before confirming a UPI payment at a shop, what must you verify on your phone screen?",
            "options": [
                "The receiver's verified name and exact rupee amount",
                "Only the shop wallpaper",
                "Share a screenshot of your PIN",
            ],
            "explanation": "Always verify the recipient name and rupee amount before entering your PIN.",
        },
        "question_kn": {
            "prompt": "ಅಂಗಡಿಯಲ್ಲಿ UPI ಪಾವತಿ ದೃಢಪಡಿಸುವ ಮುನ್ನ ಪರದೆಯ ಮೇಲೆ ಏನು ಪರಿಶೀಲಿಸಬೇಕು?",
            "options": [
                "ಹಣ ಪಡೆಯುವವರ ಹೆಸರು ಮತ್ತು ಸರಿಯಾದ ರೂಪಾಯಿ ಮೊತ್ತ",
                "ಅಂಗಡಿಯ ಬಣ್ಣ",
                "PIN ಸ್ಕ್ರೀನ್‌ಶಾಟ್ ಕಳುಹಿಸುವುದು",
            ],
            "explanation": "PIN ಹಾಕುವ ಮುನ್ನ ಸ್ವೀಕರಿಸುವವರ ಹೆಸರು ಮತ್ತು ಮೊತ್ತವನ್ನು ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ.",
        },
        "correct_index": 0,
    },
    {
        "category": "Fraud awareness",
        "difficulty": "Beginner",
        "question_en": {
            "prompt": "Someone calls claiming to be a bank manager and asks for the 6-digit OTP on your phone to keep your account active. What should you do?",
            "options": [
                "Hang up immediately and never share the OTP",
                "Read the OTP politely",
                "Send your ATM PIN as well",
            ],
            "explanation": "Genuine bank employees NEVER ask for OTP or PIN over the phone.",
        },
        "question_kn": {
            "prompt": "ಬ್ಯಾಂಕ್ ಮ್ಯಾನೇಜರ್ ಎಂದು ಕರೆ ಮಾಡಿ ಖಾತೆ ಉಳಿಸಲು 6-ಅಂಕಿಯ OTP ಕೇಳಿದರೆ ಏನು ಮಾಡಬೇಕು?",
            "options": [
                "ತಕ್ಷಣ ಕರೆ ಕಡಿತಗೊಳಿಸಿ ಮತ್ತು OTP ಯಾರಿಗೂ ಹೇಳಬೇಡಿ",
                "ವಿನಯದಿಂದ OTP ಹೇಳಿ",
                "ATM PIN ಸಹ ಕಳುಹಿಸಿ",
            ],
            "explanation": "ನಿಜವಾದ ಬ್ಯಾಂಕ್ ಅಧಿಕಾರಿಗಳು ಎಂದಿಗೂ ಫೋನ್‌ನಲ್ಲಿ OTP ಕೇಳುವುದಿಲ್ಲ.",
        },
        "correct_index": 0,
    },
    {
        "category": "Fraud awareness",
        "difficulty": "Beginner",
        "question_en": {
            "prompt": "Which helpline number can Indian citizens call immediately to report suspected cyber financial fraud?",
            "options": ["1930", "1234", "5555"],
            "explanation": "1930 is India's national cybercrime helpline (verify current details on cybercrime.gov.in).",
        },
        "question_kn": {
            "prompt": "ಹಣಕಾಸು ಸೈಬರ್ ವಂಚನೆ ನಡೆದ ತಕ್ಷಣ ದೂರು ನೀಡಲು ಭಾರತದಲ್ಲಿ ಯಾವ ಸಹಾಯವಾಣಿ ಸಂಖ್ಯೆಗೆ ಕರೆ ಮಾಡಬೇಕು?",
            "options": ["1930", "1234", "5555"],
            "explanation": "1930 ಭಾರತದ ಸೈಬರ್ ವಂಚನೆ ಸಹಾಯವಾಣಿಯಾಗಿದೆ.",
        },
        "correct_index": 0,
    },
    {
        "category": "Government schemes",
        "difficulty": "Beginner",
        "question_en": {
            "prompt": "What is the primary purpose of the Kisan Credit Card (KCC) scheme?",
            "options": [
                "Provide timely institutional credit to farmers for crops and allied needs",
                "Sell mobile phones at a discount",
                "Provide free international flights",
            ],
            "explanation": "KCC helps eligible farmers access short-term crop and agricultural working capital through banks.",
        },
        "question_kn": {
            "prompt": "ಕಿಸಾನ್ ಕ್ರೆಡಿಟ್ ಕಾರ್ಡ್ (KCC) ಯೋಜನೆಯ ಮುಖ್ಯ ಉದ್ದೇಶವೇನು?",
            "options": [
                "ರೈತರಿಗೆ ಬೆಳೆ ಮತ್ತು ಕೃಷಿ ಅಗತ್ಯಗಳಿಗೆ ಸಮಯಕ್ಕೆ ಸರಿಯಾಗಿ ಬ್ಯಾಂಕ್ ಸಾಲ ಒದಗಿಸುವುದು",
                "ಮೊಬೈಲ್ ಫೋನ್ ಮಾರಾಟ ಮಾಡುವುದು",
                "ವಿಮಾನ ಟಿಕೆಟ್ ನೀಡುವುದು",
            ],
            "explanation": "KCC ಅರ್ಹ ರೈತರಿಗೆ ಬ್ಯಾಂಕ್ ಮೂಲಕ ಕೃಷಿ ಸಾಲ ಒದಗಿಸುತ್ತದೆ.",
        },
        "correct_index": 0,
    },
    {
        "category": "Government schemes",
        "difficulty": "Beginner",
        "question_en": {
            "prompt": "Where should you verify eligibility and apply safely for schemes like PM-KISAN or PMJDY?",
            "options": [
                "Official .gov.in portals, your bank branch, or authorised CSC",
                "An unknown SMS link promising instant cash",
                "Paid social media pages",
            ],
            "explanation": "Always verify scheme rules and status through official government portals or bank/CSC channels.",
        },
        "question_kn": {
            "prompt": "PM-KISAN ಅಥವಾ PMJDY ಯೋಜನೆಗಳ ಅರ್ಹತೆಯನ್ನು ಎಲ್ಲಿ ಸುರಕ್ಷಿತವಾಗಿ ಪರಿಶೀಲಿಸಬೇಕು?",
            "options": [
                "ಅಧಿಕೃತ .gov.in ಜಾಲತಾಣ, ಬ್ಯಾಂಕ್ ಶಾಖೆ ಅಥವಾ CSC ಕೇಂದ್ರ",
                "SMS ನಲ್ಲಿ ಬಂದ ಅಪರಿಚಿತ ಲಿಂಕ್",
                "ಸಾಮಾಜಿಕ ಜಾಲತಾಣದ ಖಾಸಗಿ ಪುಟಗಳು",
            ],
            "explanation": "ಅಧಿಕೃತ ಸರ್ಕಾರಿ ಪೋರ್ಟಲ್ ಅಥವಾ ಬ್ಯಾಂಕ್/CSC ಮೂಲಕ ಮಾತ್ರ ಪರಿಶೀಲಿಸಬೇಕು.",
        },
        "correct_index": 0,
    },
    {
        "category": "Financial planning",
        "difficulty": "Intermediate",
        "question_en": {
            "prompt": "If harvest happens only twice a year, how should you plan household living expenses?",
            "options": [
                "Set aside next season's seed reserve and emergency buffer first, then divide remaining money across the waiting months",
                "Spend everything in the harvest month and borrow later",
                "Keep zero cash for seeds",
            ],
            "explanation": "Dividing harvest income across waiting months avoids pre-harvest cash crunches.",
        },
        "question_kn": {
            "prompt": "ವರ್ಷಕ್ಕೆ ಎರಡು ಬಾರಿ ಮಾತ್ರ ಸುಗ್ಗಿ ಆದಾಯ ಬಂದರೆ ಮನೆ ಖರ್ಚನ್ನು ಹೇಗೆ ಯೋಜಿಸಬೇಕು?",
            "options": [
                "ಮೊದಲು ಮುಂದಿನ ಬಿತ್ತನೆ ಮತ್ತು ತುರ್ತು ನಿಧಿ ತೆಗೆದಿಟ್ಟು, ಉಳಿದ ಹಣವನ್ನು ಕಾಯುವ ತಿಂಗಳುಗಳಿಗೆ ಹಂಚಬೇಕು",
                "ಸುಗ್ಗಿಯ ತಿಂಗಳಲ್ಲೇ ಎಲ್ಲಾ ಖರ್ಚು ಮಾಡಿ ನಂತರ ಸಾಲ ಮಾಡಬೇಕು",
                "ಬೀಜಕ್ಕೆ ಹಣ ಇಡದಿರುವುದು",
            ],
            "explanation": "ಸುಗ್ಗಿ ಹಣವನ್ನು ಕಾಯುವ ತಿಂಗಳುಗಳಿಗೆ ಹಂಚುವುದರಿಂದ ಸಾಲದ ಅವಲಂಬನೆ ತಪ್ಪುತ್ತದೆ.",
        },
        "correct_index": 0,
    },
    {
        "category": "Financial planning",
        "difficulty": "Intermediate",
        "question_en": {
            "prompt": "What should you do if a sudden medical bill or crop delay happens and you might miss a bank EMI?",
            "options": [
                "Contact your bank branch early to explain and explore official repayment options",
                "Take an informal loan at 5% monthly interest to pay the bank",
                "Switch off your phone and ignore all notices",
            ],
            "explanation": "Early communication with your bank helps avoid heavy penalties and debt spirals.",
        },
        "question_kn": {
            "prompt": "ಅನಿರೀಕ್ಷಿತ ಆಸ್ಪತ್ರೆ ಖರ್ಚಿನಿಂದ ಬ್ಯಾಂಕ್ ಕಂತು ಕಟ್ಟಲು ಕಷ್ಟವಾದರೆ ಏನು ಮಾಡಬೇಕು?",
            "options": [
                "ತಕ್ಷಣ ಬ್ಯಾಂಕ್ ಶಾಖೆಗೆ ಭೇಟಿ ನೀಡಿ ಪರಿಸ್ಥಿತಿ ತಿಳಿಸಿ ಅಧಿಕೃತ ಪರಿಹಾರ ಕೇಳಬೇಕು",
                "ತಿಂಗಳಿಗೆ 5% ಬಡ್ಡಿಯ ಖಾಸಗಿ ಸಾಲ ತಂದು ಕಟ್ಟಬೇಕು",
                "ಫೋನ್ ಸ್ವಿಚ್ ಆಫ್ ಮಾಡಬೇಕು",
            ],
            "explanation": "ಬ್ಯಾಂಕ್‌ಗೆ ಮುಂಚಿತವಾಗಿ ತಿಳಿಸುವುದರಿಂದ ದಂಡ ಮತ್ತು ಸಾಲದ ಸುಳಿಯಿಂದ ತಪ್ಪಿಸಿಕೊಳ್ಳಬಹುದು.",
        },
        "correct_index": 0,
    },
]

FRAUD_EXERCISES_SEED = [
    {
        "topic": "Fake KYC SMS",
        "message_en": "ALERT: Your bank account KYC has expired today! Click http://bit.ly/kyc-fast-update and enter your ATM PIN & OTP within 2 hours or account will be blocked.",
        "message_kn": "ಎಚ್ಚರಿಕೆ: ನಿಮ್ಮ ಬ್ಯಾಂಕ್ KYC ಇಂದು ಮುಗಿದಿದೆ! ಖಾತೆ ಬ್ಲಾಕ್ ಆಗದಿರಲು http://bit.ly/kyc-fast-update ಒತ್ತಿ 2 ಗಂಟೆಯೊಳಗೆ ATM PIN ಮತ್ತು OTP ನಮೂದಿಸಿ.",
        "is_suspicious": True,
        "red_flags_en": ["Asks for ATM PIN & OTP", "Shortened unverified link", "Urgent threat to block account"],
        "red_flags_kn": ["ATM PIN ಮತ್ತು OTP ಕೇಳುತ್ತಿದೆ", "ಅಪರಿಚಿತ ಶಾರ್ಟ್ ಲಿಂಕ್", "ಖಾತೆ ಬ್ಲಾಕ್ ಮಾಡುವ ಬೆದರಿಕೆ"],
        "safe_action_en": "Do not click the link. Delete the SMS and visit your bank branch directly to check KYC status.",
        "safe_action_kn": "ಲಿಂಕ್ ಒತ್ತಬೇಡಿ. ಸಂದೇಶ ಅಳಿಸಿ, ನೇರವಾಗಿ ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಶಾಖೆಯಲ್ಲಿ KYC ಪರಿಶೀಲಿಸಿ.",
        "explanation_en": "Genuine banks never send shortened links asking for ATM PIN or OTP to avoid account blocking.",
        "explanation_kn": "ನಿಜವಾದ ಬ್ಯಾಂಕ್‌ಗಳು ಎಂದಿಗೂ ಶಾರ್ಟ್ ಲಿಂಕ್ ಮೂಲಕ ATM PIN ಅಥವಾ OTP ಕೇಳುವುದಿಲ್ಲ.",
    },
    {
        "topic": "UPI Receive Scam",
        "message_en": "Buyer on phone: 'I have sent ₹4,500 for your vegetables. Open your UPI app, click Accept and enter your 6-digit UPI PIN to receive the money.'",
        "message_kn": "ಫೋನ್‌ನಲ್ಲಿ ಖರೀದಿದಾರರು: 'ನಿಮ್ಮ ತರಕಾರಿಗೆ ₹4,500 ಕಳುಹಿಸಿದ್ದೇನೆ. ಹಣ ಪಡೆಯಲು UPI ಆ್ಯಪ್ ತೆರೆದು Accept ಒತ್ತಿ ನಿಮ್ಮ UPI PIN ಹಾಕಿ.'",
        "is_suspicious": True,
        "red_flags_en": ["Asks to enter UPI PIN to RECEIVE money", "Urgency on phone"],
        "red_flags_kn": ["ಹಣ ಪಡೆಯಲು UPI PIN ಹಾಕಲು ಹೇಳುತ್ತಿದೆ"],
        "safe_action_en": "Decline the collect request immediately. Receiving money NEVER requires your UPI PIN.",
        "safe_action_kn": "ತಕ್ಷಣ ವಿನಂತಿಯನ್ನು ತಿರಸ್ಕರಿಸಿ. ಹಣ ಪಡೆಯಲು ಎಂದಿಗೂ UPI PIN ಬೇಕಾಗಿಲ್ಲ.",
        "explanation_en": "Entering your UPI PIN on a Collect Request actually sends ₹4,500 OUT of your account to the scammer.",
        "explanation_kn": "Collect Request ಮೇಲೆ PIN ಹಾಕಿದರೆ ನಿಮ್ಮ ಖಾತೆಯಿಂದ ಹಣ ವಂಚಕರಿಗೆ ಹೋಗುತ್ತದೆ.",
    },
    {
        "topic": "Genuine Bank Alert",
        "message_en": "Your A/c XX4821 is credited with INR 2,000.00 on 15-10-2026 via DBT. Available Bal: INR 14,520.00. Never share OTP/PIN with anyone - Your Bank.",
        "message_kn": "ನಿಮ್ಮ ಖಾತೆ XX4821 ಗೆ 15-10-2026 ರಂದು DBT ಮೂಲಕ INR 2,000.00 ಜಮೆಯಾಗಿದೆ. ಲಭ್ಯ ಬ್ಯಾಲೆನ್ಸ್: INR 14,520.00. OTP/PIN ಯಾರಿಗೂ ಹಂಚಬೇಡಿ - ನಿಮ್ಮ ಬ್ಯಾಂಕ್.",
        "is_suspicious": False,
        "red_flags_en": ["No link, no OTP/PIN request, informational credit SMS"],
        "red_flags_kn": ["ಯಾವುದೇ ಲಿಂಕ್ ಇಲ್ಲ, OTP/PIN ಕೇಳಿಲ್ಲ, ಕೇವಲ ಮಾಹಿತಿ ಸಂದೇಶ"],
        "safe_action_en": "Safe informational alert. You can still confirm the balance in your passbook or official bank app.",
        "safe_action_kn": "ಇದು ಸುರಕ್ಷಿತ ಮಾಹಿತಿ ಸಂದೇಶ. ಬೇಕಾದರೆ ಪಾಸ್‌ಬುಕ್ ಅಥವಾ ಅಧಿಕೃತ ಬ್ಯಾಂಕ್ ಆ್ಯಪ್‌ನಲ್ಲಿ ಬ್ಯಾಲೆನ್ಸ್ ನೋಡಿ.",
        "explanation_en": "Informational bank transaction SMS messages never include third-party links or ask you to reply with secrets.",
        "explanation_kn": "ನಿಜವಾದ ಬ್ಯಾಂಕ್ ಜಮೆ ಸಂದೇಶಗಳಲ್ಲಿ ಯಾವುದೇ ಅನುಮಾನಾಸ್ಪದ ಲಿಂಕ್ ಅಥವಾ PIN ಬೇಡಿಕೆ ಇರುವುದಿಲ್ಲ.",
    },
    {
        "topic": "Fake Instant Loan",
        "message_en": "CONGRATULATIONS! Zero-interest Kisan Loan ₹2,00,000 approved without documents! Pay ₹1,999 processing fee first to UPI ID fastloan99@okaxis to release cash.",
        "message_kn": "ಅಭಿನಂದನೆಗಳು! ದಾಖಲೆಗಳಿಲ್ಲದೆ ₹2,00,000 ಬಡ್ಡಿರಹಿತ ರೈತ ಸಾಲ ಮಂಜೂರಾಗಿದೆ! ಹಣ ಬಿಡುಗಡೆಗೆ ಮೊದಲು ₹1,999 ಶುಲ್ಕವನ್ನು fastloan99@okaxis ಗೆ ಕಳುಹಿಸಿ.",
        "is_suspicious": True,
        "red_flags_en": ["Promises loan without documents", "Demands advance fee to personal UPI ID"],
        "red_flags_kn": ["ದಾಖಲೆಗಳಿಲ್ಲದೆ ಸಾಲದ ಆಮಿಷ", "ಮುಂಗಡ ಶುಲ್ಕ ಕೇಳುತ್ತಿದೆ"],
        "safe_action_en": "Never pay advance fees to receive a loan. Apply only through registered banks or cooperatives.",
        "safe_action_kn": "ಸಾಲ ಪಡೆಯಲು ಮುಂಗಡ ಹಣ ಕಳುಹಿಸಬೇಡಿ. ನೋಂದಾಯಿತ ಬ್ಯಾಂಕ್‌ಗಳ ಮೂಲಕ ಮಾತ್ರ ಸಾಲ ಪಡೆಯಿರಿ.",
        "explanation_en": "Advance-fee loan scams disappear as soon as you pay the fake processing fee.",
        "explanation_kn": "ನಕಲಿ ಪ್ರೊಸೆಸಿಂಗ್ ಶುಲ್ಕ ಪಡೆದ ನಂತರ ವಂಚಕರು ಕಣ್ಮರೆಯಾಗುತ್ತಾರೆ.",
    },
    {
        "topic": "Fake Lottery Reward",
        "message_en": "You won ₹5,00,000 in Rural Digital Cashback Lottery! Click http://win-cash-india.xyz and enter bank account + Aadhaar + OTP to claim today.",
        "message_kn": "ನೀವು ₹5,00,000 ಲಾಟರಿ ಗೆದ್ದಿದ್ದೀರಿ! ಇಂದೇ ಪಡೆಯಲು http://win-cash-india.xyz ಒತ್ತಿ ಬ್ಯಾಂಕ್ ವಿವರ ಮತ್ತು OTP ಹಾಕಿ.",
        "is_suspicious": True,
        "red_flags_en": ["Unexpected lottery prize", "Suspicious .xyz URL", "Asks for OTP"],
        "red_flags_kn": ["ಅನಿರೀಕ್ಷಿತ ಲಾಟರಿ ಆಮಿಷ", "ಅನುಮಾನಾಸ್ಪದ .xyz ಲಿಂಕ್", "OTP ಕೇಳುತ್ತಿದೆ"],
        "safe_action_en": "Ignore and block the sender. Never click prize links.",
        "safe_action_kn": "ಸಂದೇಶ ನಿರ್ಲಕ್ಷಿಸಿ ಮತ್ತು ಕಳುಹಿಸಿದವರನ್ನು ಬ್ಲಾಕ್ ಮಾಡಿ.",
        "explanation_en": "You cannot win a lottery you never entered, and real prizes never ask for banking OTPs.",
        "explanation_kn": "ನೀವು ಭಾಗವಹಿಸದ ಲಾಟರಿಯಲ್ಲಿ ಬಹುಮಾನ ಬರಲು ಸಾಧ್ಯವಿಲ್ಲ; ಇದು ವಂಚನೆ.",
    },
    {
        "topic": "Fake Electricity Disconnect",
        "message_en": "Dear Consumer, your farm borewell electricity power will be disconnected tonight at 9:30 PM because bill is not updated. Call 98XXXX1122 immediately.",
        "message_kn": "ಗ್ರಾಹಕರೇ, ಬಿಲ್ ಅಪ್‌ಡೇಟ್ ಆಗದ ಕಾರಣ ನಿಮ್ಮ ಕೃಷಿ ಬೋರ್‌ವೆಲ್ ವಿದ್ಯುತ್ ಇಂದು ರಾತ್ರಿ 9:30ಕ್ಕೆ ಕಡಿತಗೊಳ್ಳಲಿದೆ. ತಕ್ಷಣ 98XXXX1122 ಗೆ ಕರೆ ಮಾಡಿ.",
        "is_suspicious": True,
        "red_flags_en": ["Urgent tonight threat", "Asks to call personal mobile number"],
        "red_flags_kn": ["ಇಂದೇ ವಿದ್ಯುತ್ ಕಡಿತದ ಬೆದರಿಕೆ", "ವೈಯಕ್ತಿಕ ಮೊಬೈಲ್ ಸಂಖ್ಯೆಗೆ ಕರೆ ಮಾಡಲು ಹೇಳುತ್ತಿದೆ"],
        "safe_action_en": "Check your electricity bill only on your state electricity board app/office, never via random SMS mobile numbers.",
        "safe_action_kn": "ವಿದ್ಯುತ್ ಬಿಲ್ ಅನ್ನು ಅಧಿಕೃತ ಇಲಾಖೆ ಕಚೇರಿ ಅಥವಾ ಅಧಿಕೃತ ಆ್ಯಪ್‌ನಲ್ಲಿ ಮಾತ್ರ ಪರಿಶೀಲಿಸಿ.",
        "explanation_en": "Scammers send fake disconnect threats and then ask you to install screen-sharing apps or pay via personal UPI.",
        "explanation_kn": "ವಂಚಕರು ವಿದ್ಯುತ್ ಕಡಿತದ ಭಯ ಹುಟ್ಟಿಸಿ ಸ್ಕ್ರೀನ್-ಶೇರಿಂಗ್ ಆ್ಯಪ್ ಹಾಕಲು ಹೇಳಿ ಹಣ ಕದಿಯುತ್ತಾರೆ.",
    },
]

BANKING_TOPICS_SEED = [
    {"key": "savings_account", "title_en": "Savings Account", "title_kn": "ಉಳಿತಾಯ ಖಾತೆ", "summary_en": "Safe bank account for daily/harvest money that earns modest interest and supports DBT subsidies.", "summary_kn": "ದಿನನಿತ್ಯದ ಮತ್ತು ಸುಗ್ಗಿ ಹಣವನ್ನು ಸುರಕ್ಷಿತವಾಗಿಡಲು ಮತ್ತು ಸರ್ಕಾರಿ ಸಬ್ಸಿಡಿ ಪಡೆಯಲು ಬಳಸುವ ಬ್ಯಾಂಕ್ ಖಾತೆ."},
    {"key": "current_account", "title_en": "Current Account", "title_kn": "ಚಾಲ್ತಿ ಖಾತೆ (Current Account)", "summary_en": "Designed for shops, FPOs, and traders with frequent daily transactions; usually earns no interest.", "summary_kn": "ದಿನನಿತ್ಯ ಹೆಚ್ಚು ವ್ಯವಹಾರ ನಡೆಸುವ ವ್ಯಾಪಾರಿಗಳು ಮತ್ತು FPO ಗಳಿಗಾಗಿ ಇರುವ ಖಾತೆ."},
    {"key": "passbook", "title_en": "Bank Passbook", "title_kn": "ಬ್ಯಾಂಕ್ ಪಾಸ್‌ಬುಕ್", "summary_en": "Printed booklet recording every deposit, withdrawal, and balance. Update monthly to catch errors early.", "summary_kn": "ಪ್ರತಿ ಜಮೆ, ಖರ್ಚು ಮತ್ತು ಬ್ಯಾಲೆನ್ಸ್ ದಾಖಲಿಸುವ ಬ್ಯಾಂಕ್ ಪುಸ್ತಕ."},
    {"key": "atm", "title_en": "ATM (Automated Teller Machine)", "title_kn": "ಎಟಿಎಂ (ATM)", "summary_en": "Cash machine allowing withdrawals anytime. Shield the keypad with your hand and never take help from strangers.", "summary_kn": "ಯಾವುದೇ ಸಮಯದಲ್ಲಿ ಹಣ ತೆಗೆಯುವ ಯಂತ್ರ. ಪಿನ್ ಹಾಕುವಾಗ ಕೀಪ್ಯಾಡ್ ಮುಚ್ಚಿ ಹಿಡಿಯಿರಿ."},
    {"key": "debit_card", "title_en": "Debit Card (RuPay / Visa)", "title_kn": "ಡೆಬಿಟ್ ಕಾರ್ಡ್", "summary_en": "Spends directly from your own savings balance—not a loan. Never share card number, CVV, or PIN.", "summary_kn": "ನಿಮ್ಮ ಖಾತೆಯಲ್ಲಿರುವ ಹಣದಿಂದಲೇ ಪಾವತಿಸುವ ಕಾರ್ಡ್. CVV ಮತ್ತು PIN ರಹಸ್ಯವಾಗಿಡಿ."},
    {"key": "upi", "title_en": "UPI (Unified Payments Interface)", "title_kn": "ಯುಪಿಐ (UPI)", "summary_en": "Instant 24×7 mobile transfer via QR or phone number. Remember: PIN is ONLY for sending money.", "summary_kn": "ಮೊಬೈಲ್ ಮೂಲಕ 24×7 ತಕ್ಷಣ ಹಣ ಕಳುಹಿಸುವ ವ್ಯವಸ್ಥೆ. ಹಣ ಕಳುಹಿಸಲು ಮಾತ್ರ PIN ಬೇಕು."},
    {"key": "neft", "title_en": "NEFT (National Electronic Funds Transfer)", "title_kn": "NEFT ಬ್ಯಾಂಕ್ ವರ್ಗಾವಣೆ", "summary_en": "Bank-to-bank electronic transfer settled in half-hourly batches, useful for supplier or tuition payments.", "summary_kn": "ಒಂದು ಬ್ಯಾಂಕ್ ಖಾತೆಯಿಂದ ಇನ್ನೊಂದು ಖಾತೆಗೆ ಸುರಕ್ಷಿತವಾಗಿ ಹಣ ಕಳುಹಿಸುವ ವಿಧಾನ."},
    {"key": "rtgs", "title_en": "RTGS (Real Time Gross Settlement)", "title_kn": "RTGS ದೊಡ್ಡ ಮೊತ್ತದ ವರ್ಗಾವಣೆ", "summary_en": "Instant settlement for high-value bank transfers (minimum ₹2,00,000), such as tractor or land payments.", "summary_kn": "₹2 ಲಕ್ಷಕ್ಕಿಂತ ಹೆಚ್ಚಿನ ದೊಡ್ಡ ಮೊತ್ತವನ್ನು ತಕ್ಷಣ ಕಳುಹಿಸುವ ಬ್ಯಾಂಕ್ ವ್ಯವಸ್ಥೆ."},
    {"key": "imps", "title_en": "IMPS (Immediate Payment Service)", "title_kn": "IMPS ತಕ್ಷಣ ಪಾವತಿ", "summary_en": "Instant 24×7 bank transfer using account number + IFSC code.", "summary_kn": "ಖಾತೆ ಸಂಖ್ಯೆ ಮತ್ತು IFSC ಕೋಡ್ ಬಳಸಿ ತಕ್ಷಣ ಹಣ ಕಳುಹಿಸುವ ಸೇವೆ."},
    {"key": "mobile_banking", "title_en": "Mobile Banking", "title_kn": "ಮೊಬೈಲ್ ಬ್ಯಾಂಕಿಂಗ್", "summary_en": "Official bank app to check balance, mini-statements, and Fixed Deposits from home.", "summary_kn": "ಮನೆಯಿಂದಲೇ ಬ್ಯಾಲೆನ್ಸ್ ಮತ್ತು ಸ್ಟೇಟ್‌ಮೆಂಟ್ ನೋಡಲು ಅಧಿಕೃತ ಬ್ಯಾಂಕ್ ಆ್ಯಪ್."},
    {"key": "internet_banking", "title_en": "Internet Banking", "title_kn": "ಇಂಟರ್ನೆಟ್ ಬ್ಯಾಂಕಿಂಗ್", "summary_en": "Web portal access to bank services. Always check for 'https://' and official bank URL.", "summary_kn": "ವೆಬ್‌ಸೈಟ್ ಮೂಲಕ ಬ್ಯಾಂಕ್ ಸೇವೆ ಪಡೆಯುವುದು. ಅಧಿಕೃತ ಲಿಂಕ್ ಮಾತ್ರ ಬಳಸಿ."},
    {"key": "bank_deposits", "title_en": "Bank Deposits (FD & RD)", "title_kn": "ಬ್ಯಾಂಕ್ ಠೇವಣಿಗಳು (FD & RD)", "summary_en": "Safe term savings: FD locks a harvest lump sum for fixed interest; RD builds monthly savings discipline.", "summary_kn": "FD ಒಮ್ಮೆಲೆ ಹಣ ಇಡಲು ಮತ್ತು RD ಪ್ರತಿ ತಿಂಗಳು ಉಳಿಸಲು ಸುರಕ್ಷಿತ ಠೇವಣಿಗಳು."},
]

GOVT_SCHEMES_SEED = [
    {
        "id": "pmjdy",
        "name": "Pradhan Mantri Jan Dhan Yojana (PMJDY)",
        "name_kn": "ಪ್ರಧಾನ ಮಂತ್ರಿ ಜನ ಧನ್ ಯೋಜನೆ (PMJDY)",
        "category": "Banking Inclusion",
        "purpose": "Universal access to basic savings bank accounts with no minimum balance requirement and RuPay debit card.",
        "benefits": "Zero-balance basic savings account, RuPay debit card, accidental insurance cover on eligible active RuPay cards as per scheme norms, and direct DBT subsidy receipt.",
        "eligibility": "Any resident Indian adult (and minors above 10 years with guardian norms) who does not already have a basic bank account.",
        "documents": "Aadhaar card, Voter ID, Driving Licence, PAN, or NREGA Job Card (officially valid KYC documents).",
        "how_to_apply": "Visit any nearby bank branch or Bank Mitra / Business Correspondent outlet and submit the PMJDY account opening form with KYC.",
        "official_url": "https://pmjdy.gov.in",
        "conditions": "Check official rules on active RuPay card usage for insurance coverage and basic account transaction limits.",
        "target_occupations": ["Farmer", "Agricultural labourer", "Rural household member", "Small business owner", "Student", "Other"],
        "requires_land": False,
    },
    {
        "id": "pmkisan",
        "name": "Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)",
        "name_kn": "ಪ್ರಧಾನ ಮಂತ್ರಿ ಕಿಸಾನ್ ಸಮ್ಮಾನ್ ನಿಧಿ (PM-KISAN)",
        "category": "Farmer Income Support",
        "purpose": "Income support to eligible landholding farmer families to help meet agricultural and household needs.",
        "benefits": "Financial benefit of ₹6,000 per year in three equal four-monthly instalments of ₹2,000 directly into Aadhaar-seeded bank accounts (subject to official verification & e-KYC).",
        "eligibility": "Eligible landholding farmer families as per state land records and scheme exclusion criteria (certain higher-income/institutional holders are excluded).",
        "documents": "Aadhaar Card, Land ownership records (RTC/Pahani/Khata), Active Aadhaar-seeded Bank Account, Mobile number for e-KYC.",
        "how_to_apply": "Apply or check status on the official PM-KISAN portal, through your State Nodal Officer, Patwari/Revenue officer, or authorised Common Service Centre (CSC).",
        "official_url": "https://pmkisan.gov.in",
        "conditions": "Mandatory e-KYC and Aadhaar-bank seeding required; eligibility is verified against official land records and exclusion criteria.",
        "target_occupations": ["Farmer"],
        "requires_land": True,
    },
    {
        "id": "kcc",
        "name": "Kisan Credit Card (KCC)",
        "name_kn": "ಕಿಸಾನ್ ಕ್ರೆಡಿಟ್ ಕಾರ್ಡ್ (KCC)",
        "category": "Agricultural Credit",
        "purpose": "Provide timely, adequate institutional credit to farmers for cultivation, post-harvest expenses, and allied activities like dairy/fisheries.",
        "benefits": "Revolving credit limit for seeds, fertilisers, pesticides, and working capital at regulated institutional bank rates (with applicable government interest subvention on prompt repayment as per current norms).",
        "eligibility": "Individual/joint cultivator farmers, tenant farmers, oral lessees, SHGs/JLGs of farmers, and animal husbandry/fisheries farmers as per bank & RBI guidelines.",
        "documents": "Completed KCC application form, KYC (Aadhaar/Voter ID), land cultivation proof or tenancy/dairy proof, passport photos.",
        "how_to_apply": "Apply at your nearest Commercial Bank, Regional Rural Bank (RRB), Cooperative Bank branch, or via CSC / PM-KISAN KCC camp.",
        "official_url": "https://www.nabard.org",
        "conditions": "Credit limit and interest subvention depend on crop scale of finance, prompt repayment, and lender verification.",
        "target_occupations": ["Farmer", "Agricultural labourer"],
        "requires_land": False,
    },
    {
        "id": "pmfby",
        "name": "Pradhan Mantri Fasal Bima Yojana (PMFBY)",
        "name_kn": "ಪ್ರಧಾನ ಮಂತ್ರಿ ಫಸಲ್ ಬಿಮಾ ಯೋಜನೆ (PMFBY)",
        "category": "Crop Insurance",
        "purpose": "Provide financial support to farmers suffering crop loss/damage arising out of unforeseen natural calamities, pests, and diseases.",
        "benefits": "Crop insurance coverage across pre-sowing to post-harvest stages at capped farmer premium shares (subject to notified crops and areas).",
        "eligibility": "Farmers cultivating notified crops in notified areas (loanee and non-loanee farmers, including sharecroppers/tenant farmers as per state notification).",
        "documents": "Aadhaar Card, Bank Passbook, Land record / Sowing certificate / Tenancy agreement.",
        "how_to_apply": "Apply online via the official PMFBY portal, through your bank (for crop loanee farmers), or at an authorised CSC before the seasonal cut-off date.",
        "official_url": "https://pmfby.gov.in",
        "conditions": "Must enrol before the notified seasonal cut-off date; crop and district must be notified by the respective State Government.",
        "target_occupations": ["Farmer"],
        "requires_land": False,
    },
    {
        "id": "pmsby",
        "name": "Pradhan Mantri Suraksha Bima Yojana (PMSBY)",
        "name_kn": "ಪ್ರಧಾನ ಮಂತ್ರಿ ಸುರಕ್ಷಾ ಬಿಮಾ ಯೋಜನೆ (PMSBY)",
        "category": "Accident Insurance",
        "purpose": "Low-cost accidental death and disability insurance protection for citizens, including rural earners.",
        "benefits": "Accidental death and full/partial permanent disability coverage per official scheme norms for a low annual auto-debit premium.",
        "eligibility": "Individuals aged 18 to 70 years holding an individual bank or post office savings account with auto-debit consent.",
        "documents": "Bank/Post office savings account, Aadhaar, simple enrolment & nominee form.",
        "how_to_apply": "Enrol through your bank branch, net banking/mobile banking, or Jan Suraksha portal.",
        "official_url": "https://jansuraksha.gov.in",
        "conditions": "Ensure sufficient balance in your bank account before the annual May/June renewal auto-debit date. Verify current premium on official portal.",
        "target_occupations": ["Farmer", "Agricultural labourer", "Rural household member", "Small business owner", "Other"],
        "requires_land": False,
    },
    {
        "id": "pmjjby",
        "name": "Pradhan Mantri Jeevan Jyoti Bima Yojana (PMJJBY)",
        "name_kn": "ಪ್ರಧಾನ ಮಂತ್ರಿ ಜೀವನ್ ಜ್ಯೋತಿ ಬಿಮಾ ಯೋಜನೆ (PMJJBY)",
        "category": "Life Insurance",
        "purpose": "Affordable one-year renewable life insurance cover for family protection.",
        "benefits": "Life cover payable to nominee in case of death due to any cause during coverage period (subject to official lien/terms).",
        "eligibility": "Bank/Post office account holders aged 18 to 50 years (cover renewable up to age 55) who give auto-debit consent.",
        "documents": "Savings bank account, Aadhaar, nominee details.",
        "how_to_apply": "Submit consent form at your bank branch, Bank Mitra, or official banking app.",
        "official_url": "https://jansuraksha.gov.in",
        "conditions": "Check official lien period (initial waiting days) and current annual premium on jansuraksha.gov.in.",
        "target_occupations": ["Farmer", "Agricultural labourer", "Rural household member", "Small business owner", "Other"],
        "requires_land": False,
    },
]


def seed_database(db: Session) -> None:
    """Seed educational content, questions, fraud exercises, and sample demonstration household."""
    # 1. Seed modules & lessons
    if db.query(models.LearningModule).count() == 0 and LESSONS_SEED_PATH.exists():
        data = json.loads(LESSONS_SEED_PATH.read_text(encoding="utf-8"))
        for mod_data in data.get("modules", []):
            mod = models.LearningModule(
                slug=mod_data["slug"],
                order_index=mod_data["order_index"],
                icon_name=mod_data["icon_name"],
                title_en=mod_data["title_en"],
                title_kn=mod_data["title_kn"],
                description_en=mod_data["description_en"],
                description_kn=mod_data["description_kn"],
            )
            db.add(mod)
            db.flush()
            for les in mod_data.get("lessons", []):
                lesson = models.Lesson(
                    module_id=mod.id,
                    slug=les["slug"],
                    level=les["level"],
                    is_remedial=les.get("is_remedial", False),
                    content_en=les["content_en"],
                    content_kn=les["content_kn"],
                    quiz_questions=les["quiz_questions"],
                )
                db.add(lesson)

    # 2. Seed assessment questions
    if db.query(models.AssessmentQuestion).count() == 0:
        for q in ASSESSMENT_QUESTIONS_SEED:
            db.add(models.AssessmentQuestion(**q))

    # 3. Seed fraud exercises
    if db.query(models.FraudExercise).count() == 0:
        for ex in FRAUD_EXERCISES_SEED:
            db.add(models.FraudExercise(**ex))

    # 4. Seed Sample Demonstration Household
    demo_token = "demo-household"
    if not db.query(models.User).filter(models.User.client_token == demo_token).first():
        demo_user = models.User(
            client_token=demo_token,
            display_name="Ramesh & Kaveri Gowda (Sample Household)",
            is_demo=True,
            onboarding_completed=True,
            learning_level="Beginner",
            learning_preference="Both",
            background="Farmer",
            education_level="Secondary education",
            financial_awareness="I know a few financial concepts.",
            streak_days=4,
        )
        db.add(demo_user)
        db.flush()

        db.add(
            models.HouseholdProfile(
                user_id=demo_user.id,
                household_name="Gowda Farming Household (Demo)",
                state="Karnataka",
                district="Mandya",
                household_members=4,
                farming_category="Small & Marginal Farmer",
                land_acres=2.5,
                primary_crops="Paddy, Ragi, Dairy",
            )
        )
        db.add(
            models.LanguagePreference(
                user_id=demo_user.id,
                language_code="en",
                text_size="medium",
                high_contrast=False,
                explanation_mode="simple",
                audio_enabled=True,
            )
        )
        db.add(
            models.FinancialProfile(
                user_id=demo_user.id,
                monthly_household_income=6500.0,
                seasonal_agricultural_income=90000.0,
                farming_expenses=32000.0,
                household_expenses=8500.0,
                existing_loans=25000.0,
                current_savings=18000.0,
                emergency_savings_available=True,
                emergency_fund_amount=8000.0,
                skipped_sensitive=False,
            )
        )

        # Sample incomes
        sample_incomes = [
            models.IncomeRecord(user_id=demo_user.id, title="Daily Milk Dairy Supply", income_group="agricultural", category="Dairy income", amount=5200, budget_mode="monthly", month_index=1, season_name="All"),
            models.IncomeRecord(user_id=demo_user.id, title="Part-time Farm Labour / Off-season", income_group="non_agricultural", category="Labour income", amount=3200, budget_mode="monthly", month_index=1, season_name="All"),
            models.IncomeRecord(user_id=demo_user.id, title="Kharif Paddy Harvest Sale", income_group="agricultural", category="Crop sales", amount=62000, budget_mode="seasonal", month_index=11, season_name="Kharif"),
            models.IncomeRecord(user_id=demo_user.id, title="Rabi Ragi & Pulses Sale", income_group="agricultural", category="Crop sales", amount=28000, budget_mode="seasonal", month_index=3, season_name="Rabi"),
        ]
        db.add_all(sample_incomes)

        # Sample expenses
        sample_expenses = [
            models.ExpenseRecord(user_id=demo_user.id, title="Monthly Groceries & Grains", expense_group="household", category="Food", amount=4200, budget_mode="monthly", month_index=1),
            models.ExpenseRecord(user_id=demo_user.id, title="Children School Supplies & Bus", expense_group="household", category="Education", amount=1400, budget_mode="monthly", month_index=1),
            models.ExpenseRecord(user_id=demo_user.id, title="Healthcare & Clinic Visits", expense_group="household", category="Healthcare", amount=900, budget_mode="monthly", month_index=1),
            models.ExpenseRecord(user_id=demo_user.id, title="Electricity & Mobile Recharge", expense_group="household", category="Communication", amount=650, budget_mode="monthly", month_index=1),
            models.ExpenseRecord(user_id=demo_user.id, title="KCC Seasonal Interest / Repayment", expense_group="loan", category="Existing loan repayments", amount=950, budget_mode="monthly", month_index=1),
            models.ExpenseRecord(user_id=demo_user.id, title="Kharif Paddy Seeds & Nursery", expense_group="agricultural", category="Seeds", amount=6500, budget_mode="seasonal", month_index=6),
            models.ExpenseRecord(user_id=demo_user.id, title="Fertilisers & Organic Manure", expense_group="agricultural", category="Fertilisers", amount=9800, budget_mode="seasonal", month_index=7),
            models.ExpenseRecord(user_id=demo_user.id, title="Transplanting & Harvest Labour", expense_group="agricultural", category="Labour", amount=11500, budget_mode="seasonal", month_index=8),
        ]
        db.add_all(sample_expenses)

        # Sample seasonal crop cycle
        db.add_all([
            models.AgriculturalRecord(
                user_id=demo_user.id,
                season="Kharif",
                crop_name="Paddy",
                sowing_month=6,
                harvest_month=11,
                pre_harvest_cost=27800,
                expected_harvest_income=62000,
                waiting_months=5,
                notes="Main monsoon crop; harvest funds arrive in November.",
            ),
            models.AgriculturalRecord(
                user_id=demo_user.id,
                season="Rabi",
                crop_name="Ragi & Pulses",
                sowing_month=12,
                harvest_month=3,
                pre_harvest_cost=11000,
                expected_harvest_income=28000,
                waiting_months=3,
                notes="Winter crop supporting spring expenses.",
            ),
        ])

        # Sample savings goals
        db.add_all([
            models.SavingsGoal(
                user_id=demo_user.id,
                goal_name="Family Medical & Crop Emergency Fund",
                category="Medical emergency fund",
                target_amount=20000,
                current_saved_amount=8000,
                target_date="2027-06-30",
                saving_frequency="monthly",
                is_emergency_fund=True,
                history=[
                    {"date": "2026-09-15", "amount": 5000, "note": "Initial deposit"},
                    {"date": "2026-11-10", "amount": 3000, "note": "Post-harvest reserve"},
                ],
            ),
            models.SavingsGoal(
                user_id=demo_user.id,
                goal_name="Next Kharif Certified Seeds & Drip Pipe",
                category="Purchase seeds",
                target_amount=15000,
                current_saved_amount=6500,
                target_date="2027-05-15",
                saving_frequency="weekly",
                is_emergency_fund=False,
                history=[{"date": "2026-10-25", "amount": 6500, "note": "Dairy savings"}],
            ),
        ])

        # Sample loan record
        emi_calc = calculate_loan_emi(25000, 7.0, 12, 250, "monthly")
        db.add(
            models.LoanRecord(
                user_id=demo_user.id,
                lender_label="Gramin Bank KCC Sample",
                loan_type="Kisan Credit Card (KCC)",
                principal=25000,
                annual_interest_rate=7.0,
                tenure_months=12,
                processing_charges=250,
                repayment_frequency="monthly",
                estimated_emi=emi_calc["estimated_emi"],
                total_interest=emi_calc["total_interest"],
                total_repayment=emi_calc["total_repayment"],
            )
        )

        # Sample reminders
        db.add_all([
            models.Reminder(user_id=demo_user.id, title="Save ₹500 towards Kharif Seed Fund", category="savings_target", due_date="2026-12-10", amount=500, notes="Weekly dairy saving transfer"),
            models.Reminder(user_id=demo_user.id, title="Rabi Ragi top-dressing fertiliser purchase", category="farming_expense", due_date="2026-12-20", amount=3500, notes="Buy via cooperative society"),
            models.Reminder(user_id=demo_user.id, title="KCC prompt-repayment check with branch", category="loan_repayment", due_date="2027-01-05", amount=2163, notes="Keep passbook updated"),
            models.Reminder(user_id=demo_user.id, title="Complete 'Digital Payments & UPI' lesson", category="learning", due_date="2026-12-07", amount=0, notes="10-minute audio lesson"),
        ])

    db.commit()
