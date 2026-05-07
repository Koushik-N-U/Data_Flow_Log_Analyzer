# Data Flow Log Analyzer

> A local AI-powered security log analyzer that uses **Ollama** + **Llama 3** to read raw security logs and turn them into plain-English threat reports — no cloud, no API keys, fully private.

---

## What It Does

Security logs are **noisy and hard to read**. This tool acts like a junior security analyst that:

1. **Reads** raw log files
2. **Detects** suspicious patterns using rule-based logic (SSH brute force, RDP attacks, DNS amplification, etc.)
3. **Sends only flagged events** to a local AI model for deeper analysis
4. **Returns** a structured report: what happened, risk level, and recommended actions

Think of it as a **two-stage filter**: cheap rules catch the obvious threats, then the AI explains the tricky ones.

---

## Why I Built This

I wanted to combine my interest in **AI** and **Cybersecurity** by building something that runs **100% locally** — no data ever leaves my machine. This project is part of my journey learning how to build practical AI agents on my own hardware.

---

## How It Works

```
   ┌──────────────┐     ┌──────────────────┐     ┌─────────────┐     ┌──────────────┐
   │  Raw Logs    │ ──> │ Group by IP      │ ──> │ Rule-Based  │ ──> │ Local AI     │
   │  (.txt file) │     │ + Extract IP     │     │ Detection   │     │ (Ollama)     │
   └──────────────┘     └──────────────────┘     └─────────────┘     └──────┬───────┘
                                                                            │
                                                                            ▼
                                                                  ┌────────────────────┐
                                                                  │ Structured Report  │
                                                                  │ (JSON or text)     │
                                                                  └────────────────────┘
```

---

## Tech Stack

| Component | Purpose |
|---|---|
| **Python 3** | Core language |
| **Ollama** | Runs the AI model locally |
| **Llama 3** | The LLM doing the analysis |
| **`requests`** | Talks to the Ollama API |
| **Regex + dictionaries** | Fast rule-based detection layer |

---

## Project Files

| File | Description |
|---|---|
| `analyzer.py` | **v1** — Simple version. Sends the entire log to AI for a plain-English summary. |
| `Loganalyzer.py` | **v2** — Smart version. Groups logs by IP, runs detection rules first, then calls AI only on suspicious events. |
| `sample_logs.txt` | Sample security log entries used as input. |
| `requirements.txt` | Python dependencies. |

---

## Installation

### 1. Install Ollama
Download from [ollama.com](https://ollama.com) and install for your OS.

### 2. Pull the Llama 3 model
```bash
ollama pull llama3
```

### 3. Clone this repo
```bash
git clone https://github.com/<your-username>/Data_Flow_Log_Analyzer.git
cd Data_Flow_Log_Analyzer
```

### 4. Install Python dependencies
```bash
pip install -r requirements.txt
```

---

## Usage

Make sure Ollama is running in the background, then:

**Run the simple version:**
```bash
python analyzer.py
```

**Run the smart version (recommended):**
```bash
python Loganalyzer.py
```

---

## Example Output

**Input log line:**
```
2025-11-12 03:42:11 SEVERITY: HIGH SRC_IP: 192.168.1.42 EVENT: SSH Brute Force COUNT: 247
```

**AI Output:**
```json
{
  "summary": "Repeated failed SSH login attempts from a single IP",
  "attack_type": "SSH Brute Force",
  "risk_level": "high",
  "confidence": "high",
  "why": "247 failed attempts in a short window strongly indicates automated password guessing.",
  "recommended_actions": [
    "Block IP 192.168.1.42 at the firewall",
    "Enable fail2ban or rate limiting on SSH",
    "Review SSH logs for any successful logins from this IP"
  ]
}
```

---

## Detection Rules

The rule-based layer flags these patterns before involving the AI:

- **SSH Brute Force** — keywords `Brute Force` or `SSH`
- **Suspicious RDP Activity** — keywords `RDP` or port `3389`
- **Possible DNS Attack** — keywords `DNS` or `amplification`
- **High Severity Events** — `SEVERITY: HIGH`
- **High Volume Attacks** — `COUNT > 100`

---

## Future Improvements

- [ ] Add support for real log formats (Syslog, CEF, JSON)
- [ ] Stream logs in real time instead of reading from a file
- [ ] Web dashboard to display reports
- [ ] Slack / email alerting for high-risk events
- [ ] Compare results across multiple AI models

---

## License

MIT — feel free to fork and build on it.

---

## Author

Built by **Kundan Nalluru** as part of a learning journey into local AI and cybersecurity.
