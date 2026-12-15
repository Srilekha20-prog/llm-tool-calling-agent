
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



---

# Week 2 – TicketPilot: Support Ticket Triage Agent

## Project Overview

TicketPilot is an AI-powered customer support ticket
triage agent developed as part of the SkillMe AI
Engineer Internship.

The agent uses Google Gemini and Python function
calling to classify customer support tickets, retrieve
order information, check refund eligibility, escalate
complex issues, and generate professional customer
support replies.

## Key Features

- Automated support ticket classification
- Keyword-based categorization
- Multi-round LLM tool calling
- Order status lookup
- Refund eligibility verification
- Automated customer support reply generation
- Simulated human escalation
- Five-round safety cap
- Batch processing of 12 support tickets
- JSON-based result storage
- Retry and error recovery mechanism
- Agent improvement through prompt engineering
- Regression testing

## Technologies Used

- Python
- Google Gemini API
- Google GenAI SDK
- Python-dotenv
- JSON
- Regular Expressions
- Unittest Mock
- Git and GitHub
- Visual Studio Code

## Ticket Categories

| Category | Description |
|---|---|
| Billing | Payments, refunds and cancellations |
| Shipping | Delivery and order tracking |
| Bug | Technical errors and application issues |
| Other | General customer enquiries |

## Available Tools

| Tool | Purpose |
|---|---|
| classify_ticket_category | Classifies support tickets using keywords |
| lookup_order_status | Retrieves order and delivery information |
| check_refund_eligibility | Checks eligibility under the sample refund policy |
| escalate_to_human | Marks complex issues for simulated human review |

## Agent Workflow

1. Load customer support tickets from tickets.json.
2. Send the ticket and system prompt to Gemini.
3. Identify the tools requested by the model.
4. Execute the corresponding Python functions.
5. Return tool results to Gemini.
6. Continue the tool-calling loop when necessary.
7. Stop when a final reply is generated or the
   maximum tool-call rounds are reached.
8. Save the classification, tools used and drafted
   reply in triage_results.json.

## Safety Mechanism

The agent implements a maximum limit of five
tool-calling rounds to prevent uncontrolled loops.

A controlled mock test using the deliberately confusing
ticket T012 verifies that the agent blocks a sixth
tool execution round and generates a safety warning.

The safety test does not consume Gemini API credits.

## Agent Improvement

During the initial testing phase, ticket T003
reported a duplicate payment issue.

### Before Improvement

The agent called four tools:

- classify_ticket_category
- lookup_order_status
- check_refund_eligibility
- escalate_to_human

The refund eligibility tool was unnecessary because
the customer had reported a duplicate payment rather
than explicitly requesting a refund.

### Improvements Made

- Updated the system prompt to distinguish duplicate
  payment complaints from refund requests.
- Improved the refund tool description.
- Restricted refund eligibility checks to relevant
  refund and cancellation requests.

### After Improvement

The agent used the appropriate three tools:

- classify_ticket_category
- lookup_order_status
- escalate_to_human

The unnecessary refund eligibility check was removed,
resulting in a 25% reduction in tool calls for T003.

## Error Handling and Recovery

During regression testing, ticket T005 encountered
a temporary Gemini API 503 UNAVAILABLE error.

A separate retry mechanism was implemented to:

- Identify failed tickets automatically.
- Retry failed tickets up to three times.
- Introduce waiting periods between retry attempts.
- Preserve previously successful ticket results.
- Update the final JSON results.

This avoids unnecessarily reprocessing the entire
ticket dataset.

## Testing Results

| Metric | Result |
|---|---|
| Total sample tickets | 12 |
| Correct classifications | 12 |
| Sample classification accuracy | 100% |
| Tickets with drafted replies | 12 |
| Billing tickets | 3 |
| Shipping tickets | 3 |
| Bug tickets | 3 |
| Other tickets | 3 |
| Multiple tool usage | Verified |
| Five-round safety cap | Verified through mock testing |
| Human escalation | Verified |
| Incorrect tool choice correction | Verified |
| Error recovery | Verified |
| Regression testing | Passed |

The classification accuracy is measured only on
the 12 sample support tickets used in this project.

## Week 2 Project Structure

```text
llm-tool-calling-agent/
│
├── main.py
├── ticket_agent.py
├── tickets.json
├── triage_results.json
├── triage_results_before.json
├── improvement_results.json
├── test_safety_cap.py
├── test_improvement.py
├── test_final.py
├── retry_failed.py
├── .gitignore
└── README.md
```

## Installation and Setup

Clone the repository:

```bash
git clone https://github.com/Srilekha20-prog/llm-tool-calling-agent.git
cd llm-tool-calling-agent
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the required dependencies:

```bash
pip install google-genai python-dotenv
```

Create a local .env file and configure your Gemini API key:

```env
GEMINI_API_KEY=your_api_key_here
```

The actual API key must never be committed to GitHub.

## Running the Project

Process all support tickets:

```bash
python ticket_agent.py
```

Verify the safety cap:

```bash
python test_safety_cap.py
```

Verify agent improvement:

```bash
python test_improvement.py
```

Retry failed tickets if necessary:

```bash
python retry_failed.py
```

Run final regression verification:

```bash
python test_final.py
```

## Project Limitations

- Uses fictional customer tickets and order records.
- Refund eligibility follows a simplified sample policy.
- Human escalation is simulated.
- Does not process actual refunds or bank transactions.
- Live agent responses depend on Gemini API availability.
- Generated replies require human review before
  being used in real customer support environments.

## Learning Outcomes

- Understanding LLM function calling
- Implementing multi-round AI agents
- Designing effective system prompts
- Defining structured tool schemas
- Managing conversation history
- Preventing uncontrolled tool execution
- Debugging incorrect AI tool choices
- Handling temporary API failures
- Performing regression testing
- Developing reliable AI agent workflows

## Internship Details

- Organization: SkillMe
- Role: AI Engineer Intern
- Assignment: Week 2
- Project: TicketPilot – Support Ticket Triage Agent

## Author

**Srilekha B**

B.Tech Information Technology

Sathyabama Institute of Science and Technology, Chennai
