# AI Lead Qualification & Routing System

A QuietGear Automation portfolio project that qualifies inbound business leads using n8n, OpenAI and PostgreSQL. It validates inbound requests, detects duplicates, evaluates the lead, stores qualification results and returns a route and priority for downstream sales processes.

This is a self-built demonstration system, not a client case study or a hosted production endpoint.

## Architecture

```mermaid
flowchart TD
    A[Authenticated POST webhook] --> B{Valid lead?}
    B -->|No| C[400 invalid lead]
    B -->|Yes| D[PostgreSQL duplicate lookup]
    D --> E{Already exists?}
    E -->|Yes| F[Duplicate response]
    E -->|No| G[Prepare lead fields]
    G --> H[OpenAI qualification + structured output parser]
    H --> I[Persist qualification in PostgreSQL]
    I --> J{Classification}
    J -->|Hot| K[Urgent sales]
    J -->|Warm| L[Sales follow-up]
    J -->|Cold| M[Nurture]
    J -->|Unexpected| N[Manual review]
    K & L & M & N --> O[Qualified webhook response]
    P[Separate error trigger] --> Q[Prepare execution error details]
    Q --> R[Log error to PostgreSQL]
```

## What the system does

- Authenticates an inbound webhook with an n8n Header Auth credential.
- Validates required name, email and message fields and checks email format.
- Checks PostgreSQL for the submitted email before making an AI request.
- Uses an OpenAI chat model and structured output parser to generate a score, classification, reason and recommended action.
- Stores the lead and qualification outcome using parameterized SQL.
- Routes hot, warm and cold classifications, with a manual-review route for unexpected classifications.
- Returns a JSON response to the requesting application.
- Logs failed workflow execution details through an independent error-handling workflow.

## Routing

| Classification | Route | Priority |
| --- | --- | --- |
| Hot | `urgent_sales` | high |
| Warm | `sales_follow_up` | normal |
| Cold | `nurture` | low |
| Unexpected classification | `manual_review` | review |

The workflow sets routing metadata in its response. It does not itself send outreach, create CRM tasks, or notify a salesperson.

## Repository

| Path | Purpose |
| --- | --- |
| [workflows/lead-qualification.json](workflows/lead-qualification.json) | Main 17-node n8n workflow |
| [workflows/lead-qualification-error-handler.json](workflows/lead-qualification-error-handler.json) | Separate three-node error handler |
| [database/schema.sql](database/schema.sql) | Minimal PostgreSQL demo schema inferred from the exported queries |
| [examples/lead.json](examples/lead.json) | Synthetic valid request |
| [examples/invalid-lead.json](examples/invalid-lead.json) | Synthetic invalid request |
| [tests/smoke-tests.md](tests/smoke-tests.md) | Manual integration test checklist |
| [tests/validate_exports.py](tests/validate_exports.py) | Offline structural and sanitization checks |

## Setup

Prerequisites: a recent n8n version supporting the exported node versions, PostgreSQL, and an OpenAI API credential with access to the configured chat model.

1. Create a dedicated PostgreSQL demo database. Run `database/schema.sql` in it and give the n8n database user only the access required for the two tables.
2. Import both workflow JSON files into n8n.
3. Create or select PostgreSQL credentials for **Check Existing Lead**, **Save Qualified Lead** and **Log Workflow Error**.
4. Configure the OpenAI credential on **OpenAI Chat Model**. The export uses `gpt-5-mini`; choose a compatible model if that model isn't available to your account.
5. Create a Header Auth credential and bind it to **Lead Intake Webhook**. Choose your own header name and secret. Keep the credential outside Git.
6. In the main workflow settings, select the imported **Lead Qualification Error Handler** as its error workflow. The original instance-specific workflow ID was removed intentionally.
7. Test against a fresh database with synthetic data before publishing the workflows. Use the webhook URL displayed by your n8n instance, not a URL from another environment.

### Example request

From Postman, send a POST request to the test webhook shown in the Lead Intake Webhook node. Set the header to the name and secret from your Header Auth credential, set Content-Type to application/json, and use [examples/lead.json](examples/lead.json) as the body. Start the test webhook listener first.

The body contains `name`, `email`, `company`, `message`, numeric `budget` and `timeline`.

An illustrative success response (the actual score and classification depend on the model):

```json
{
  "status": "qualified",
  "message": "Lead qualified and routed",
  "id": 1,
  "email": "alex@example.com",
  "score": 85,
  "classification": "hot",
  "route": "urgent_sales",
  "priority": "high"
}
```

Duplicate requests return `status: duplicate`; invalid requests return HTTP 400 with `status: error`.

## Security and deployment notes

The public exports are based on the original QuietGear workflow exports. Cached/pinned data, original credential references, original workflow and instance identifiers, and the instance-specific error workflow link have been removed. Both workflows import inactive; the webhook has a fresh identifier. Database parameter expressions use arrays, following the [n8n Postgres node documentation](https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.postgres/#use-query-parameters).

The model receives lead details, including name and email; use synthetic data for demonstrations and review your provider's data handling before deploying. Protect the webhook secret and database, restrict access to error logs, and avoid logging customer details or secrets in production.

This version performs an exact-email duplicate lookup. The suggested unique constraint protects against duplicate inserts, but simultaneous first-time submissions can still cause an insert error; production hardening should return an idempotent response in that case. Input length, budget and timeline validation, independent score/enum checks, prompt-injection resilience, rate limits, and a redacted error log policy should also be tested or strengthened before production use. The switch fallback is for unexpected classification values; it is not a guarantee of recovery from AI or database failures.

## Verification status

The two workflow exports were structurally checked offline. The demo database schema was derived from the queries rather than exported from a live database. The public version has not been re-imported and executed against live n8n, OpenAI and PostgreSQL in this publication session. See the test checklist for steps to verify behavior in your own environment.

Built by [QuietGear Automation](https://getquietgear.com).
