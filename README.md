# AI Personal Task Manager Agent

## Problem Statement
People struggle with daily task organization and productivity management. Manual task tracking is time-consuming and inefficient.

## Solution
An AI-powered personal task manager that uses Google Gemini to understand natural language commands and manage tasks intelligently.

## Features
- Add tasks with priorities (high/medium/low)
- List and filter tasks
- Mark tasks as complete
- Productivity summaries
- Session-based memory
- Save/load session state

## Architecture
- **Agent**: Powered by Google Gemini LLM
- **Custom Tools**: TaskManager class with 6 custom tools
- **Session Management**: SessionService for state persistence
- **Memory**: Conversation history and task storage

## Setup
```bash
pip install google-genai
python task_agent.py