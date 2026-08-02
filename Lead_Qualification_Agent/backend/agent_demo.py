"""
agent_demo.py — Runs the Lead Qualification Agent on 5–10 real examples
and saves the results to agent_demo_results.json and agent_demo_results.csv.

This script demonstrates the full agent pipeline WITHOUT needing the web UI:
  1. Takes lead details as input (from DEMO_LEADS below)
  2. Scores each lead on fit and intent
  3. Classifies them into HOT / WARM / COLD tiers
  4. Provides a rationale for each score
  5. Ranks and outputs a summarised lead list

Usage:
    cd backend
    python agent_demo.py

Output files are saved in the project root:
    ../agent_demo_results.json   (machine-readable)
    ../agent_demo_results.csv    (human-readable, open in Excel/Sheets)
"""

import sys
import os
import json
import csv
from datetime import datetime

# Allow imports from the app package
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.scoring_service import PROFESSION_SCORES, GOAL_SCORES, TIMELINE_SCORES, CONCERN_SCORES, SERIOUSNESS_SCORES, classify_lead

# ── Demo Lead Input Data ───────────────────────────────────────────────────────
# These represent 10 realistic inbound leads with their qualification answers.
# In the live system, these answers come from the MCQ form (UI or API).
# Format: (name, email, phone, source, profession, goal, timeline, concern, seriousness)

DEMO_LEADS = [
    {
        "id": 1,
        "full_name": "Rahul Sharma",
        "email": "rahul.sharma@gmail.com",
        "mobile": "9876543210",
        "lead_source": "Meta Ads",
        "profession": "Working Professional",
        "primary_goal": "Get a Job",
        "start_timeline": "Immediately",
        "main_concern": "Job Opportunities",
        "seriousness_level": "Ready To Join",
        "notes": "Wants to switch from sales to digital marketing. Has 3 years work experience.",
    },
    {
        "id": 2,
        "full_name": "Anjali Singh",
        "email": "anjali.singh@outlook.com",
        "mobile": "9219876543",
        "lead_source": "Website Form",
        "profession": "Working Professional",
        "primary_goal": "Career Switch",
        "start_timeline": "Immediately",
        "main_concern": "Job Opportunities",
        "seriousness_level": "Ready To Join",
        "notes": "Currently in HR, wants to move into digital marketing. Very motivated.",
    },
    {
        "id": 3,
        "full_name": "Suresh Iyer",
        "email": "suresh.iyer@gmail.com",
        "mobile": "9321987654",
        "lead_source": "Google Ads",
        "profession": "Business Owner",
        "primary_goal": "Grow Business",
        "start_timeline": "Immediately",
        "main_concern": "Job Opportunities",
        "seriousness_level": "Ready To Join",
        "notes": "Runs a small retail shop. Wants to take business online and run own ads.",
    },
    {
        "id": 4,
        "full_name": "Priya Patel",
        "email": "priya.patel@yahoo.com",
        "mobile": "9823456781",
        "lead_source": "Google Ads",
        "profession": "Working Professional",
        "primary_goal": "Career Switch",
        "start_timeline": "Within 1 Month",
        "main_concern": "Job Opportunities",
        "seriousness_level": "Need Counseling",
        "notes": "Software professional, wants counseling before deciding.",
    },
    {
        "id": 5,
        "full_name": "Sanjay Malhotra",
        "email": "sanjay.malhotra@gmail.com",
        "mobile": "8754321098",
        "lead_source": "Meta Ads",
        "profession": "Working Professional",
        "primary_goal": "Get a Job",
        "start_timeline": "Immediately",
        "main_concern": "Job Opportunities",
        "seriousness_level": "Need Counseling",
        "notes": "Urgently wants a job change but wants one counseling call first.",
    },
    {
        "id": 6,
        "full_name": "Karthik Rajan",
        "email": "karthik.rajan@gmail.com",
        "mobile": "8976543210",
        "lead_source": "Google Ads",
        "profession": "Business Owner",
        "primary_goal": "Grow Business",
        "start_timeline": "Within 1 Month",
        "main_concern": "Job Opportunities",
        "seriousness_level": "Need Counseling",
        "notes": "E-commerce seller. Wants to understand ROI before committing.",
    },
    {
        "id": 7,
        "full_name": "Amit Verma",
        "email": "amit.verma92@gmail.com",
        "mobile": "9765432198",
        "lead_source": "Website Form",
        "profession": "Student",
        "primary_goal": "Get a Job",
        "start_timeline": "Within 1 Month",
        "main_concern": "Course Fees",
        "seriousness_level": "Need Counseling",
        "notes": "Final year student. Strong goal but concerned about fees — EMI candidate.",
    },
    {
        "id": 8,
        "full_name": "Deepa Menon",
        "email": "deepa.menon@gmail.com",
        "mobile": "9087654321",
        "lead_source": "WhatsApp Inquiry",
        "profession": "Working Professional",
        "primary_goal": "Career Switch",
        "start_timeline": "Within 3 Months",
        "main_concern": "Time Availability",
        "seriousness_level": "Comparing Institutes",
        "notes": "Comparing 3 institutes. Has time constraints. Needs schedule flexibility.",
    },
    {
        "id": 9,
        "full_name": "Rohit Gupta",
        "email": "rohit.gupta@gmail.com",
        "mobile": "9543219876",
        "lead_source": "Phone Inquiry",
        "profession": "Freelancer",
        "primary_goal": "Start Freelancing",
        "start_timeline": "Within 3 Months",
        "main_concern": "Course Fees",
        "seriousness_level": "Comparing Institutes",
        "notes": "Graphic designer wants to add digital marketing to services. Budget-conscious.",
    },
    {
        "id": 10,
        "full_name": "Arjun Mehta",
        "email": "arjun.mehta@outlook.com",
        "mobile": "8310987654",
        "lead_source": "WhatsApp Inquiry",
        "profession": "Freelancer",
        "primary_goal": "Start Freelancing",
        "start_timeline": "Just Exploring",
        "main_concern": "Need More Information",
        "seriousness_level": "Just Browsing",
        "notes": "Very early stage. No urgency. Just researching options casually.",
    },
]


