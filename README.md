# Telecom Doctor: Level 4 Self-Evolving Network Agent

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)
![Google Cloud](https://img.shields.io/badge/Google_Cloud-Run-red?logo=googlecloud&logoColor=white)
![Vertex AI](https://img.shields.io/badge/Vertex_AI-Gemini_2.5-orange?logo=googlecloud&logoColor=white)
![Status](https://img.shields.io/badge/Status-Capstone_Submission-green)

**Capstone Submission for Google AI Agents Course**
*Track: Enterprise Agents*

## 📖 The Problem
Telecom network outages cost the global economy billions annually. The primary bottleneck is the "Noise Problem": specific failures (like BGP peering drops) are buried in thousands of logs per second. Human operators waste hours correlating data and searching fragmented documentation to find fixes.

## 💡 The Solution
Telecom Doctor is a **Level 4 Multi-Agent System** that moves beyond simple automation to autonomous reasoning. It perceives high-volume telemetry, retrieves historical context using RAG, and safely executes remediation commands.

## 🏗️ Architecture
The system runs on **Google Cloud Run** and orchestrates three specialized agents:
1.  **Triage Agent (Perception):** Filters chaos noise to identify the specific mission.
2.  **Diagnostician Agent (Memory):** Uses **Vertex AI Vector Search** to find semantic matches from past incidents (solving the "N+1" problem).
3.  **Remediation Agent (Action):** Uses **Gemini 2.5 Flash** to draft fixes, constrained by deterministic **Guardrails**.

## 🛠️ Tech Stack
* **Runtime:** Python 3.11 on Google Cloud Run
* **Model:** Gemini 2.5 Flash (via Vertex AI)
* **Memory:** Vertex AI Vector Search
* **Observability:** Google Cloud Trace & Logging

## 🚀 Key Features
* **Self-Evolving Memory:** Successful fixes are extracted and consolidated back into the Vector Store.
* **Safety First:** A deterministic Policy Engine blocks destructive commands (e.g., `erase`, `reload`).
* **Automated Evaluation:** An "LLM Judge" scores every remediation attempt before execution.

## 💻 Deployment & Quick Start
For a complete, step-by-step visual walkthrough including GCP project setup and IAM permissions, please consult the full guide:
> 📄 **[Open the Telecom Doctor Deployment Guide (PDF)](./docs/deployment.pdf)**