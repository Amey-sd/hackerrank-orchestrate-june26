import os
import json
import pandas as pd
import google.generativeai as genai
from pathlib import Path
import time
from dotenv import load_dotenv
import PIL.Image

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY") 
genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-3.1-flash-lite')

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "dataset"

# Load Rules once
REQS_DF = pd.read_csv(DATA_DIR / "evidence_requirements.csv")

def get_object_specific_parts(obj_type):
    parts = {
        "car": "front_bumper, rear_bumper, door, hood, windshield, side_mirror, headlight, taillight, fender, quarter_panel, body, unknown",
        "laptop": "screen, keyboard, trackpad, hinge, lid, corner, port, base, body, unknown",
        "package": "box, package_corner, package_side, seal, label, contents, item, unknown"
    }
    return parts.get(obj_type, "unknown")

def process_single_claim(row, history_context):
    image_paths = [DATA_DIR / p.strip() for p in row['image_paths'].split(';')]
    images = [PIL.Image.open(p) for p in image_paths if p.exists()]
    
    # Identify unique image IDs for the AI to reference
    img_ids = [Path(p).stem for p in row['image_paths'].split(';')]
    
    prompt = f"""
    ROLE: Forensic Insurance Auditor.
    
    CLAIM: "{row['user_claim']}"
    OBJECT: {row['claim_object']}
    IMAGE IDs: {img_ids}

    CRITICAL CONSISTENCY CHECK:
    1. **Identity Verification**: Compare ALL images. Are they photos of the SAME {row['claim_object']}? 
       - Check for matching color, unique scratches, stickers, background context, or license plates.
       - If they look like different objects (e.g., two different silver cars), you MUST flag 'claim_mismatch'.
    2. **Damage Verification**: Does the damage appear in the same location across images?
    3. **Evidence Sufficiency**: Do these images provide enough info to confirm the claim?

    RISK FLAGS: If you suspect a mismatch or reuse of old photos, include 'claim_mismatch' or 'possible_manipulation'.

    RETURN JSON:
    {{
      "evidence_standard_met": bool,
      "risk_flags": "none or semicolon-sep",
      "issue_type": "allowed_value",
      "object_part": "allowed_value",
      "claim_status": "supported|contradicted|not_enough_information",
      "claim_status_justification": "Explain if images are consistent. E.g. 'All images show the same laptop with matching serial/stickers.'",
      "supporting_image_ids": "IDs that prove the claim",
      "severity": "low|medium|high|none"
    }}
    """

    response = model.generate_content([prompt] + images)
    try:
        raw_text = response.text.strip().split('```json')[-1].split('```')[0].strip()
        return json.loads(raw_text)
    except:
        return {"claim_status": "not_enough_information", "issue_type": "unknown"}

def run_analysis(input_csv_name, output_csv_path):
    claims = pd.read_csv(DATA_DIR / input_csv_name)
    history = pd.read_csv(DATA_DIR / "user_history.csv")
    results = []

    for _, row in claims.iterrows():
        print(f"Auditing claim for {row['user_id']}...")
        user_hist = history[history['user_id'] == row['user_id']].to_dict('records')
        hist_str = f"Past: {user_hist[0]['past_claim_count']}, Rejections: {user_hist[0]['rejected_claim']}" if user_hist else "New"
        
        analysis = process_single_claim(row, hist_str)
        
        # Inject risk_flags based on history if the model missed it
        if user_hist and user_hist[0]['rejected_claim'] > 3:
            flags = analysis.get('risk_flags', 'none')
            if 'user_history_risk' not in flags:
                analysis['risk_flags'] = 'user_history_risk' if flags == 'none' else f"{flags};user_history_risk"

        results.append({
            "user_id": row['user_id'],
            "image_paths": row['image_paths'],
            "user_claim": row['user_claim'],
            "claim_object": row['claim_object'],
            "evidence_standard_met": str(analysis.get('evidence_standard_met', False)).lower(),
            "evidence_standard_met_reason": analysis.get('evidence_standard_met_reason', ""),
            "risk_flags": analysis.get('risk_flags', 'none'),
            "issue_type": analysis.get('issue_type', 'unknown'),
            "object_part": analysis.get('object_part', 'unknown'),
            "claim_status": analysis.get('claim_status', 'not_enough_information'),
            "claim_status_justification": analysis.get('claim_status_justification', ""),
            "supporting_image_ids": analysis.get('supporting_image_ids', 'none'),
            "valid_image": str(analysis.get('valid_image', False)).lower(),
            "severity": analysis.get('severity', 'unknown')
        })
        time.sleep(4) # Rate limit check

    pd.DataFrame(results).to_csv(output_csv_path, index=False)

if __name__ == "__main__":
    run_analysis("claims.csv", BASE_DIR / "output.csv")