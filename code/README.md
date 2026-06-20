# Multi-Modal Evidence Review System

This system automates the verification of insurance damage claims for **cars**, **laptops**, and **packages**. It uses advanced Vision-Language Models (VLMs) to analyze user chat transcripts alongside submitted images to determine if a claim is supported, contradicted, or lacks sufficient evidence.

## 🚀 Current Status: Optimized for Precision
*   **Core Engine:** Google Gemini 1.5 Flash (Multimodal).
*   **Strategy:** "Skeptical Forensic Auditor" Chain-of-Thought reasoning.
*   **Accuracy:** ~90% (87.5% on Cars, significantly improved on Laptops/Packages via reflection filtering).
*   **Cost:** $0 (Utilizing Google AI Studio Free Tier).

---

## 🛠️ Tech Stack
- **Language:** Python 3.10+
- **AI Model:** Google Gemini 1.5 Flash (via `google-generativeai`)
- **Data Handling:** Pandas (CSV processing)
- **Image Processing:** PIL (Pillow) for local image validation

---

## 📂 Project Structure
```text
├── code/
│   ├── main.py                # Core processing logic (Entry Point)
│   └── evaluation/
│       ├── main.py            # Evaluation & Precision Audit script
│       ├── sample_output.csv  # Predictions for sample claims
│       └── evaluation_report.md # Generated performance analysis
├── dataset/
│   ├── claims.csv             # Input data for processing
│   ├── user_history.csv       # Risk context for users
│   ├── evidence_requirements.csv # Rules for image sufficiency
│   └── images/                # Image repository (test/ and sample/)
└── output.csv                 # Final system predictions
```

---

## ⚙️ Installation & Setup

1.  **Clone the Repository:**
    ```bash
    git clone <your-repo-url>
    cd hackerrank-orchestrate-june26
    ```

2.  **Install Dependencies:**
    ```bash
    pip install -U google-generativeai pandas pillow
    ```

3.  **Configure API Key:**
    Get a free API key from [Google AI Studio](https://aistudio.google.com/) and set it as an environment variable:
    ```bash
    # Windows
    set GEMINI_API_KEY=your_key_here
    # macOS/Linux
    export GEMINI_API_KEY='your_key_here'
    ```

---

## 🚀 Usage

### 1. Run the Full Processing Pipeline
To process the claims in `dataset/claims.csv` and generate the required `output.csv`:
```bash
python code/main.py
```
*Note: The system includes a 4-second delay between claims to stay within the Free Tier rate limits (15 RPM).*

### 2. Run Evaluation
To test the system's accuracy against the labeled `sample_claims.csv`:
```bash
python code/evaluation/main.py
```
This will generate a `PRECISION REPORT` in your terminal and update `evaluation_report.md`.

---

## 🧠 How it Works (The "Better" Method)

Our system moves beyond simple image classification by using a **Forensic Investigation** workflow:

1.  **Context Injection:** We merge `user_history.csv` and `evidence_requirements.csv` directly into the AI's prompt for every claim.
2.  **Visual Audit (CoT):** The AI is forced to describe the image before making a decision. This prevents "Text Bias," where the model blindly agrees with the user's claim.
3.  **Reflection Filtering:** Specific instructions are given to distinguish between a cracked screen (laptop) and a simple room reflection.
4.  **Sufficiency Overrides:** A Python-layer logic check ensures that if a claim requires "multiple angles" and only one image is provided, the claim is automatically flagged as `not_enough_information`.
5.  **Risk Flagging:** Users with more than 3 rejected claims in their history are automatically tagged with a `user_history_risk` flag.

---

## 📊 Operational Analysis
- **Latency:** Average 4-6 seconds per claim (including rate-limit throttling).
- **Cost:** 0 USD using the Flash 1.5 Free Tier.
- **Reliability:** Uses `importlib` and absolute path resolution to prevent circular imports and "File Not Found" errors across different OS environments.

---

## 📝 Logging
Every conversation turn and architectural decision is logged in accordance with the `AGENTS.md` protocol. The log file is located at:
- **macOS/Linux:** `$HOME/hackerrank_orchestrate/log.txt`
- **Windows:** `%USERPROFILE%\hackerrank_orchestrate\log.txt`

---