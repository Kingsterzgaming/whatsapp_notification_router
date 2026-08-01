# 🚀 AI-Powered WhatsApp Message Notification Router

### HackerRank Orchestrate – August 2026 Submission

An intelligent **multimodal notification routing system** that analyzes WhatsApp messages—including **text, images, and voice notes**—to determine whether a user should be **notified immediately**, receive the message in a **digest**, or have it **muted**.

The system combines **multimodal AI**, **personalized user reasoning**, **historical interaction analysis**, and **explainable decision-making** to prioritize notifications based on message content, sender trust, user preferences, conversation context, and past engagement. Every routing decision is transparent, supported by confidence scores and relevant historical evidence, making the system both accurate and interpretable.

Designed with a **modular, production-ready architecture**, the project emphasizes scalability, maintainability, and extensibility through independent processing pipelines, configurable AI providers, robust validation, centralized logging, and reusable components. It demonstrates an end-to-end AI workflow—from data ingestion and multimodal understanding to personalized reasoning, decision fusion, output generation, and interactive pipeline visualization.

---

## ✨ Key Features

* 🧠 **Multimodal AI** — Understands text, image posters/screenshots (OCR), and voice notes.
* 👤 **Personalized Notification Routing** — Adapts decisions based on user behavior, historical interactions, business trust, and group relevance.
* 🔍 **Historical Evidence Retrieval** — References previous messages to support routing decisions.
* 🛡️ **Spam & Scam Detection** — Identifies suspicious, repetitive, or unsafe content.
* 📊 **Explainable AI (XAI)** — Generates confidence scores, concise reasons, and evidence-backed decisions.
* ⚡ **Scalable Pipeline** — Modular architecture with reusable services, validation, caching, and centralized configuration.
* 🎬 **Interactive Demo Mode** — Visualizes the complete message processing pipeline for debugging and hackathon demonstrations.
* 📦 **Competition Ready** — Generates validated `output.csv`, supports chat transcript logging, and follows HackerRank submission requirements.

---

## 🏗️ Architecture Overview

```text
Incoming WhatsApp Message
          │
          ▼
 Dataset Loading & Context Building
          │
          ▼
 Multimodal Understanding
(Text • Image • Voice)
          │
          ▼
 Personalization & Historical Reasoning
          │
          ▼
 Decision Engine
          │
          ▼
 Output Generation
          │
          ▼
     output.csv
```

---

## 🎯 Project Goal

To reduce notification overload by intelligently routing WhatsApp messages using **context-aware**, **multimodal**, and **explainable AI**, ensuring that important messages receive immediate attention while minimizing interruptions from low-value or potentially harmful content.

---

**Built for:** **HackerRank Orchestrate – August 2026** 🚀
