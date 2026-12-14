
# LLM Tool Calling Agent

## Project Overview

This project demonstrates how an LLM can use Python functions through tool calling.

It uses Google's Gemini API to understand user questions and decide when to call a Python function.

The project checks order information from a sample order database.

## Technologies Used

- Python
- Google Gemini API
- Google GenAI SDK
- python-dotenv

## Features

- AI-powered order lookup
- Function/tool calling
- Six sample orders
- Dynamic user input
- Unknown order ID detection
- Tool-grounded AI responses

## How It Works

1. User asks about an order.
2. Gemini decides whether to call the order lookup tool.
3. Gemini sends the function name and arguments.
4. Python executes the requested function.
5. Python sends the result back to Gemini.
6. Gemini generates the final response.

## Installation

Clone the repository:

    git clone https://github.com/Srilekha20-prog/llm-tool-calling-agent.git

Move into the project directory:

    cd llm-tool-calling-agent

Create a virtual environment:

    python -m venv venv

Activate it on Windows:

    venv\Scripts\activate

Install dependencies:

    pip install google-genai python-dotenv

## API Configuration

Create a `.env` file in the project directory.

Add your Gemini API key:

    GEMINI_API_KEY=your_api_key_here

Never upload your `.env` file.

## Run the Project

    python main.py

## Sample Test Cases

### Known Order

Input: What's the status of order A123?

Expected result: Order A123 is shipped.

### Unknown Order

Input: What's the status of order A999?

Expected result: Order not found.

## Learning Outcome

This project demonstrates LLM function calling, Python tool execution, JSON schema definition, and communication between an AI model and external functions.
