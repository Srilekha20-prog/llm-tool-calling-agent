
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



---

# Week 3 – RAG-Enabled TicketPilot Agent

## Project Overview

TicketPilot has been enhanced with Retrieval-Augmented
Generation (RAG) to generate customer support responses
grounded in company policy documents.

The agent retrieves relevant policies before generating
policy-related responses, provides traceable citations,
and acknowledges unavailable information instead of
inventing company policies.

## Week 3 Objectives

- Build a company policy knowledge base.
- Implement text chunking and vector embeddings.
- Store and reuse embeddings using a JSON cache.
- Implement semantic search using cosine similarity.
- Integrate policy retrieval as an agent tool.
- Generate responses with traceable policy citations.
- Reduce hallucinations through grounded responses.
- Handle API rate limits and temporary failures.

## Technologies Used

- Python
- Google Gemini API
- Gemini Embedding Model
- Google GenAI SDK
- Retrieval-Augmented Generation (RAG)
- Cosine Similarity
- JSON
- SHA-256 Hashing
- Python unittest.mock
- Git and GitHub

## Policy Knowledge Base

Five sample company policy documents were created:

| Policy Document | Purpose |
|---|---|
| refund_policy.txt | Refund and cancellation rules |
| shipping_policy.txt | Shipping and delivery guidelines |
| escalation_policy.txt | Human escalation procedures |
| payment_policy.txt | Payment and billing rules |
| technical_support_policy.txt | Technical troubleshooting |

These documents contain fictional company policies
created for demonstration and testing.

## System Architecture

```mermaid
flowchart TD
    A[Customer Support Ticket] --> B[Gemini Agent]
    B --> C[Ticket Classification]
    B --> D[Order Status Lookup]
    B --> E[Refund Eligibility]
    B --> F[Human Escalation]
    B --> G[Policy Retrieval Tool]
    G --> H[Query Embedding]
    H --> I[Cosine Similarity Search]
    J[Policy Documents] --> K[Text Chunking]
    K --> L[Document Embeddings]
    L --> M[JSON Embedding Cache]
    M --> I
    I --> N[Top-K Relevant Policy Chunks]
    N --> B
    B --> O[Grounded Customer Reply]
    O --> P[Citation Validation]
    P --> Q[JSON Results]
```

## Available Agent Tools

1. classify_ticket_category
2. lookup_order_status
3. check_refund_eligibility
4. escalate_to_human
5. search_policy_docs

The search_policy_docs tool retrieves relevant policy
chunks using semantic similarity.

## RAG Implementation

### Text Chunking

Policy documents are divided into chunks using:

- Chunk size: 250 words
- Chunk overlap: 30 words
- Unique chunk identifiers
- Source filename tracking

### Embedding Generation

Embedding model:

`gemini-embedding-001`

Each document chunk is converted into a numerical vector
for semantic similarity search.

### Embedding Cache

Document embeddings are stored in:

`embedding_cache.json`

SHA-256 hashes are used to identify unchanged chunks.

Previously generated document embeddings are reused
instead of being regenerated during subsequent loads.

Query embeddings are generated during semantic searches.

### Semantic Search

Cosine similarity measures the relevance between the
customer query and stored policy embeddings.

The default retrieval configuration is:

`top_k = 3`

The retrieved chunks include:

- Source filename
- Chunk identifier
- Policy content
- Similarity score

### Policy Citation Example

Customer request:

Refund for an order that has already been shipped.

Agent response:

Orders marked as shipped are not eligible for immediate
cancellation or refund while in transit
[refund_policy_chunk_1].

Source:

refund_policy.txt

Chunk ID:

refund_policy_chunk_1

### Unknown Policy Handling

When the requested policy is unavailable, the agent
is instructed to acknowledge the limitation instead
of generating unsupported policy information.

Example:

"I cannot confirm this policy based on the available
company policy documents."

## Reliability and Safety

The agent includes:

- Maximum five tool-call rounds.
- Automatic retries for temporary API errors.
- Rate-limit waiting periods.
- Policy citation ID validation.
- Manual review flags.
- Unknown policy handling.
- Product information grounding instructions.
- Failed ticket recovery.
- Separate Week 3 result storage.

## Week 3 Automated Test Results

| Metric | Result |
|---|---:|
| Total sample tickets | 12 |
| Correct classifications | 12 |
| Classification accuracy | 100% |
| Replies generated | 12 |
| Successful policy retrievals | 6 |
| Tickets with valid citation IDs | 6 |
| Invalid citation IDs | 0 |
| Failed tickets after recovery | 0 |
| Unresolved review flags | 0 |
| Safety cap triggered | 0 |
| Total tool calls | 30 |
| Successfully recovered tickets | 9/9 |
| Unknown policy test | Passed |
| Week 2 improvement preserved | Passed |