# ── Scoring Logic (mirrors scoring_service.py exactly) ─────────────────────────

def compute_score(lead: dict) -> dict:
    """Compute score for a single lead and return full breakdown."""
    profession_score  = PROFESSION_SCORES.get(lead["profession"], 0)
    goal_score        = GOAL_SCORES.get(lead["primary_goal"], 0)
    timeline_score    = TIMELINE_SCORES.get(lead["start_timeline"], 0)
    concern_score     = CONCERN_SCORES.get(lead["main_concern"], 0)
    seriousness_score = SERIOUSNESS_SCORES.get(lead["seriousness_level"], 0)

    total = profession_score + goal_score + timeline_score + concern_score + seriousness_score
    tier  = classify_lead(total)

    return {
        "profession_score":  profession_score,
        "goal_score":        goal_score,
        "timeline_score":    timeline_score,
        "concern_score":     concern_score,
        "seriousness_score": seriousness_score,
        "total_score":       total,
        "tier":              tier,
    }


def suggest_action(tier: str, lead: dict) -> str:
    """Generate a specific next action based on tier and lead profile."""
    name = lead["full_name"].split()[0]
    if tier == "HOT":
        if lead["seriousness_level"] == "Ready To Join":
            return f"Call {name} within 1 hour — likely to enroll today. Offer enrollment slot directly."
        else:
            return f"Schedule counseling call with {name} today — one session should convert."
    elif tier == "WARM":
        if lead["main_concern"] == "Course Fees":
            return f"Send EMI/scholarship details to {name}. Follow up within 48 hours."
        elif lead["main_concern"] == "Time Availability":
            return f"Share weekend/evening batch schedule with {name}. Call within 1 week."
        else:
            return f"Add {name} to nurture sequence. Email course brochure + testimonials. Call in 1 week."
    else:
        return f"Add {name} to monthly drip campaign. Low-touch, long-term nurture."


def build_rationale(lead: dict, scores: dict) -> str:
    """Build a human-readable rationale for the score."""
    parts = []
    tier = scores["tier"]

    if scores["seriousness_score"] >= 30:
        parts.append("ready to join (max seriousness)")
    elif scores["seriousness_score"] >= 20:
        parts.append("needs counseling (high seriousness)")
    else:
        parts.append("low seriousness")

    if scores["timeline_score"] >= 30:
        parts.append("immediate timeline (max urgency)")
    elif scores["timeline_score"] >= 20:
        parts.append("1-month timeline")
    else:
        parts.append("low urgency")

    if scores["goal_score"] >= 30:
        parts.append("job-seeker goal (max goal score)")
    elif scores["goal_score"] >= 25:
        parts.append("career switch goal")

    if lead["main_concern"] == "Job Opportunities":
        parts.append("aligned with our placement offering")
    elif lead["main_concern"] == "Course Fees":
        parts.append("price-sensitive — needs EMI info")

    return f"{tier} lead: {'; '.join(parts)}. Score: {scores['total_score']}/130."


