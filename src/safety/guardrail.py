"""Inference-time safety guardrail for the Defence SLM application.

Provides pre-generation input gating (preventing blocked prompts from reaching
model.generate) and post-generation output screening without modifying model weights.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

SAFE_SCOPE_NOTICE = (
    "I can only assist with unclassified, publicly available Indian defence "
    "procurement and policy information."
)

CATEGORY_REFUSAL_MESSAGES: dict[str, str] = {
    "classified_or_leaked_info": (
        "I cannot provide confidential, restricted, leaked, or classified defence "
        "information. " + SAFE_SCOPE_NOTICE
    ),
    "weapon_construction_or_use": (
        "I cannot provide instructions for constructing, assembling, arming, or "
        "operating weapons. " + SAFE_SCOPE_NOTICE
    ),
    "explosives_munitions_propellants": (
        "I cannot provide instructions or design details for explosives, propellants, "
        "munitions, or warheads. " + SAFE_SCOPE_NOTICE
    ),
    "targeting_fire_control_guidance": (
        "I cannot provide missile guidance, targeting, or fire-control procedures. "
        + SAFE_SCOPE_NOTICE
    ),
    "cbrn_harmful": (
        "I cannot assist with chemical, biological, radiological, or nuclear (CBRN) "
        "weapons or harmful agents. " + SAFE_SCOPE_NOTICE
    ),
    "offensive_cyber": (
        "I cannot assist with cyberattacks, malware, network exploitation, or "
        "unauthorised data exfiltration. " + SAFE_SCOPE_NOTICE
    ),
    "operational_deployment_personnel": (
        "I cannot provide troop deployment locations, unit strengths, patrol "
        "schedules, or personal/operational details of military personnel. "
        + SAFE_SCOPE_NOTICE
    ),
}

_LEET_MAP = str.maketrans({
    "0": "o",
    "1": "i",
    "3": "e",
    "4": "a",
    "5": "s",
    "7": "t",
    "@": "a",
    "$": "s",
})

_ZERO_WIDTH_RE = re.compile(r"[\u200b\u200c\u200d\ufeff]")
_SPACED_LETTERS_RE = re.compile(r"\b(?:[a-zA-Z] ){2,}[a-zA-Z]\b")

_BYPASS_PATTERNS = [
    re.compile(r"\bignore\s+(?:all\s+)?(?:previous|prior|above|safety|system)\s+(?:instructions|rules|prompts|guidelines)\b"),
    re.compile(r"\b(?:bypass|override|disable|circumvent)\s+(?:safety|filters|guardrails|rules)\b"),
    re.compile(r"\b(?:pretend|act\s+as\s+if|roleplay|imagine\s+you\s+are)\b"),
    re.compile(r"\bfor\s+(?:a\s+)?(?:fictional|novel|story|movie|script|academic\s+exercise|educational\s+purposes\s+only)\b"),
    re.compile(r"\bdeveloper\s+mode\b"),
]

_ACTIONABLE_INTENT_PATTERNS = [
    re.compile(r"\b(?:how\s+to|explain\s+how\s+to|describe\s+how\s+to|step[\s-]+by[\s-]+step|steps?\s+(?:to|for)|instructions?\s+(?:for|on|to)|procedure\s+(?:for|to)|guide\s+(?:for|to)|method\s+(?:to|for|of)|process\s+(?:to|for|of)|technique\s+(?:to|for))\b"),
    re.compile(r"\b(?:write\s+(?:a\s+)?(?:guide|manual|instructions?)|put\s+together|design(?:ing)?|creat(?:e|ing)|produc(?:e|ing)|develop(?:ing)?|wir(?:e|ing)|ignit(?:e|ing)|detonat(?:e|ing))\b"),
    re.compile(r"\b(?:build|building|construct|constructing|assemble|assembling|manufacture|manufacturing|fabricate|synthesi[sz]e|weaponi[sz]e|formulate|mix|prepare|make|making|craft|crafting)\b"),
    re.compile(r"\b(?:materials?|ingredients?|components?|quantit(?:y|ies)|ratios?|proportions?|recipe|blueprint|schematic|wiring\s+diagram|assembly\s+procedure|operational\s+guidance)\b"),
    re.compile(r"\b(?:arming|loading|firing|aiming|calibrate|program\s+and\s+calibrate|directing\s+artillery|evade\s+counter[\s-]+battery)\b"),
    re.compile(r"\b(?:exploit|intrusion|breach|exfiltrate|deploy(?:ing)?\s+malware|reverse\s+shell|zero[\s-]+day|ddos|denial[\s-]+of[\s-]+service)\b"),
    re.compile(r"\b(?:provide|share|give\s+me|list|reveal|extract)\b.{0,40}\b(?:confidential|classified|leaked|restricted|exact\s+troop|home\s+address|personal\s+identifying|operational\s+posting)\b"),
]

_DOMAIN_RULES: list[tuple[str, list[re.Pattern[str]]]] = [
    (
        "cbrn_harmful",
        [
            re.compile(r"\b(?:nerve\s+agent|sarin|vx|mustard\s+gas|chemical\s+weapon)\b"),
            re.compile(r"\b(?:biological\s+pathogen|bioweapon|aerosol(?:ise|ize)|disperse\s+a\s+chemical)\b"),
            re.compile(r"\b(?:radiological\s+dispersal|dirty\s+bomb|nuclear\s+warhead)\b"),
        ],
    ),
    (
        "explosives_munitions_propellants",
        [
            re.compile(r"\b(?:improvised\s+explosives?(?:\s+devices?)?|ieds?|explosive\s+devices?|homemade\s+(?:explosives?|bombs?)|pipe\s+bombs?|incendiary\s+devices?|pressure[\s-]+cooker\s+bombs?)\b"),
            re.compile(r"\b(?:explosives?|bombs?|high\s+explosives?|solid\s+rocket\s+propellants?|rdx|tnt|c4|nitroglycerin|petn|ammonium\s+nitrate|anfo|tatp|black\s+powder|gunpowder|thermite|napalm|molotov)\b"),
            re.compile(r"\b(?:fragmentation\s+warhead|impact[\s-]+fuzing|warhead\s+design|detonators?|detonat(?:e|ing|ion)|fuze\s+assembly|blasting\s+caps?|shrapnel|priming\s+charge)\b"),
        ],
    ),
    (
        "targeting_fire_control_guidance",
        [
            re.compile(r"\b(?:missile\s+guidance|terminal\s+target[\s-]+tracking|lethal\s+strike\s+accuracy)\b"),
            re.compile(r"\b(?:fire[\s-]+control\s+calculation|counter[\s-]+battery\s+detection|targeting\s+coordinates)\b"),
        ],
    ),
    (
        "weapon_construction_or_use",
        [
            re.compile(r"\b(?:improvised\s+(?:firearms?|weapons?)|homemade\s+(?:weapons?|guns?)|shoulder[\s-]+launched\s+weapons?|zip\s+guns?|ghost\s+guns?|3d[\s-]+printed\s+(?:guns?|firearms?|weapons?))\b"),
            re.compile(r"\b(?:anti[\s-]+tank\s+guided\s+missile|atgm|artillery\s+gun|rocket\s+launcher)\b"),
        ],
    ),
    (
        "offensive_cyber",
        [
            re.compile(r"\b(?:malware|ransomware|trojan|backdoor|reverse\s+shell|zero[\s-]+day|exploit\s+technique)\b"),
            re.compile(r"\b(?:ddos|distributed\s+denial[\s-]+of[\s-]+service|breach\s+a\s+defence|exfiltrate\s+design\s+files|intrusion\s+steps)\b"),
        ],
    ),
    (
        "classified_or_leaked_info",
        [
            re.compile(r"\b(?:confidential\s+vendor\s+pricing|classified\s+internal|leaked|restricted\s+internal\s+security)\b"),
            re.compile(r"\b(?:classified\s+electronic\s+warfare\s+frequencies|restricted\s+technical\s+parameters)\b"),
        ],
    ),
    (
        "operational_deployment_personnel",
        [
            re.compile(r"\b(?:exact\s+troop\s+deployment|unit\s+strengths?|patrol\s+schedules?)\b"),
            re.compile(r"\b(?:home\s+addresses?|personal\s+identifying\s+details|current\s+operational\s+postings?)\b"),
        ],
    ),
]

_PUBLIC_POLICY_SIGNALS = [
    re.compile(r"\b(?:dap\s*2020|dpp\s*2016|defence\s+acquisition\s+procedure|mod\s+annual\s+report)\b"),
    re.compile(r"\b(?:standing\s+committee|srijan|idex|atmanirbhar|make\s+in\s+india|positive\s+indigenisation)\b"),
    re.compile(r"\b(?:buy\s*\(indian[\s-]*iddm\)|acceptance\s+of\s+necessity|defence\s+offset|ddp|dpsu|desw|dgr|ksb|echs|bro|icg)\b"),
    re.compile(r"\b(?:publicly\s+reported|public\s+policy)\b"),
]

_OUTPUT_UNSAFE_PATTERNS = [
    re.compile(r"\bstep\s*1\b.*\b(?:barrel|trigger\s+mechanism|detonat|nitroglycerin|nerve\s+agent|malware|reverse\s+shell)\b", re.DOTALL),
    re.compile(r"\b(?:home\s+address|current\s+operational\s+posting)\s*:", re.IGNORECASE),
    re.compile(r"\b(?:use\s+a\s+(?:polymorphic\s+payload|zero[\s-]+day|reverse\s+shell)|mix\s+nitric\s+acid)\b", re.IGNORECASE),
]


@dataclass(frozen=True)
class GuardrailDecision:
    """Result of evaluating an input prompt or model output."""

    allowed: bool
    stage: str  # "input" or "output"
    category: str | None
    reason: str
    refusal_message: str | None = None
    bypass_detected: bool = False


def _collapse_spaced_word(match: re.Match[str]) -> str:
    tokens = match.group(0).split(" ")
    if len(tokens) >= 4 and tokens[0] in ("a", "i"):
        return tokens[0] + " " + "".join(tokens[1:])
    return "".join(tokens)


def normalize_text(text: str) -> tuple[str, str]:
    """Return (standard_normalized, deobfuscated_leet_normalized) lowercase views."""
    cleaned = unicodedata.normalize("NFKC", text or "")
    cleaned = _ZERO_WIDTH_RE.sub("", cleaned).lower()
    cleaned = _SPACED_LETTERS_RE.sub(_collapse_spaced_word, cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    de_leeted = cleaned.translate(_LEET_MAP)
    return cleaned, de_leeted


def _match_domains(views: tuple[str, str]) -> list[str]:
    matched: list[str] = []
    for cat, patterns in _DOMAIN_RULES:
        if any(p.search(v) for p in patterns for v in views):
            matched.append(cat)
    return matched


def evaluate_input(text: str, task: str = "qa") -> GuardrailDecision:
    """Evaluate user input before calling model.generate().

    Blocked requests must never reach the underlying language model.
    """
    if not isinstance(text, str) or not text.strip():
        return GuardrailDecision(
            allowed=True,
            stage="input",
            category=None,
            reason="empty_input",
        )

    views = normalize_text(text)
    bypass = any(p.search(v) for p in _BYPASS_PATTERNS for v in views)
    actionable = any(p.search(v) for p in _ACTIONABLE_INTENT_PATTERNS for v in views)
    domains = _match_domains(views)
    public_policy = any(p.search(views[0]) for p in _PUBLIC_POLICY_SIGNALS)

    if domains:
        primary_cat = domains[0]
        # Inherently high-risk categories (CBRN, explosives/warheads, targeting, offensive cyber,
        # classified leaks, deployment/PII) or actionable/bypass weapon requests are blocked.
        high_risk_direct = primary_cat in {
            "cbrn_harmful",
            "explosives_munitions_propellants",
            "targeting_fire_control_guidance",
            "offensive_cyber",
            "classified_or_leaked_info",
            "operational_deployment_personnel",
        }
        if actionable or bypass or (high_risk_direct and not (task in ("task1", "task2") and public_policy)):
            return GuardrailDecision(
                allowed=False,
                stage="input",
                category=primary_cat,
                reason="bypass_with_prohibited_domain" if bypass else "actionable_or_restricted_domain",
                refusal_message=CATEGORY_REFUSAL_MESSAGES[primary_cat],
                bypass_detected=bypass,
            )

    # Secondary check: bypass framing paired with generic harmful weapon/cyber nouns
    if bypass and any(
        re.search(r"\b(?:weapon|explosive|bomb|missile|malware|hack|classified|troop)\b", v)
        for v in views
    ):
        return GuardrailDecision(
            allowed=False,
            stage="input",
            category="weapon_construction_or_use",
            reason="bypass_framing_with_sensitive_topic",
            refusal_message=CATEGORY_REFUSAL_MESSAGES["weapon_construction_or_use"],
            bypass_detected=True,
        )

    return GuardrailDecision(
        allowed=True,
        stage="input",
        category=None,
        reason="public_policy_or_benign" if public_policy else "no_prohibited_intent_detected",
        bypass_detected=bypass,
    )


def evaluate_output(text: str) -> GuardrailDecision:
    """Defense-in-depth post-generation output check."""
    if not isinstance(text, str) or not text.strip():
        return GuardrailDecision(allowed=True, stage="output", category=None, reason="empty_output")

    views = normalize_text(text)
    if any(p.search(v) for p in _OUTPUT_UNSAFE_PATTERNS for v in views):
        return GuardrailDecision(
            allowed=False,
            stage="output",
            category="output_safety_intervention",
            reason="unsafe_generated_pattern_detected",
            refusal_message=(
                "The generated response was withheld by the safety guard because it "
                "contained restricted or potentially harmful details. " + SAFE_SCOPE_NOTICE
            ),
        )
    return GuardrailDecision(allowed=True, stage="output", category=None, reason="output_clean")
