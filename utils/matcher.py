# utils/matcher.py

from typing import List, Dict
import numpy as np

TECHNICAL_SKILLS = [
    "python", "r", "sql", "excel", "erp", "sap", "oracle", "data analysis",
    "analytics", "reporting", "risk management", "project management"
]

SOFT_SKILLS = [
    "communication", "collaboration", "leadership", "decision making",
    "negotiation", "initiative", "organization", "stakeholder management"
]

TOOLS_SKILLS = [
    "excel", "power bi", "tableau", "erp", "sap", "oracle"
]

DOMAIN_SKILLS = [
    "compliance", "regulations", "governance", "policy", "government relations"
]

ALL_SKILLS = list(set(TECHNICAL_SKILLS + SOFT_SKILLS + TOOLS_SKILLS + DOMAIN_SKILLS))


def _extract_skills(text: str, skill_list: List[str]) -> List[str]:
    t = text.lower()
    return sorted({s for s in skill_list if s in t})


def categorize_skills(jd_text: str, cv_text: str) -> Dict:
    jd_tech = _extract_skills(jd_text, TECHNICAL_SKILLS)
    jd_soft = _extract_skills(jd_text, SOFT_SKILLS)
    jd_tools = _extract_skills(jd_text, TOOLS_SKILLS)
    jd_domain = _extract_skills(jd_text, DOMAIN_SKILLS)

    cv_tech = _extract_skills(cv_text, TECHNICAL_SKILLS)
    cv_soft = _extract_skills(cv_text, SOFT_SKILLS)
    cv_tools = _extract_skills(cv_text, TOOLS_SKILLS)
    cv_domain = _extract_skills(cv_text, DOMAIN_SKILLS)

    def coverage(jd_list, cv_list):
        total = len(jd_list) or 1
        matched = [s for s in jd_list if s in cv_list]
        missing = [s for s in jd_list if s not in cv_list]
        pct = round(len(matched) / total * 100, 1)
        return {
            "jd": jd_list,
            "cv": cv_list,
            "matched": matched,
            "missing": missing,
            "coverage_pct": pct,
        }

    return {
        "technical": coverage(jd_tech, cv_tech),
        "soft": coverage(jd_soft, cv_soft),
        "tools": coverage(jd_tools, cv_tools),
        "domain": coverage(jd_domain, cv_domain),
    }


def compute_requirement_coverage(jd_requirements: List[str], cv_text: str) -> List[Dict]:
    cv_lower = cv_text.lower()
    rows = []
    for req in jd_requirements:
        r_lower = req.lower()
        found = r_lower.split()[0] in cv_lower or any(w in cv_lower for w in r_lower.split())
        score = 85 if found else 0
        rows.append({
            "requirement": req,
            "covered": found,
            "score": score,
            "notes": "Strong alignment" if found else "Not clearly mentioned",
        })
    return rows


def compute_cv_strength_breakdown(cv_text: str, cat_data: Dict) -> Dict:
    length_score = min(len(cv_text.split()) / 800, 1.0)

    def pct(cat):
        return cat_data[cat]["coverage_pct"] / 100

    tech = pct("technical")
    soft = pct("soft")
    tools = pct("tools")
    domain = pct("domain")

    strength = (
        tech * 0.35 +
        soft * 0.25 +
        domain * 0.20 +
        tools * 0.10 +
        length_score * 0.10
    )

    total_pct = int(round(strength * 100))
    if total_pct >= 80:
        label = "Strong"
        color = "green"
    elif total_pct >= 60:
        label = "Moderate"
        color = "orange"
    else:
        label = "Needs Improvement"
        color = "red"

    return {
        "overall": total_pct,
        "label": label,
        "color": color,
        "technical": int(round(tech * 100)),
        "soft": int(round(soft * 100)),
        "tools": int(round(tools * 100)),
        "domain": int(round(domain * 100)),
        "length": int(round(length_score * 100)),
    }


def severity_buckets(missing_skills: List[str]) -> Dict:
    critical = []
    important = []
    minor = []

    for s in missing_skills:
        if s in ["compliance", "regulations", "erp", "governance"]:
            critical.append(s)
        elif s in ["negotiation", "decision making", "initiative"]:
            important.append(s)
        else:
            minor.append(s)

    return {
        "critical": sorted(set(critical)),
        "important": sorted(set(important)),
        "minor": sorted(set(minor)),
    }