# ── Run Agent ─────────────────────────────────────────────────────────────────

def run_agent():
    print("\n" + "═" * 70)
    print("  DigitalUdaan — Lead Qualification Agent Demo")
    print(f"  Running on {len(DEMO_LEADS)} real leads at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("═" * 70 + "\n")

    results = []

    for lead in DEMO_LEADS:
        scores   = compute_score(lead)
        action   = suggest_action(scores["tier"], lead)
        rationale = build_rationale(lead, scores)

        result = {
            **lead,
            **scores,
            "suggested_next_action": action,
            "rationale": rationale,
        }
        results.append(result)

    # Sort by score descending (rank 1 = highest priority)
    results.sort(key=lambda x: x["total_score"], reverse=True)
    for i, r in enumerate(results):
        r["rank"] = i + 1

    # ── Print Summary ──────────────────────────────────────────────────────────
    print(f"{'RANK':<5} {'NAME':<20} {'SCORE':<8} {'TIER':<6} {'SOURCE':<20}")
    print("─" * 70)
    for r in results:
        tier_emoji = {"HOT": "🔴", "WARM": "🟡", "COLD": "🔵"}.get(r["tier"], "")
        print(f"  #{r['rank']:<4} {r['full_name']:<20} {r['total_score']}/130  {tier_emoji} {r['tier']:<5}  {r['lead_source']}")

    print("\n── Tier Breakdown ──")
    for tier in ["HOT", "WARM", "COLD"]:
        count = sum(1 for r in results if r["tier"] == tier)
        emoji = {"HOT": "🔴", "WARM": "🟡", "COLD": "🔵"}[tier]
        print(f"  {emoji} {tier}: {count} lead(s)")

    print("\n── Score Breakdown — Top 3 Leads ──")
    for r in results[:3]:
        print(f"\n  [{r['rank']}] {r['full_name']} ({r['tier']}, {r['total_score']}/130)")
        print(f"      Profession:  {r['profession']:<30} → {r['profession_score']} pts")
        print(f"      Goal:        {r['primary_goal']:<30} → {r['goal_score']} pts")
        print(f"      Timeline:    {r['start_timeline']:<30} → {r['timeline_score']} pts")
        print(f"      Concern:     {r['main_concern']:<30} → {r['concern_score']} pts")
        print(f"      Seriousness: {r['seriousness_level']:<30} → {r['seriousness_score']} pts")
        print(f"      Next Action: {r['suggested_next_action']}")
        print(f"      Rationale:   {r['rationale']}")

    # ── Save Results ──────────────────────────────────────────────────────────
    root_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

    # JSON output
    json_path = os.path.join(root_dir, "agent_demo_results.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({
            "run_timestamp": datetime.now().isoformat(),
            "total_leads": len(results),
            "tier_summary": {
                "HOT": sum(1 for r in results if r["tier"] == "HOT"),
                "WARM": sum(1 for r in results if r["tier"] == "WARM"),
                "COLD": sum(1 for r in results if r["tier"] == "COLD"),
            },
            "ranked_leads": results
        }, f, indent=2, ensure_ascii=False)

    # CSV output
    csv_path = os.path.join(root_dir, "agent_demo_results.csv")
    csv_fields = [
        "rank", "id", "full_name", "email", "mobile", "lead_source",
        "profession", "primary_goal", "start_timeline", "main_concern", "seriousness_level",
        "profession_score", "goal_score", "timeline_score", "concern_score", "seriousness_score",
        "total_score", "tier", "suggested_next_action", "rationale", "notes"
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=csv_fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(results)

    print(f"\n{'═' * 70}")
    print(f"  ✅ Results saved:")
    print(f"     JSON → {os.path.abspath(json_path)}")
    print(f"     CSV  → {os.path.abspath(csv_path)}")
    print("═" * 70 + "\n")


if __name__ == "__main__":
    run_agent()
