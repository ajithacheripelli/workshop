"""
UC-0A — Complaint Classifier
Built according to the RICE prompt in agents.md and skills.md.
"""
import argparse
import csv
import re
import os

# Allowed categories matching the RICE enforcement schema exactly
CATEGORIES = [
    "Pothole", "Flooding", "Streetlight", "Waste", "Noise",
    "Road Damage", "Heritage Damage", "Heat Hazard", "Drain Blockage", "Other"
]

# Severity keywords that trigger Urgent
SEVERITY_KEYWORDS = ["injury", "child", "school", "hospital", "ambulance", "fire", "hazard", "fell", "collapse"]

# Simple keyword mappings to categorize complaints correctly
CATEGORY_KEYWORDS = {
    "Pothole": ["pothole", "crater"],
    "Flooding": ["flood", "waterlog"],
    "Drain Blockage": ["drain blocked", "drain", "sewer", "clog"],
    "Streetlight": ["streetlight", "light", "dark"],
    "Waste": ["garbage", "waste", "animal", "rubbish", "trash", "dump"],
    "Noise": ["music", "noise", "loud", "party"],
    "Heritage Damage": ["heritage", "monument"],
    "Road Damage": ["crack", "broken", "manhole", "sinking", "tile", "uneven"],
    "Heat Hazard": ["heat", "temperature", "sun"]
}


def classify_complaint(row: dict) -> dict:
    """
    Classify a single complaint row based on rules defined in skills.md and agents.md.
    Returns: dict with keys: complaint_id, category, priority, reason, flag
    """
    description = row.get("description", "")
    desc_lower = description.lower()
    
    # Error Handling for empty inputs
    if not description or description.isspace():
        return {
            "complaint_id": row.get("complaint_id", "UNKNOWN"),
            "category": "Other",
            "priority": "Low",
            "reason": "The description provided was empty or invalid.",
            "flag": "NEEDS_REVIEW"
        }
    
    # 1. Determine Priority
    # Rule: Priority must be Urgent if description contains specific severity keywords
    matched_severity = []
    for kw in SEVERITY_KEYWORDS:
        if re.search(r'\b' + kw, desc_lower):
            matched_severity.append(kw)
            
    priority = "Urgent" if matched_severity else "Standard"
    
    # 2. Determine Category
    matched_cats = {}
    for cat, kws in CATEGORY_KEYWORDS.items():
        for kw in kws:
            # Match word boundaries for accurate keyword spotting
            if re.search(r'\b' + kw, desc_lower):
                matched_cats[cat] = matched_cats.get(cat, []) + [kw]
    
    category = "Other"
    flag = ""
    reason = ""
    
    # Resolve categorization logic based on matches
    if len(matched_cats) > 0:
        # Precedence for more specific categories if overlapping
        if "Drain Blockage" in matched_cats and "Flooding" in matched_cats:
            category = "Drain Blockage"
        elif "Heritage Damage" in matched_cats:
            category = "Heritage Damage" 
        elif "Streetlight" in matched_cats:
            category = "Streetlight"
        elif "Waste" in matched_cats:
            category = "Waste"
        else:
            # Pick the one with the most keyword matches
            sorted_cats = sorted(matched_cats.items(), key=lambda x: -len(x[1]))
            category = sorted_cats[0][0]
    
    # 3. Handle Ambiguity & Fallback
    # Rule: If category cannot be determined, output Other and NEEDS_REVIEW
    if category == "Other":
        flag = "NEEDS_REVIEW"
        reason = "Category could not be definitively determined from the description alone."
    else:
        # Rule: Every output row must include a reason field citing specific words
        used_words = set(matched_cats.get(category, []) + matched_severity)
        reason = f"Classified as this category because the description explicitly mentions: {', '.join(used_words)}."
        
    return {
        "complaint_id": row.get("complaint_id", "UNKNOWN"),
        "category": category,
        "priority": priority,
        "reason": reason,
        "flag": flag
    }


def batch_classify(input_path: str, output_path: str):
    """
    Read input CSV, classify each row, write results CSV.
    Must flag nulls, not crash on bad rows, and produce output even if some rows fail.
    """
    if not os.path.exists(input_path):
        print(f"Error: Input file {input_path} not found.")
        return
        
    results = []
    
    with open(input_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                classified_row = classify_complaint(row)
                results.append(classified_row)
            except Exception as e:
                # Do not crash on bad rows
                print(f"Warning: Failed to process row {row.get('complaint_id', '')}: {e}")
                results.append({
                    "complaint_id": row.get("complaint_id", "UNKNOWN"),
                    "category": "Other",
                    "priority": "Low",
                    "reason": f"System error during classification: {str(e)}",
                    "flag": "NEEDS_REVIEW"
                })
                
    if not results:
        print("No results to write.")
        return
        
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=["complaint_id", "category", "priority", "reason", "flag"])
        writer.writeheader()
        writer.writerows(results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UC-0A Complaint Classifier")
    parser.add_argument("--input",  required=True, help="Path to test_[city].csv")
    parser.add_argument("--output", required=True, help="Path to write results CSV")
    args = parser.parse_args()
    batch_classify(args.input, args.output)
    print(f"Done. {os.path.basename(args.output)} has been created successfully.")
