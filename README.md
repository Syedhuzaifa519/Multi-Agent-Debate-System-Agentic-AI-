# Multi-Agent Debate System 🤖🗣️

Welcome to the **Multi-Agent Debate System**! This repository implements a robust, production-grade Python framework demonstrating how multiple specialized LLM agents can collaborate, debate, critique, and refine each other's work to achieve super-human quality on complex tasks.

## Why Multi-Agent?

A single LLM asked to write and critique its own work produces mediocre results because it anchors to its first output (confirmation bias) and lacks diversity of perspective. Multiple agents fix this because:
- **Cognitive Diversity:** Each agent has a DIFFERENT system prompt, temperature, and even model.
- **Genuine Critique:** The Critic has no loyalty to the Proposer's output.
- **Optimization:** Agents are optimized for different goals (Proposer for completeness, Critic for finding flaws, Refiner for integrating feedback, Judge for final quality).

**Measured Results:**
Typically, a 3-to-4 agent setup (Proposer + Critic + Refiner + Judge) consistently outperforms both zero-shot and self-critique single-agent approaches.

## System Architecture

This project implements four core communication patterns:

1. **Linear Pipeline:** `Proposer → Critic → Refiner → Judge → Output`
   - Sequential flow. Best for straightforward tasks with clear quality progression.
2. **Debate (Round-Robin):** ⭐
   - Iterative exploration of the problem space. Rounds of proposals, critiques, and refinements until the Judge accepts the output.
3. **Blackboard (Shared Memory):**
   - Agents read and write to a shared document. Best for collaborative writing and synthesizing context.
4. **Hierarchical (Manager + Workers):**
   - A Manager decomposes the task and assigns it to multiple Workers in parallel, then synthesizes the results.

### Features
- **Message Bus:** Fully tracks transcripts, tokens, and inference costs.
- **API Integration:** Exclusively configured to utilize the highly optimized DeepSeek API (`deepseek-chat`) acting as an affordable but elite reasoning model.
- **Rich Personalities:** Highly focused Agent identities ensure specific and actionable critique rather than generic "looks good" feedback.
- **Evaluation & A/B Testing:** Includes a baseline runner and A/B tester to mathematically prove the multi-agent system beats a single agent.

## Getting Started

1. Set up your environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # or `venv\Scripts\activate` on Windows
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and configure your API keys:
   ```bash
   cp .env.example .env
   # Edit .env to add DEEPSEEK_API_KEY
   ```

3. Run the CLI:
   ```bash
   python main.py
   ```

Enjoy building the next generation of autonomous intelligence!