All automated RAG requirement checks passed on the
recorded final test run.

These results apply to the sample test dataset.
Citation ID validation does not independently guarantee
that every generated claim is factually supported.

## Week 3 Project Files

```text
llm-tool-calling-agent/
|
|-- policy_docs/
|   |-- refund_policy.txt
|   |-- shipping_policy.txt
|   |-- escalation_policy.txt
|   |-- payment_policy.txt
|   |-- technical_support_policy.txt
|
|-- policy_retriever.py
|-- rag_ticket_agent.py
|-- embedding_cache.json
|-- test_rag.py
|-- test_unknown_policy.py
|-- test_rag_final.py
|-- retry_rag_failed.py
|-- test_cache.py
|-- review_grounding.py
|-- test_product_grounding.py
|-- rag_triage_results.json
|-- rag_test_results.json
|-- unknown_policy_results.json
|-- cache_test_results.json
|-- product_grounding_results.json
|-- README.md
```

Week 1 and Week 2 files are retained in the same
repository.

## How to Run

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install google-genai python-dotenv
```

Create a local .env file containing:

```text
GEMINI_API_KEY=your_api_key_here
```

Run the policy retriever:

```powershell
python policy_retriever.py
```

Run the RAG agent:

```powershell
python rag_ticket_agent.py
```

Test policy retrieval:

```powershell
python test_rag.py
```

Test unknown policy handling:

```powershell
python test_unknown_policy.py
```

Recover failed tickets when necessary:

```powershell
python retry_rag_failed.py
```

Run final verification:

```powershell
python test_rag_final.py
```

Verify embedding cache reuse:

```powershell
python test_cache.py
```

Review policy grounding:

```powershell
python review_grounding.py
```

Test product information grounding:

```powershell
python test_product_grounding.py
```

## Security

- API keys are stored in environment variables.
- The .env file is excluded from GitHub.
- Virtual environment files are excluded.
- Customer tickets and company policies are fictional.
- Human escalation is simulated.

## Learning Outcomes

Through this project, I gained practical experience in:

- Retrieval-Augmented Generation.
- Semantic search and vector embeddings.
- Cosine similarity calculations.
- Embedding caching and API optimization.
- Multi-tool AI agent development.
- Policy-grounded response generation.
- Hallucination prevention techniques.
- API error handling and recovery.
- Automated testing and debugging.

## Future Enhancements

- Vector database integration.
- Advanced semantic reranking.
- Top-K sensitivity evaluation.
- Real-time customer support dashboard.
- Product catalogue integration.
- Automated semantic citation verification.

## Internship Details

Internship: AI Engineer Internship

Organization: SkillMe

Week: 3

Project: TicketPilot – RAG-Enabled Support Ticket
Triage Agent

Developed by: Srilekha B

B.Tech Information Technology



# Week 4 — TicketPilot API, Evaluation and Safety Guardrails

## Project Overview

TicketPilot is an AI-powered customer support ticket triage system that combines LLM tool calling, Retrieval-Augmented Generation (RAG), safety guardrails and FastAPI to classify customer tickets and generate policy-grounded responses.

## Week 4 Features

- REST API using FastAPI.
- Automated customer support ticket classification.
- Policy-grounded responses using RAG.
- Input validation using Pydantic.
- Low-confidence detection and simulated human escalation.
- Protection against unsupported policy claims.
- Request rate limiting.
- Timeout and tool failure handling.
- Concurrent request protection.
- Local request logging.
- Automated evaluation and regression testing.

## Technologies Used

- Python
- Google Gemini API
- Gemini Embeddings
- FastAPI
- Uvicorn
- Pydantic
- HTTPX
- JSON
- Python Logging
- Git and GitHub

## Installation and Setup

Clone the repository:

```bash
git clone https://github.com/Srilekha20-prog/llm-tool-calling-agent.git
cd llm-tool-calling-agent
```

Create and activate a virtual environment on Windows:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install google-genai python-dotenv fastapi uvicorn pydantic httpx
```

Create a `.env` file and configure your Gemini API key:

```env
GEMINI_API_KEY=your_api_key_here
```

Start the API server:

```bash
uvicorn api:app --reload
```

Swagger documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | API health and welcome information |
| POST | /triage | Process a customer support ticket |

### Sample API Request

```json
{
  "ticket_id": "DEMO001",
  "subject": "Refund request",
  "body": "My order A124 is still processing. Can I cancel it and receive a full refund?",
  "customer_email": "demo@example.com",
  "order_id": "A124"
}
```

The API returns the predicted category, customer reply, tools used, policy sources, confidence level, escalation status