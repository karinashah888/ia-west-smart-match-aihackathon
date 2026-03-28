"""Template-driven outreach generation with mood-aware voice presets."""

from __future__ import annotations

from typing import Dict


TONE_GUIDE = {
    "professional": {
        "opening": "I hope you're doing well.",
        "closing": "Thank you for considering this collaboration.",
        "style": "polished and concise",
    },
    "supportive": {
        "opening": "I hope your week is going well.",
        "closing": "We'd love to make this easy and valuable for your students.",
        "style": "warm and encouraging",
    },
    "energetic": {
        "opening": "I hope you're having a great week.",
        "closing": "This could be a high-energy collaboration with real student excitement.",
        "style": "upbeat and momentum-driven",
    },
    "warm": {
        "opening": "I hope you're well.",
        "closing": "We'd be excited to build this together.",
        "style": "relationship-first and approachable",
    },
    "academic": {
        "opening": "I hope the term is going smoothly.",
        "closing": "We would welcome the chance to contribute thoughtfully to the learning experience.",
        "style": "formal and evidence-oriented",
    },
}


def _tone(tone: str) -> dict:
    return TONE_GUIDE.get(tone, TONE_GUIDE["professional"])


def generate_outreach_bundle(opportunity: dict, volunteer: dict, settings: Dict[str, object]) -> Dict[str, Dict[str, str]]:
    tone = _tone(str(settings.get("tone", "professional")))
    short_mode = settings.get("length", "Concise") == "Concise"
    short_line = "A quick outreach note is below for easy review." if short_mode else "A fuller draft is below to make live demo editing easy."
    role = opportunity.get("roles_text", "volunteer support")
    audience = opportunity.get("audience", "students")

    organizer_subject = f'Potential IA West volunteer support for {opportunity["name"]}'
    organizer_body = (
        f'{tone["opening"]}\n\n'
        f"I’m reaching out from IA West with a possible volunteer match for {opportunity['name']}. "
        f"{volunteer['name']} ({volunteer['title']} at {volunteer['company']}) appears to be a strong fit for {role}, "
        f"based on expertise in {volunteer['expertise_tags']} and regional alignment with {opportunity['region']}.\n\n"
        f"{short_line} If helpful, we can coordinate an introduction and tailor the volunteer role to your event format and student needs.\n\n"
        f"{tone['closing']}\n\nBest,\nIA West Smart Match"
    )

    volunteer_subject = f'Opportunity match: {opportunity["name"]}'
    volunteer_body = (
        f'{tone["opening"]}\n\n'
        f"We found a strong volunteer opportunity match for you: {opportunity['name']}. "
        f"The opportunity is best suited for {role}, reaches {audience}, and scored highly on topic relevance and impact potential.\n\n"
        f"Why we think it fits:\n"
        f"- Region: {opportunity['region']}\n"
        f"- Format: {opportunity['mode']}\n"
        f"- Impact potential: {int(opportunity['student_interest_signal'] * 100)} student-interest proxy\n\n"
        f"If you're interested, we can draft the introduction and next steps for you.\n\n"
        f"{tone['closing']}\n\nBest,\nIA West Smart Match"
    )

    student_subject = f'Keep the momentum going after {opportunity["name"]}'
    student_body = (
        f"Thanks again for participating in {opportunity['name']}. "
        f"If you enjoyed connecting with industry professionals, IA West would love to invite you into the next step of the pathway: "
        f"chapter events, mentorship, and student membership. We can share the next event in your region and help you stay involved."
    )

    mentorship_subject = f'Next-step mentorship follow-up for {opportunity["name"]}'
    mentorship_body = (
        f"Thanks for engaging with IA West and our student community. "
        f"Based on your interest in {volunteer['expertise_tags']}, we think a lightweight mentorship follow-up could be valuable. "
        f"We can coordinate a short Q&A, office-hours style session, or a student member introduction."
    )

    return {
        "Organizer outreach email": {"subject": organizer_subject, "body": organizer_body},
        "Volunteer invitation email": {"subject": volunteer_subject, "body": volunteer_body},
        "Student follow-up invitation": {"subject": student_subject, "body": student_body},
        "Mentorship follow-up": {"subject": mentorship_subject, "body": mentorship_body},
    }
