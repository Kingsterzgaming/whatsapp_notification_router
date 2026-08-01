# WhatsApp Message Notification Router

An enterprise-grade, privacy-first, multimodal AI pipeline designed to intelligently classify, personalize, and route incoming WhatsApp messages into high-priority notifications (**`notify`**), aggregated daily digests (**`digest`**), or muted notifications (**`mute`**).

---

## 📌 Project Overview

With the exponential growth of personal messaging, group chats, business alerts, and promotional broadcasts, users suffer severe notification fatigue and security risks (phishing, spam, scams).

The **WhatsApp Message Notification Router** addresses this by fusing multi-source context (text, OCR image content, transcribed audio/voice notes, user profiles, group dynamics, business trust ratings, and multi-turn interaction histories) into an explainable, deterministic decision routing matrix.

### Key Capabilities
- **Multimodal Understanding**: Synthesizes text semantics, image OCR extractions, and voice note transcriptions.
- **Contextual Personalization**: Incorporates individual user DND schedules, notification preferences, relationship history, and group role dynamics.
- **Risk & Security Engine**: Detects spam/scam indicators, untrusted business accounts, and phishing patterns.
- **Explainable Routing**: Generates explicit, human-readable rationale and explicit evidence trace message IDs for every routing decision.
- **Zero-Data-Fabrication**: Strictly processes and exports decisions based on real input records.

---

## 📐 Pipeline Architecture

```
                                 ┌───────────────────────────┐
                                 │   Dataset Layer (Step 1)  │
                                 │ CSV Loader & Context Cache│
                                 └─────────────┬─────────────┘
                                               │
                                               ▼
                                 ┌───────────────────────────┐
                                 │ Multimodal Engine (Step 2)│
                                 │ Text / OCR / Voice Fusion │
                                 └─────────────┬─────────────┘
                                               │
                                               ▼
                                 ┌───────────────────────────┐
                                 │ Personalization (Step 3)  │
                                 │ Profiles & History Lookup │
                                 └─────────────┬─────────────┘
                                               │
                                               ▼
                                 ┌───────────────────────────┐
                                 │  Decision Engine (Step 4) │
                                 │ Risk, Priority & Ensembles│
                                 └─────────────┬─────────────┘
                                               │
                                               ▼
                                 ┌───────────────────────────┐
                                 │ Submission Layer (Step 5) │
                                 │ Validation & Output CSV   │
                                 └───────────────────────────┘
```

The system operates across 5 decoupled, modular processing steps:
1. **Step 1: Dataset & Context Layer** — Ingests CSV records and builds unified `MessageContext` objects.
2. **Step 2: Multimodal Understanding** — Extracts text entities, image OCR, voice transcripts, and fuses semantic metrics into `SemanticUnderstandingResult`.
3. **Step 3: Personalization & Reasoning** — Analyzes user relationship histories, group dynamics, business trust, and generates `PersonalizedReasoningObject`.
4. **Step 4: Decision Engine & Router** — Evaluates safety risks, priority scores, message type classification, and outputs an explainable `DecisionObject`.
5. **Step 5: Output Generation & Validation** — Validates schema rules, exports `output.csv`, performs health audits, and writes execution logs.

---

## 📁 Folder Structure

