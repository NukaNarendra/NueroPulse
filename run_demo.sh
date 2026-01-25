#!/bin/bash

echo "========================================================"
echo "🚀 INITIALIZING NEURALPULSE 2.0 | GOD MODE DASHBOARD"
echo "========================================================"
echo "Core Architecture: Reflex (Transformer) -> Reason (SLM) -> Action (RL)"
echo "Starting Streamlit Server..."

# Ensure we are in the right directory
cd "$(dirname "$0")"

# Run Streamlit
streamlit run 05_interface/dashboard.py --server.port 8501 --server.address localhost