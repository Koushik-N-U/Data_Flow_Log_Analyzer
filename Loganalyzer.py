import requests
import json
import re
from collections import defaultdict

# --- CONFIGURATION ---
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3"
ALERT_FILE = "sample_logs.txt"

# --- STEP 1: LOAD LOGS ---
def load_logs(file_path):
    with open(file_path, "r") as f:
        return [line.strip() for line in f if line.strip()]

# --- STEP 2: EXTRACT IP ---
def extract_ip(log_line):
    match = re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", log_line)
    return match.group(0) if match else "unknown"

# --- STEP 3: GROUP BY IP ---
def group_logs_by_ip(logs):
    groups = defaultdict(list)
    for log in logs:
        ip = extract_ip(log)
        groups[ip].append(log)
    return groups

# --- STEP 4: DETECTION LAYER (NEW) ---
def detect_suspicious(log_group):
    for log in log_group:

        if "Brute Force" in log or "SSH" in log:
            return "ssh_brute_force"

        if "RDP" in log or "3389" in log:
            return "suspicious_rdp_activity"

        if "DNS" in log or "amplification" in log:
            return "possible_dns_attack"

        if "SEVERITY: HIGH" in log:
            return "high_severity_event"

        # detect high volume attempts
        match = re.search(r"COUNT:\s*(\d+)", log)
        if match:
            count = int(match.group(1))
            if count > 100:
                return "high_volume_attack"

    return "normal"

# --- STEP 5: CALL LLM (UPDATED) ---
def analyze_with_llm(ip, log_group, detection):
    prompt = f"""
You are a cybersecurity analyst.

Detection trigger: {detection}

Analyze the following logs from IP: {ip}

Logs:
{chr(10).join(log_group)}

Return ONLY valid JSON:

{{
  "summary": "what happened",
  "attack_type": "type of attack",
  "risk_level": "low | medium | high",
  "confidence": "low | medium | high",
  "why": "reasoning",
  "recommended_actions": ["action1", "action2"]
}}
"""

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": "You are an expert cybersecurity analyst."},
            {"role": "user", "content": prompt}
        ],
        "stream": False
    }

    response = requests.post(OLLAMA_URL, json=payload)

    try:
        content = response.json()["message"]["content"]
        return content
    except Exception:
        return f"Error parsing response: {response.text}"

# --- MAIN PIPELINE ---
def main():
    logs = load_logs(ALERT_FILE)
    grouped_logs = group_logs_by_ip(logs)

    for ip, log_group in grouped_logs.items():
        print("=" * 60)
        print(f"🔍 Analyzing events for IP: {ip}")

        detection = detect_suspicious(log_group)

        if detection != "normal":
            print(f"⚠️ Detection Triggered: {detection}")

            result = analyze_with_llm(ip, log_group, detection)
            print(result)

        else:
            print("No significant activity detected.")

if __name__ == "__main__":
    main()