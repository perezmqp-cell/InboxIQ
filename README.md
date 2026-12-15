# InboxIQ

### Intelligent Email Operations

InboxIQ is an AI-powered email management and business
process automation application designed to streamline
customer support operations.

The application integrates Gmail, generative AI, business
decision logic, and a persistent database to transform
incoming customer emails into actionable insights and
human-approved responses.

## Business Problem

Businesses receive large volumes of customer emails that
require manual classification, prioritization, response
drafting, and follow-up.

These repetitive tasks consume employee time and can
contribute to inconsistent responses and delayed support.

InboxIQ demonstrates how artificial intelligence and
workflow automation can streamline these operations
while maintaining human oversight.

## Key Features

- AI-powered email classification
- Automated priority detection
- Customer email summarization
- AI-generated response drafts
- Business decision and routing logic
- Gmail API integration
- OAuth 2.0 authentication
- On-demand inbox synchronization
- Duplicate email detection
- Human-in-the-loop response approval
- Approved email delivery through Gmail
- Duplicate-send protection
- Email delivery tracking
- Persistent SQLite database
- Interactive dashboard and analytics

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Google Gemini API | AI analysis and response generation |
| Gmail API | Email retrieval and delivery |
| OAuth 2.0 | Authorization |
| Streamlit | Interactive frontend |
| SQLite | Persistent database |
| SQL | Database operations |
| Pandas | Data processing |
| Plotly | Data visualization |
| CSS | Interface customization |
| JSON | Structured AI responses |

## Application Architecture

```mermaid
flowchart TD
    A[Gmail] --> B[Email Retrieval]
    B --> C[Duplicate Detection]
    C --> D[Gemini AI Engine]
    D --> E[Output Validation]
    E --> F[Business Decision Logic]
    F --> G[SQLite Database]
    G --> H[Streamlit Dashboard]
    H --> I[Human Review]
    I --> J[Approved Response]
    I --> K[Rejected Response]
    J --> L[Recipient Confirmation]
    L --> M[Gmail Response Delivery]
    M --> N[Delivery Tracking]
    N --> G
```

## Project Structure

```text
InboxIQ/
├── app.py
├── engine.py
├── database.py
├── gmail_integration.py
├── automation.py
├── style.css
├── .streamlit/
│   └── config.toml
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Application Modules

- app.py: Streamlit dashboard and user interface.
- engine.py: AI analysis, validation, and business logic.
- database.py: Database initialization and record management.
- gmail_integration.py: Gmail authorization, retrieval,
  parsing, and response delivery.
- automation.py: Email processing and workflow orchestration.
- style.css: Custom dashboard styling.

## Installation

Python 3.13 was used during development.

### 1. Create a virtual environment

```bash
python3 -m venv .venv
```

### 2. Activate the virtual environment

macOS or Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a .env file using .env.example as a template.

Add your own Gemini API key.

### 5. Configure Gmail integration

- Create a Google Cloud project.
- Enable the Gmail API.
- Configure the OAuth consent screen.
- Configure Gmail read-only and sending scopes.
- Add your authorized test account.
- Create desktop OAuth credentials.
- Download the credentials as credentials.json.
- Place the file in the project root.
- Create a Gmail label named InboxIQ-Test.
- Configure ALLOWED_TEST_RECIPIENTS in
  gmail_integration.py using your own test accounts.

Authorize the application using your test Gmail account.

### 6. Run the application

```bash
python -m streamlit run app.py
```

Alternatively, run the inbox synchronization pipeline
directly from the terminal:

```bash
python automation.py
```

## Security and Human Oversight

InboxIQ incorporates several safeguards:

- Environment-based API key management
- OAuth-based Gmail authorization
- Restricted test email retrieval
- Approved test recipient allowlist
- Structured AI output validation
- Human approval before email delivery
- Explicit sending confirmation
- Database-backed duplicate-send protection
- Manual verification of uncertain sending outcomes

Credentials, authorization tokens, and local database
files are excluded from version control.

## Current Limitations

InboxIQ V1.0 is a local, single-user portfolio MVP.

- Inbox synchronization is initiated on demand.
- Retrieval is limited to the first ten labeled messages.
- Email parsing primarily supports plain-text messages.
- Attachments and HTML-only emails are not supported.
- AI classifications and responses require human review.
- Gmail acceptance does not guarantee recipient delivery.
- Uncertain sending outcomes require manual verification.
- OAuth testing authorization may require renewal.
- Only fictional test messages should be processed.

Production use would require additional privacy controls,
authentication, monitoring, concurrency safeguards,
and verification of applicable API data-use requirements.

## Future Improvements

- Continuous inbox monitoring
- Email pagination
- Advanced email parsing
- Standardized email classification categories
- Multi-user authentication
- Role-based access control
- CRM integration
- Automated workflow notifications
- Cloud database integration
- Production deployment

## Project Status

Version 1.0 — Working local MVP.

Core functionality has been manually tested, including
email retrieval, AI analysis, database persistence,
duplicate detection, human approval, and email delivery.

## Developer

Marcus Perez

Computer Information Systems — AI & Analytics
Georgia State University

Focus Areas:
- AI Development
- AI Agents
- Business Process Automation
- Web Development
