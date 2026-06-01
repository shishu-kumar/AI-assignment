import csv
import json
import requests
import os
import sys

sys.path.append(os.path.abspath(".."))

from llm import ask


def classify_claim(claim_text):
    prompt = f"""
Return ONLY valid JSON:

claim_type: motor / property / liability / unknown
tone: calm / frustrated / urgent / unclear
legal_action: yes / no

Claim:
{claim_text}
"""
    response = ask(
        [
            {
                "role": "system",
                "content" : "You are an insurance classification assistant"
            },
            {
              "role":"user",
              "content":prompt  
            }
        ]
    )
    
    content = response.choices[0].message.content.strip()
    content = content.replace("```json","")
    content = content.replace("```","")
    content = content.strip()
    
    print("\n Raw Response:")
    print(content)
    
    return json.loads(content)
    

results = []

with open("claims.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)

    for row in reader:
        claim_id = row["claim_id"]
        claim_text = row["description"]

        try:
            classification = classify_claim(claim_text)
        except Exception as e:
            classification = {
                "claim_type": "unknown",
                "tone": "unclear",
                "legal_action": "no",
                "error": str(e)
            }

        record = {
            "claim_id": claim_id,
            "claim": claim_text,
            "classification": classification
        }

        # Ambiguous claim note
        if claim_id == "9":
            record["note"] = "Ambiguous claim handled as property + unclear tone"

        results.append(record)




with open("classified_claims.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print("Done ✔ Output saved to", "classified_claims")