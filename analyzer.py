import requests
import json

# CONFIGURATION 
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3" 
ALERT_FILE = "sample_logs.txt"

def read_alert(filename):
    """Reads the raw security alert."""
    try:
        with open(filename, 'r') as f:
            return f.read().strip()
    except FileNotFoundError:
        print(f"Error: Could not find {filename}")
        return None

def explain_alert(alert_text):
    """Sends the alert to Ollama for a human-readable explanation."""
    
    # THE PROMPT
    prompt = f"""
    You are a helpeful Junior Security Intern. Explain things simply.
    
    Input Alert:
    {alert_text}
    
    Please provide your response in this EXACT format:
    
    ### 1. What Happened?
    [Explain the event in simple, non-technical English. No jargon.]
    
    ### 2. Risk Assessment
    [Rate as LOW, MEDIUM, or HIGH. Briefly explain why.]
    
    ### 3. Recommended Actions
    [List 2-3 specific steps the analyst should take immediately.]
    
    Keep the tone professional, calm, and actionable.
    """

    # Try the 'chat' endpoint first (more modern)
    url = "http://localhost:11434/api/chat"
    
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False
    }

    try:
        print("🤖 Sending alert to AI for analysis...")
        response = requests.post(url, json=payload)
        
        if response.status_code == 200:
            result = response.json()
            return result.get("message", {}).get("content", "No analysis generated.")
        elif response.status_code == 404:
            return f"Error 404: Model '{MODEL_NAME}' not found. Check 'ollama list' for the exact name."
        else:
            return f"Error: Ollama returned status code {response.status_code}. Response: {response.text}"
            
    except Exception as e:
        return f"Connection Error: {str(e)}"

def main():
    print("--- 🔒 Security Event Explainer ---")
    
    # 1. Get the raw data
    print(f"📂 Reading file: {ALERT_FILE}")
    alert_content = read_alert(ALERT_FILE)
    
    if not alert_content:
        print("❌ ERROR: Could not read the alert file. Check the filename and path.")
        return

    print(f"✅ File loaded. Length: {len(alert_content)} characters.")
    print(f"📝 Content preview: {alert_content[:50]}...")

    # 2. Ask the AI to explain it
    print("🤖 Sending to Ollama...")
    analysis = explain_alert(alert_content)

    # 3. Display the "Copilot" output
    print("\n" + "="*40)
    print("📝 AI ANALYST REPORT:")
    print("="*40)
    
    if analysis and "Error" not in analysis:
        print(analysis)
    else:
        print(f"❌ Something went wrong: {analysis}")
    
    print("="*40 + "\n")

if __name__ == "__main__":
    main()