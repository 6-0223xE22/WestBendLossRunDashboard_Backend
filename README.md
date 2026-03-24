# West Bend Loss Run Dashboard

An Azure Functions-based pipeline that automatically processes insurance Loss Run PDF reports uploaded to Azure Blob Storage. It extracts structured claims data using Azure OpenAI (GPT-4o), validates it with Pydantic models, and stores the results in an Azure SQL Database.

## Architecture

```
Azure Blob Storage (PDF Upload)
        │
        ▼
Azure Functions (Blob Trigger)
        │
        ▼
PDF Text Extraction (pdfplumber)
        │
        ▼
Azure OpenAI GPT-4o (Structured Data Extraction)
        │
        ▼
Pydantic Validation
        │
        ▼
Azure SQL Database (ClaimsData Table)
```

## Prerequisites

- **Python 3.9+**
- **Azure Functions Core Tools v4** — [Install guide](https://learn.microsoft.com/en-us/azure/azure-functions/functions-run-local)
- **Azure Subscription** with the following services provisioned:
  - Azure Storage Account (with a blob container named `lossrundashboard`)
  - Azure OpenAI Service (with a `gpt-4o` deployment)
  - Azure SQL Database

## Project Structure

```
├── function_app.py          # Azure Functions entry point (Blob trigger)
├── host.json                # Azure Functions host configuration
├── requirements.txt         # Python dependencies
├── .env.example             # Environment variable template
├── local.settings.json.example  # Azure Functions local settings template
│
├── model/
│   └── pydantic_model.py    # Pydantic schema for LossRunClaim
│
├── prompts/
│   └── lossrun_prompt.txt   # LLM prompt template for data extraction
│
├── services/
│   ├── extract_data.py      # Orchestrates PDF → LLM → SQL pipeline
│   ├── pdf_utils.py         # PDF text extraction using pdfplumber
│   └── sql_writer.py        # Inserts structured records into Azure SQL
│
└── utils/
    └── logger.py            # Centralized logging setup
```

## Setup Instructions

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd WestBendLossRunDashboard
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example files and fill in your credentials:

```bash
cp .env.example .env
cp local.settings.json.example local.settings.json
```

Edit `.env` with your Azure credentials:

| Variable | Description |
|---|---|
| `AZURE_STORAGE_CONNECTION_STRING` | Connection string for your Azure Storage Account |
| `AZURE_STORAGE_CONTAINER_NAME` | Blob container name (default: `lossrundashboard`) |
| `AZURE_OPENAI_KEY` | API key for Azure OpenAI |
| `AZURE_OPENAI_ENDPOINT` | Endpoint URL for Azure OpenAI |
| `DB_SERVER` | Azure SQL server hostname |
| `DB_PORT` | SQL Server port (default: `1433`) |
| `DB_NAME` | Database name |
| `DB_USER` | Database username |
| `DB_PASSWORD` | Database password |

Edit `local.settings.json` with your `AzureWebJobsStorage` connection string.

### 5. Run locally

```bash
func start
```

The function triggers automatically when a PDF is uploaded to the `lossrundashboard` blob container.

## How It Works

1. A Loss Run PDF is uploaded to the `lossrundashboard` Azure Blob Storage container.
2. The **Blob Trigger** fires and downloads the PDF.
3. **pdfplumber** extracts text from all pages.
4. The extracted text is sent to **Azure OpenAI GPT-4o** with a structured prompt to parse claims data.
5. The LLM response is validated against the **Pydantic `LossRunClaim` model**.
6. Validated records are inserted into the **Azure SQL `ClaimsData` table**.

## Azure SQL Table Schema

The `ClaimsData` table should have the following columns:

| Column | Type |
|---|---|
| PolicyNumber | NVARCHAR |
| PolicyPeriod | NVARCHAR |
| PolicyType | NVARCHAR |
| PolicyTerm | NVARCHAR |
| AccountName | NVARCHAR |
| Carriers | NVARCHAR |
| ClaimNumber | NVARCHAR |
| ClaimDate | DATE |
| LossType | NVARCHAR |
| LossDescription | NVARCHAR |
| LossLocation | NVARCHAR |
| ClaimTypeAnalysis | NVARCHAR |
| LossPaid | FLOAT |
| ExpensePaid | FLOAT |
| MedicalPaid | FLOAT |
| TotalPaid | FLOAT |
| TotalReserve | FLOAT |
| Recovery | FLOAT |
| TotalIncurred | FLOAT |
| HighestIncurred | FLOAT |
| TotalIncurredPerYear | FLOAT |
| TotalClaims | INT |
| LossYear | NVARCHAR |
| LossPeriod | NVARCHAR |
| AccidentDate | DATE |
| ResolutionTime | INT |
| PolicyEffective | DATE |

## Deployment

Deploy to Azure using Azure Functions Core Tools:

```bash
func azure functionapp publish <YOUR_FUNCTION_APP_NAME>
```

Ensure your Azure Function App has the following **Application Settings** configured (matching your `.env` variables):
- `AzureWebJobsStorage`
- `AZURE_STORAGE_CONNECTION_STRING`
- `AZURE_STORAGE_CONTAINER_NAME`
- `AZURE_OPENAI_KEY`
- `AZURE_OPENAI_ENDPOINT`
- `DB_SERVER`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`

## License

MIT