```
.
├── configs/
│   └── config.yaml                  # System configuration parameters
├── dataset/
│   ├── messages.csv                 # Core target messages for evaluation
│   ├── sample_messages.csv          # Sample evaluation set
│   ├── users.csv                    # User profile metadata
│   ├── groups.csv                   # Group chat metadata
│   ├── group_members.csv            # Group membership and mute statuses
│   ├── business_accounts.csv        # Verified business accounts & categories
│   ├── user_business_history.csv    # User-business interaction histories
│   ├── message_history.csv          # Historic messages across chats
│   ├── message_events.csv           # Historic event logs (read, mute, report)
│   ├── images.csv                   # Image attachment metadata
│   ├── voice_notes.csv              # Voice note attachment metadata
│   ├── daily_notification_summary.csv# Historical daily notification metrics
│   └── media/                       # Media files (images and audio files)
│       ├── images/
│       └── audio/
├── logs/                            # Execution logs and audit reports
│   └── execution_report.json
├── prompts/                         # LLM prompt templates
├── src/
│   ├── ai/                          # LLM provider abstractions (Gemini / Heuristic)
│   ├── cache/                       # High-performance in-memory indexed caches
│   ├── common/                      # Common exceptions and utility bases
│   ├── config/                      # Environment settings loader
│   ├── context/                     # Context builder & MessageContext domain model
│   ├── loaders/                     # Modular CSV record loaders
│   ├── models/                      # Dataclasses & DecisionObject schemas
│   ├── pipelines/                   # Multimodal & End-to-End Submission pipelines
│   ├── services/                    # Core engines (Risk, Priority, Reasoner, Decision)
│   ├── utils/                       # Logger, media resolvers, formatters
│   ├── validators/                  # Schema, Output CSV, Config & Health checkers
│   └── main.py                      # Main entrypoint script
├── tests/                           # Unit and integration test suites
├── .env.example                     # Environment variable template
├── .gitignore                       # Git ignore specifications
├── metadata.json                    # Application metadata
├── output.csv                       # Final competition deliverable output
├── requirements.txt                 # Python dependencies
└── README.md                        # Documentation
```

---

## 🛠️ Installation & Setup

### Prerequisites
- **Python 3.10+**
- Standard Python standard library tools (`pip`, `venv`)

### 1. Clone & Set Up Virtual Environment
```bash
git clone <repository_url>
cd whatsapp-notification-router
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Configuration
Copy `.env.example` to `.env` and set optional credentials:
```bash
cp .env.example .env
```
*(Note: If `GEMINI_API_KEY` is not set, the pipeline automatically operates using robust local heuristic AI fallback models).*

---

## 🚀 How to Run

### Execute Full End-to-End Pipeline
Run the main entrypoint script to execute all steps, generate `output.csv`, validate outputs, and save execution logs:

```bash
python3 src/main.py
```

### Run Automated Test Suite
To run all unit and integration tests across all modules:

```bash
python3 -m unittest discover -s tests -p "test_*.py"
```

---

## 📊 Output Specifications

The deliverable `output.csv` file is formatted strictly according to competition requirements:

| Column Name | Type | Allowed Values / Format |
|---|---|---|
| `message_id` | String | Unique message ID matching `messages.csv` |
| `action` | String | `notify`, `digest`, `mute` |
| `message_type` | String | `personal`, `urgent`, `event`, `payment`, `business_update`, `promotion`, `greeting`, `forward`, `spam`, `scam`, `unknown` |
| `reason` | String | Human-readable concise explanation |
| `confidence` | Float | Confidence value in range `[0.0, 1.0]` rounded to 4 decimals |
| `evidence_message_ids` | String | Semicolon-separated IDs e.g. `msg_001;msg_002` or `none` |

---

## 🔍 Validation & Quality Assurance

The system automatically performs multi-layer quality validation:
- **Decision Validation**: Enforces valid actions, message types, non-empty reasons, confidence ranges, and evidence strings.
- **Output CSV Validation**: Guarantees UTF-8 encoding, exact column ordering, 1-to-1 message ID matching against `messages.csv`, and row count equality.
- **Project Health Check**: Parses AST syntax for all Python modules and verifies complete folder/file structures.

---

## ⚙️ Submission & Packaging Instructions

To prepare the repository for final competition submission:

1. Execute the main pipeline to update `output.csv`:
   ```bash
   python3 src/main.py
   ```
2. Verify all tests pass:
   ```bash
   python3 -m unittest discover -s tests -p "test_*.py"
   ```
3. Archive the project into `code.zip` (excluding `node_modules`, `venv`, and binary caches):
   ```bash
   zip -r code.zip . -x "venv/*" "__pycache__/*" "*.pyc" ".git/*" "node_modules/*"
   ```

---

## 📄 License

This project is licensed under the MIT License.
