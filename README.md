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
## Leaderboard Rank 
Link :https://www.hackerrank.com/contests/hackerrank-orchestrate-august26/challenges/message-notification-router/leaderboard?username=prateekchauhan93
## 📄 License

This project is licensed under the MIT License.
