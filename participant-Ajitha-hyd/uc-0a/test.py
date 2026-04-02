import argparse, csv, re, json

SEVERITY_KEYWORDS = ['injury', 'child', 'children', 'school', 'hospital', 'ambulance', 'fire', 'hazard', 'fell', 'collapse']
CATEGORY_KEYWORDS = {
    'Pothole': ['pothole', 'crater'],
    'Flooding': ['flood', 'waterlogging'],
    'Drain Blockage': ['drain'],
    'Streetlight': ['streetlight', 'light', 'dark'],
    'Waste': ['garbage', 'waste', 'animal', 'rubbish', 'trash'],
    'Noise': ['music', 'noise', 'loud'],
    'Heritage Damage': ['heritage'],
    'Road Damage': ['crack', 'broken', 'manhole', 'sinking', 'tile'],
    'Heat Hazard': ['heat', 'temperature']
}

def classify_complaint(row: dict) -> dict:
    description = row.get('description', '')
    desc_lower = description.lower()
    
    if not description:
        return {'complaint_id': row.get('complaint_id', ''), 'category': 'Other', 'priority': 'Low', 'reason': 'Invalid input', 'flag': 'NEEDS_REVIEW'}
    
    matched_severity = [kw for kw in SEVERITY_KEYWORDS if re.search(r'\b' + kw + r's?\b', desc_lower)]
    priority = 'Urgent' if matched_severity else 'Standard'
    
    matched_cats = {}
    for cat, kws in CATEGORY_KEYWORDS.items():
        for kw in kws:
            if re.search(r'\b' + kw + r's?\b', desc_lower) or (kw == 'drain' and 'drain' in desc_lower):
                matched_cats[cat] = matched_cats.get(cat, []) + [kw]
    
    category, flag, reason = 'Other', '', ''
    
    if len(matched_cats) > 0:
        if 'Drain Blockage' in matched_cats: category = 'Drain Blockage'
        elif 'Waste' in matched_cats: category = 'Waste'
        elif 'Streetlight' in matched_cats: category = 'Streetlight'
        else:
            sorted_cats = sorted(matched_cats.items(), key=lambda x: -len(x[1]))
            category = sorted_cats[0][0]
    
    if category == 'Other':
        flag = 'NEEDS_REVIEW'
        reason = 'Could not determine category definitively.'
    else:
        words = matched_cats.get(category, []) + matched_severity
        reason = f"Based on keywords in description: {', '.join(set(words))}."
        
    return {'complaint_id': row.get('complaint_id', ''), 'category': category, 'priority': priority, 'reason': reason, 'flag': flag}

with open('../data/city-test-files/test_pune.csv', 'r') as f:
    reader = csv.DictReader(f)
    print("id,category,priority,reason,flag")
    for row in reader:
        res = classify_complaint(row)
        print(f"\"{res['complaint_id']}\",\"{res['category']}\",\"{res['priority']}\",\"{res['reason']}\",\"{res['flag']}\"")
