# NeuralPulse : The Event-Driven Agentic Hive 🧠⚡

**An Autonomous SRE System powered by a Tri-Brain Architecture:**
**Reflex (Transformer), Reasoning (SLM), and Adaptive (Reinforcement Learning).**

---

## 🚀 The Problem

Modern cloud infrastructure generates **millions of metric data points per second**. Human operators and rule-based systems are too slow and too rigid to respond to fast, complex failure patterns.

**Current limitations:**

* **Manual SRE response:** 15–20 minutes to diagnose and fix outages
* **Static rules:** Fail in multi-variable scenarios (e.g., high CPU but low latency)
* **Outcome:** Revenue loss, SLA violations, and customer churn

---

## 💡 The Solution: NeuralPulse

**NeuralPulse ** is an **Autonomous Site Reliability Engineer (SRE)** that operates at machine speed. Instead of a single monolithic model, it uses a **council of specialized AI agents**, each optimized for a specific cognitive task.

The system continuously:

1. **Detects anomalies** in real time
2. **Diagnoses root causes** using contextual reasoning
3. **Decides and executes optimal remediation actions** with economic awareness

All critical actions are governed by **Human-in-the-Loop approval**.

---

## 🏆 Key Differentiators

* **⚡ Sub-second response:** Custom time-series Transformer detects anomalies in **<10 ms**
* **💰 Economic reasoning:** RL agent balances **cost of scaling vs. downtime risk**
* **🧑‍⚖️ Human governance:** High-risk actions require explicit human approval
* **🧠 True agentic design:** Dedicated agents instead of a single LLM wrapper

---

## 🏗️ Architecture: The Tri-Brain System

NeuralPulse is built as an **event-driven agentic hive** using LangGraph-style orchestration.

### High-Level Flow

1. **Environment Layer** streams system metrics (real or simulated)
2. **Reflex Agent** performs ultra-fast anomaly detection
3. **Analyst Agent** diagnoses root causes using a fine-tuned SLM
4. **Planner Agent** evaluates risk and policy constraints
5. **Action Agent** executes the optimal remediation using RL
6. **Human-in-the-Loop** approves or blocks high-risk actions

---

## 🧠 The Agents

| Agent       | Tech Stack                   | Role       | Superpower                                                |
| ----------- | ---------------------------- | ---------- | --------------------------------------------------------- |
| **Reflex**  | PyTorch Transformer          | Detection  | Detects anomalies in **~0.8 ms** (vs seconds for LLMs)    |
| **Analyst** | Fine-tuned SLM               | Diagnosis  | Explains *why* an anomaly happened (context-aware)        |
| **Planner** | Gemini 1.5 Flash             | Governance | Enforces policies ("No DB reboot on Black Friday")        |
| **Action**  | PPO (Reinforcement Learning) | Execution  | Chooses the **cheapest safe fix** that restores stability |

---

## 🛠️ Installation & Setup

### 1️⃣ Prerequisites

* Python **3.10+**
* NVIDIA GPU *(optional, recommended)*
* Google Gemini API Key

### 2️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

### 3️⃣ Configure API Key

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_gemini_api_key_here
```

---

## 🏃 Usage: The "God Mode" Dashboard

Launch the interactive dashboard:

```bash
streamlit run 05_interface/dashboard.py
```

### Dashboard Modes

* **📡 Real-Time Mode:** Monitors live system metrics using `psutil`
* **🌪️ Digital Twin (Simulation):** Chaos engineering sandbox with failure injection

Watch the agents detect, reason, and remediate failures in real time.

---

##  Project Structure

```
neuralpulse-core/
├── 00_simulation/       # Physics engine & data generation
├── 01_reflex_brain/     # Transformer-based anomaly detection
├── 02_reasoning_brain/  # SLM-based root cause analysis
├── 03_adaptive_brain/   # Reinforcement Learning (PPO agent)
├── 04_orchestration/    # Agent coordination & state machine
├── 05_interface/        # Streamlit dashboard (Human-in-the-Loop)
└── requirements.txt
```

---

## Business Impact

* **⏱ MTTR Reduction:** From ~20 minutes to **<1 second**
* **💸 Cost Optimization:** Prevents unnecessary over-scaling
* **🛡 Risk Control:** Human approval gates for high-impact actions
* **📈 Enterprise Ready:** Designed for cloud, fintech, and large-scale platforms

---

##  Hackathon Submission Note

This repository represents the **official hackathon submission** for **NeuralPulse **.

---

### Built with ❤️ by Team NeuralPulse
