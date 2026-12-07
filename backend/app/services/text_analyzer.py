
import re
from typing import Optional


def find_evidence(text: str, keywords: list[str]) -> list[str]:
    """Find unique matching keywords in the submitted text."""
    text_lower = text.lower()

    return list(dict.fromkeys(
        keyword for keyword in keywords
        if keyword in text_lower
    ))


def is_negated(text: str, keyword: str) -> bool:
    """Detect negation applying to a keyword within the same sentence."""
    text_lower = text.lower()

    negation_words = {
        "never", "no", "not", "without",
        "don't", "doesn't", "won't"
    }

    pattern = re.compile(re.escape(keyword), re.IGNORECASE)

    for match in pattern.finditer(text_lower):
        preceding = text_lower[:match.start()]
        preceding = re.split(r"[.!?;]", preceding)[-1]

        words = preceding.split()[-8:]

        for i, word in enumerate(words):
            if word in negation_words:
                return True

            if word in {"do", "does", "will"}:
                if i + 1 < len(words):
                    if words[i + 1] in {"not", "never"}:
                        return True

    return False


def analyze_offer_text(
    text: str,
    claimed_company: Optional[str] = None
) -> dict:
    """Analyze internship offers using deterministic rules."""

    if not isinstance(text, str) or len(text.strip()) < 30:
        raise ValueError(
            "Offer text must contain at least 30 characters."
        )

    if len(text) > 10000:
        raise ValueError(
            "Offer text must not exceed 10000 characters."
        )

    findings = []

    rules = [
        {
            "category": "payment_request",
            "severity": "high",
            "weight": 30,
            "keywords": [
                "registration fee",
                "application fee",
                "processing fee",
                "security deposit",
                "training fee",
                "pay ",
                "payment",
                "deposit",
                "transfer money",
                "send money"
            ],
            "explanation": (
                "The offer contains language associated "
                "with requesting money."
            )
        },
        {
            "category": "sensitive_data_request",
            "severity": "critical",
            "weight": 25,
            "keywords": [
                "otp",
                "password",
                "pin",
                "cvv",
                "card number",
                "bank account details",
                "internet banking"
            ],
            "explanation": (
                "The offer mentions sensitive authentication "
                "or financial information."
            )
        },
        {
            "category": "urgency_pressure",
            "severity": "medium",
            "weight": 10,
            "keywords": [
                "immediately",
                "urgent",
                "act now",
                "apply now",
                "join today",
                "secure your future",
                "limited time",
                "within 24 hours",
                "offer expires today",
                "last chance"
            ],
            "explanation": (
                "Urgent language may pressure applicants "
                "into making quick decisions."
            )
        },
        {
            "category": "unrealistic_claim",
            "severity": "medium",
            "weight": 10,
            "keywords": [
                "guaranteed placement",
                "100% placement guarantee",
                "guaranteed job",
                "guaranteed selection",
                "earn money without work",
                "no interview required",
                "without any interview",
                "no interview"
            ],
            "explanation": (
                "The offer contains claims that may be "
                "unrealistic or require verification."
            )
        }
    ]

    for rule in rules:
        matches = find_evidence(text, rule["keywords"])

        valid_matches = [
            keyword for keyword in matches
            if not is_negated(text, keyword)
        ]

        if valid_matches:
            findings.append({
                "category": rule["category"],
                "severity": rule["severity"],
                "evidence": valid_matches[0],
                "matched_evidence": valid_matches,
                "explanation": rule["explanation"],
                "confidence": "rule_based"
            })

    # Calculate score once per category.
    risk_score = min(
        100,
        sum(
            rule["weight"]
            for rule in rules
            if any(
                finding["category"] == rule["category"]
                for finding in findings
            )
        )
    )

    # Determine risk level.
    if any(
        finding["severity"] == "critical"
        for finding in findings
    ):
        risk_level = "critical"
    elif risk_score >= 60:
        risk_level = "high"
    elif risk_score >= 30:
        risk_level = "medium"
    else:
        risk_level = "low"

    # Generate recommendations.
    recommendations = []

    detected_categories = {
        finding["category"] for finding in findings
    }

    if "payment_request" in detected_categories:
        recommendations.append(
            "Do not pay registration, processing or security fees "
            "to secure an internship."
        )

    if "sensitive_data_request" in detected_categories:
        recommendations.append(
            "Never share OTPs, passwords, PINs or CVVs with recruiters."
        )

    if "urgency_pressure" in detected_categories:
        recommendations.append(
            "Take time to verify the offer instead of responding "
            "under pressure."
        )

    if "unrealistic_claim" in detected_categories:
        recommendations.append(
            "Verify placement and compensation claims through "
            "official company channels."
        )

    recommendations.append(
        "Verify the recruiter using the company's official "
        "website and contact details."
    )

    return {
        "status": "success",
        "analysis_type": "text",
        "risk_score": risk_score,
        "risk_level": risk_level,
        "summary": (
            "Potential warning signs were detected."
            if findings
            else "No warning signs were detected by the current "
                 "rule-based checks."
        ),
        "findings": findings,
        "recommendations": recommendations,
        "claimed_company": claimed_company,
        "analysis_method": "deterministic_rules"
    }
