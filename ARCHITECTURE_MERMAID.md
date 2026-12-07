# FinnacleDesk Architecture - Mermaid Diagrams

## Complete System Architecture

```mermaid
graph TB
    subgraph "👤 User Interface Layer"
        BROWSER[Web Browser<br/>127.0.0.1:8080]
        CHAT_UI[Chat Page<br/>ui/index.html<br/>- Text input<br/>- Receipt upload<br/>- Chat history]
        MANAGER_UI[Manager Dashboard<br/>approval_pages.py<br/>- Pending claims<br/>- Approve/Reject]
    end

    subgraph "🌐 API Layer - FastAPI main.py"
        API_CHAT[POST /api/chat<br/>Handle employee messages]
        API_SUBMIT[POST /api/submit-expense<br/>File expense claims]
        API_APPROVALS[GET /api/approvals<br/>List pending claims]
        API_DECIDE[POST /api/approvals/:id/decide<br/>Approve or reject]
    end

    subgraph "🎯 Handler Layer"
        HANDLER[handler.py<br/>Message Handler]
        HANDLER_STEPS["1. Validate employee (CSV)<br/>2. Detect receipt upload<br/>3. Guard safety check<br/>4. Receipt flow OR agent<br/>5. Add citations"]
        APPROVAL_HANDLER[approvals.py<br/>Approval Logic]
    end

    subgraph "🤖 Agent Layer - Module 3b"
        AGENT[agent.py<br/>LangGraph Agent]
        AGENT_STATE["State:<br/>- messages<br/>- steps<br/>- tool_results<br/>- ai_calls (max 4)"]
        MODEL_STEP[Model Step<br/>Gemini 2.0 Flash<br/>Function calling]
        TOOL_STEP[Tool Step<br/>Execute requested tools]
    end

    subgraph "🔧 Service Layer"
        RECEIPT_READER[receipt_reader.py<br/>Module 4<br/>Gemini Vision OCR<br/>Extract receipt data]
        HANDBOOK_SEARCH[handbook_search.py<br/>Module 2<br/>ChromaDB semantic search<br/>Return rule citations]
        CLAIM_RULES[claim_rules.py<br/>Module 5<br/>Business rules validation<br/>Amount/date/receipt checks]
        CLAIM_DECISION[claim_decision.py<br/>Module 5<br/>Auto-approve < ₹5000<br/>Escalate ≥ ₹5000]
        RECEIPT_FLOW[receipt_flow.py<br/>Module 4<br/>Confirm/correct/cancel flow]
    end

    subgraph "🛠️ Tool Integration - Module 3a/3b"
        MCP_RUNTIME[mcp_runtime.py<br/>MCP Session Management]
        MODEL_TOOLS[model_tools.py<br/>Tool Registry]
        TOOLS["Tools:<br/>- search_handbook<br/>- read_my_claims<br/>- submit_claim<br/>- approve_claim"]
    end

    subgraph "🛡️ Safety Layer"
        GUARD[guard.py<br/>Module 3b<br/>Safety checks<br/>Refusal logic]
    end

    subgraph "💾 Data Layer"
        CLAIMS_STORE[claims_store.py<br/>JSON storage<br/>data/claims.json]
        EMPLOYEES_CSV[employees.csv<br/>Employee validation<br/>Manager assignments]
        RECEIPTS_DIR[receipts/<br/>Image files<br/>PNG/JPEG/WebP]
        VECTOR_DB[(ChromaDB<br/>chroma_data/<br/>Handbook embeddings<br/>Module 2 index)]
        DECISIONS_LOG[decisions.json<br/>Approval/rejection log<br/>Audit trail]
    end

    subgraph "☁️ External Services"
        GEMINI[Google Gemini API<br/>- Text generation<br/>- Vision OCR<br/>- Function calling<br/>- Embeddings]
        LANGSMITH[LangSmith<br/>- Trace every message<br/>- Token counting<br/>- Cost tracking<br/>- Debug traces]
    end

    BROWSER --> CHAT_UI
    BROWSER --> MANAGER_UI
    
    CHAT_UI --> API_CHAT
    CHAT_UI --> API_SUBMIT
    MANAGER_UI --> API_APPROVALS
    MANAGER_UI --> API_DECIDE
    
    API_CHAT --> HANDLER
    API_SUBMIT --> HANDLER
    API_APPROVALS --> APPROVAL_HANDLER
    API_DECIDE --> APPROVAL_HANDLER
    
    HANDLER --> HANDLER_STEPS
    HANDLER_STEPS --> GUARD
    HANDLER_STEPS --> RECEIPT_FLOW
    HANDLER_STEPS --> AGENT
    
    AGENT --> AGENT_STATE
    AGENT --> MODEL_STEP
    MODEL_STEP --> TOOL_STEP
    TOOL_STEP --> MODEL_STEP
    
    TOOL_STEP --> MCP_RUNTIME
    MCP_RUNTIME --> MODEL_TOOLS
    MODEL_TOOLS --> TOOLS
    
    TOOLS --> HANDBOOK_SEARCH
    TOOLS --> CLAIMS_STORE
    TOOLS --> RECEIPT_FLOW
    TOOLS --> CLAIM_DECISION
    
    RECEIPT_FLOW --> RECEIPT_READER
    RECEIPT_FLOW --> CLAIM_DECISION
    
    CLAIM_DECISION --> CLAIM_RULES
    
    APPROVAL_HANDLER --> CLAIM_DECISION
    APPROVAL_HANDLER --> CLAIMS_STORE
    
    RECEIPT_READER --> GEMINI
    HANDBOOK_SEARCH --> VECTOR_DB
    CLAIM_RULES --> CLAIMS_STORE
    MODEL_STEP --> GEMINI
    
    HANDLER --> EMPLOYEES_CSV
    RECEIPT_READER --> RECEIPTS_DIR
    APPROVAL_HANDLER --> DECISIONS_LOG
    
    HANDLER --> LANGSMITH
    AGENT --> LANGSMITH

    style CHAT_UI fill:#e1f5ff,stroke:#0288d1,stroke-width:2px
    style MANAGER_UI fill:#e1f5ff,stroke:#0288d1,stroke-width:2px
    style HANDLER fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style AGENT fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    style GEMINI fill:#ffe0b2,stroke:#f57c00,stroke-width:3px
    style LANGSMITH fill:#fff9c4,stroke:#f9a825,stroke-width:2px
    style VECTOR_DB fill:#e0f2f1,stroke:#00897b,stroke-width:2px
    style GUARD fill:#ffebee,stroke:#c62828,stroke-width:2px
```

## Chat Message Flow Sequence

```mermaid
sequenceDiagram
    participant Employee
    participant FastAPI
    participant handler.py
    participant guard.py
    participant agent.py
    participant Gemini
    participant MCP Tools
    participant Storage
    participant LangSmith

    Employee->>FastAPI: POST /api/chat<br/>{message, thread_id}
    FastAPI->>handler.py: handle(message)
    
    Note over handler.py: Step 1: Validate employee
    handler.py->>Storage: Check employees.csv
    Storage-->>handler.py: Employee found
    
    Note over handler.py: Step 2: Check for receipt
    alt Receipt attached
        handler.py->>receipt_flow: start()
        Note over receipt_flow: Module 4 flow
        receipt_flow-->>handler.py: Waiting claim created
        handler.py-->>Employee: Please confirm receipt
    else No receipt
        Note over handler.py: Step 3: Safety check
        handler.py->>guard.py: refusal_for(message)
        guard.py-->>handler.py: OK / Refused
        
        alt Message refused
            handler.py-->>Employee: Refusal message
        else Message allowed
            Note over handler.py: Step 4: Run agent
            handler.py->>LangSmith: Start trace
            handler.py->>agent.py: answer(message)
            
            Note over agent.py: LangGraph loop (max 4 AI calls)
            loop Until done or max iterations
                agent.py->>Gemini: Generate with tools
                LangSmith-->>LangSmith: Log AI call + tokens
                Gemini-->>agent.py: Response + tool_calls[]
                
                opt Tools requested
                    agent.py->>MCP Tools: Execute tools
                    
                    alt search_handbook
                        MCP Tools->>Storage: Query ChromaDB
                        Storage-->>MCP Tools: Rules FIN-001, FIN-012
                    else read_my_claims
                        MCP Tools->>Storage: Query claims.json
                        Storage-->>MCP Tools: Employee's claims
                    end
                    
                    MCP Tools-->>agent.py: Tool results
                    LangSmith-->>LangSmith: Log tool calls
                end
            end
            
            agent.py-->>handler.py: Final reply + steps + tokens
            
            Note over handler.py: Step 5: Add citations
            handler.py->>handler.py: Extract rule IDs<br/>Calculate confidence
            handler.py->>LangSmith: Complete trace
            handler.py-->>Employee: Reply with sources
        end
    end
```

## Receipt Processing Flow (Module 4)

```mermaid
flowchart TD
    START([Employee uploads receipt photo]) --> TYPE{Image type?}
    
    TYPE -->|Not PNG/JPEG/WebP| ERROR1[❌ Return error:<br/>UNSUPPORTED_IMAGE_REPLY]
    TYPE -->|Valid| GEMINI[🤖 Gemini Vision OCR<br/>receipt_reader.read]
    
    GEMINI -->|OCR fails| ERROR2[❌ Return:<br/>READ_FAILED_REPLY]
    GEMINI -->|Success| EXTRACT[📋 Extract data:<br/>- vendor<br/>- date<br/>- total<br/>- category]
    
    EXTRACT --> SAVE[💾 Save to data/waiting_claims.json]
    SAVE --> ASK[💬 Ask employee to confirm:<br/>Show all extracted values]
    
    ASK --> WAIT{Employee response}
    
    WAIT -->|"Yes, file it"<br/>"Confirm"| VALIDATE[✅ Validate with claim_rules]
    WAIT -->|"total 1240"<br/>"date 2026-12-07"| CORRECT[✏️ Parse correction<br/>Update values]
    WAIT -->|"Cancel"<br/>"No"| CANCEL[🗑️ Delete from waiting_claims]
    
    CORRECT --> ASK
    CANCEL --> END1([❌ Cancelled])
    
    VALIDATE -->|Rules fail| AUTO_REJECT[❌ Auto-reject<br/>Log reason in decisions.json]
    VALIDATE -->|Rules pass| CHECK_AMOUNT{Amount?}
    
    CHECK_AMOUNT -->|< ₹5,000| AUTO_APPROVE[✅ Auto-approve<br/>File to claims.json]
    CHECK_AMOUNT -->|≥ ₹5,000| ESCALATE[⏫ Escalate to manager<br/>Add to pending queue]
    
    AUTO_REJECT --> NOTIFY_REJECT[📧 Notify employee]
    AUTO_APPROVE --> NOTIFY_APPROVE[📧 Notify employee]
    ESCALATE --> NOTIFY_PENDING[📧 Notify: waiting approval]
    
    NOTIFY_REJECT --> END2([❌ Rejected])
    NOTIFY_APPROVE --> END3([✅ Filed & Approved])
    NOTIFY_PENDING --> END4([⏳ Pending approval])
    
    style START fill:#e1f5ff,stroke:#0288d1,stroke-width:2px
    style GEMINI fill:#fff4e6,stroke:#f57c00,stroke-width:2px
    style VALIDATE fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style AUTO_APPROVE fill:#c8e6c9,stroke:#388e3c,stroke-width:2px
    style AUTO_REJECT fill:#ffcdd2,stroke:#c62828,stroke-width:2px
    style ERROR1 fill:#ffcdd2,stroke:#c62828,stroke-width:2px
    style ERROR2 fill:#ffcdd2,stroke:#c62828,stroke-width:2px
    style END3 fill:#c8e6c9,stroke:#388e3c,stroke-width:2px
    style END2 fill:#ffcdd2,stroke:#c62828,stroke-width:2px
```

## LangGraph Agent State Machine (Module 3b)

```mermaid
stateDiagram-v2
    [*] --> Initialize: Employee message arrives
    
    Initialize --> ModelStep: Create initial state<br/>messages = [user_message]<br/>ai_calls = 0
    
    state ModelStep {
        [*] --> CallGemini: Pass messages + tools
        CallGemini --> ParseResponse: Get Content object
        ParseResponse --> [*]: Update state
    }
    
    ModelStep --> CheckTools: Increment ai_calls
    
    state CheckTools {
        [*] --> HasToolCalls
        HasToolCalls --> CheckLimit: tool_calls present?
        CheckLimit --> NeedTools: ai_calls < MAX_AI_CALLS (4)
        CheckLimit --> HitLimit: ai_calls ≥ 4
        HasToolCalls --> NoTools: No tool_calls
    }
    
    CheckTools --> ToolStep: NeedTools = True
    CheckTools --> FinalReply: NoTools OR HitLimit
    
    state ToolStep {
        [*] --> ExecuteTools: For each tool_call
        ExecuteTools --> search_handbook: MCP tool
        ExecuteTools --> read_my_claims: MCP tool
        ExecuteTools --> submit_claim: MCP tool
        search_handbook --> FormatResult
        read_my_claims --> FormatResult
        submit_claim --> FormatResult
        FormatResult --> [*]: Append to tool_results
    }
    
    ToolStep --> ModelStep: Add tool results to messages
    
    FinalReply --> [*]: Return dict with:<br/>- reply: str<br/>- steps: list<br/>- tool_results: list<br/>- tokens: counts
    
    note right of Initialize
        State = TypedDict with:
        - messages: list[Content]
        - steps: list[dict]
        - tool_results: list
        - tool_calls: list
        - ai_calls: int
        - input_tokens: int
        - output_tokens: int
        - total_tokens: int
        - reply: str
    end note
    
    note right of ModelStep
        Uses model_tools.call_model()
        with Gemini 2.0 Flash
        System instruction from
        model_tools.py
    end note
    
    note right of ToolStep
        Uses mcp_runtime.call_tool()
        Passes employee_id in _meta
        Logs to LangSmith
    end note
```

## Approval Workflow (Module 5)

```mermaid
flowchart TD
    START([Claim filed from receipt]) --> DECISION[claim_decision.decide]
    
    DECISION --> RULES[claim_rules.decide_claim<br/>Apply business rules]
    
    RULES --> CHECK1{Has receipt?}
    CHECK1 -->|No & amount ≥ ₹500| FAIL1[❌ FAIL: NO_RECEIPT]
    CHECK1 -->|Yes or < ₹500| CHECK2{Amount valid?}
    
    CHECK2 -->|> ₹50,000| FAIL2[❌ FAIL: AMOUNT_TOO_HIGH]
    CHECK2 -->|≤ 0| FAIL3[❌ FAIL: INVALID_AMOUNT]
    CHECK2 -->|Valid| CHECK3{Date valid?}
    
    CHECK3 -->|> 90 days old| FAIL4[❌ FAIL: TOO_OLD]
    CHECK3 -->|Future date| FAIL5[❌ FAIL: FUTURE_DATE]
    CHECK3 -->|Valid| CHECK4{Category valid?}
    
    CHECK4 -->|Not in allowed list| FAIL6[❌ FAIL: INVALID_CATEGORY]
    CHECK4 -->|Valid| PASS[✅ PASS]
    
    FAIL1 --> AUTO_REJECT[Auto-reject claim]
    FAIL2 --> AUTO_REJECT
    FAIL3 --> AUTO_REJECT
    FAIL4 --> AUTO_REJECT
    FAIL5 --> AUTO_REJECT
    FAIL6 --> AUTO_REJECT
    
    PASS --> AMOUNT{Check amount}
    
    AMOUNT -->|< ₹5,000| AUTO_APPROVE[✅ Auto-approve<br/>Update status to 'approved'<br/>Log to decisions.json]
    AMOUNT -->|≥ ₹5,000| MANAGER_QUEUE[⏫ Send to manager<br/>Update status to 'pending'<br/>Add to approval queue]
    
    AUTO_REJECT --> LOG_REJECT[📝 Log decision:<br/>- outcome: rejected<br/>- reason: rule failure<br/>- decided_by: auto<br/>- timestamp]
    
    AUTO_APPROVE --> LOG_APPROVE[📝 Log decision:<br/>- outcome: auto_approved<br/>- decided_by: auto<br/>- timestamp]
    
    MANAGER_QUEUE --> DASHBOARD[Manager Dashboard<br/>GET /manager]
    
    DASHBOARD --> MANAGER_VIEW[📋 Manager views:<br/>- Claim details<br/>- Receipt image<br/>- Rules checked<br/>- Employee info]
    
    MANAGER_VIEW --> MANAGER_CLICK{Manager clicks}
    
    MANAGER_CLICK -->|Approve link| APPROVE_PAGE[GET /approve?t=token<br/>Show confirm page]
    MANAGER_CLICK -->|Reject link| REJECT_PAGE[GET /reject?t=token<br/>Show confirm page]
    
    APPROVE_PAGE --> APPROVE_CONFIRM[Manager clicks Confirm<br/>POST /approve]
    REJECT_PAGE --> REJECT_CONFIRM[Manager clicks Confirm<br/>POST /reject]
    
    APPROVE_CONFIRM --> RECORD_APPROVE[✅ Record approval:<br/>- outcome: approved<br/>- decided_by: manager_id<br/>- note: manager's note]
    
    REJECT_CONFIRM --> RECORD_REJECT[❌ Record rejection:<br/>- outcome: rejected<br/>- decided_by: manager_id<br/>- note: reason]
    
    RECORD_APPROVE --> UPDATE_APPROVED[Update claim status to 'approved']
    RECORD_REJECT --> UPDATE_REJECTED[Update claim status to 'rejected']
    
    LOG_REJECT --> END1([Claim rejected])
    LOG_APPROVE --> END2([Claim filed & approved])
    UPDATE_APPROVED --> END3([Manager approved])
    UPDATE_REJECTED --> END4([Manager rejected])
    
    style START fill:#e1f5ff,stroke:#0288d1,stroke-width:2px
    style RULES fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style AUTO_APPROVE fill:#c8e6c9,stroke:#388e3c,stroke-width:3px
    style AUTO_REJECT fill:#ffcdd2,stroke:#c62828,stroke-width:3px
    style FAIL1 fill:#ffcdd2,stroke:#c62828,stroke-width:2px
    style FAIL2 fill:#ffcdd2,stroke:#c62828,stroke-width:2px
    style FAIL3 fill:#ffcdd2,stroke:#c62828,stroke-width:2px
    style FAIL4 fill:#ffcdd2,stroke:#c62828,stroke-width:2px
    style FAIL5 fill:#ffcdd2,stroke:#c62828,stroke-width:2px
    style FAIL6 fill:#ffcdd2,stroke:#c62828,stroke-width:2px
    style DASHBOARD fill:#fff4e6,stroke:#f57c00,stroke-width:2px
    style END2 fill:#c8e6c9,stroke:#388e3c,stroke-width:2px
    style END3 fill:#c8e6c9,stroke:#388e3c,stroke-width:2px
    style END1 fill:#ffcdd2,stroke:#c62828,stroke-width:2px
    style END4 fill:#ffcdd2,stroke:#c62828,stroke-width:2px
```

## Module Progression (G.U.I.D.E. Workflow)

```mermaid
graph LR
    subgraph "Module 1: Foundation"
        M1A[FastAPI Setup<br/>main.py]
        M1B[Static UI<br/>ui/index.html]
        M1C[Basic /api/chat]
        M1A --> M1B --> M1C
    end
    
    subgraph "Module 2: Handbook Search"
        M2A[ChromaDB Setup<br/>build_index.py]
        M2B[Semantic Search<br/>handbook_search.py]
        M2C[Citations & Confidence]
        M2A --> M2B --> M2C
    end
    
    subgraph "Module 3a: Tools"
        M3A1[MCP Server<br/>finnacle_mcp_server/]
        M3A2[search_handbook tool]
        M3A3[read_my_claims tool]
        M3A1 --> M3A2 --> M3A3
    end
    
    subgraph "Module 3b: Agent"
        M3B1[Guard<br/>guard.py]
        M3B2[LangGraph Agent<br/>agent.py]
        M3B3[Tool Calling Loop]
        M3B1 --> M3B2 --> M3B3
    end
    
    subgraph "Module 4: Receipts"
        M4A[Gemini Vision OCR<br/>receipt_reader.py]
        M4B[Receipt Flow<br/>receipt_flow.py]
        M4C[Confirm/Correct/Cancel]
        M4A --> M4B --> M4C
    end
    
    subgraph "Module 5: Approvals"
        M5A[Business Rules<br/>claim_rules.py]
        M5B[Decision Engine<br/>claim_decision.py]
        M5C[Manager Dashboard<br/>approval_pages.py]
        M5A --> M5B --> M5C
    end
    
    subgraph "Module 6: Quality"
        M6A[Test Suite<br/>tests/]
        M6B[Evals & Recording<br/>evals/]
        M6C[CI/CD<br/>.github/workflows/]
        M6A --> M6B --> M6C
    end
    
    M1C --> M2A
    M2C --> M3A1
    M3A3 --> M3B1
    M3B3 --> M4A
    M4C --> M5A
    M5C --> M6A
    
    style M1A fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    style M2B fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style M3A2 fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    style M3B2 fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    style M4B fill:#fff4e6,stroke:#f57c00,stroke-width:2px
    style M5B fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    style M6B fill:#e0f2f1,stroke:#00897b,stroke-width:2px
```

## G.U.I.D.E. Stage Flow (Per Module)

```mermaid
flowchart TD
    START([Start Module]) --> READ_STATE{guide-state.md<br/>exists?}
    
    READ_STATE -->|Yes| RESUME[📖 Read state<br/>Resume from recorded stage]
    READ_STATE -->|No| CREATE_STATE[📝 Create guide-state.md<br/>Start from beginning]
    
    RESUME --> STAGE
    CREATE_STATE --> STAGE
    
    STAGE[📍 Current Stage] --> REQ{Requirements?}
    
    REQ -->|Not done| REQ_Q[📝 Write questions to<br/>requirement-verification-questions.md]
    REQ_Q --> REQ_WAIT[⏸️ STOP: Wait for student answers]
    REQ_WAIT -->|Answers received| REQ_DOC[📄 Write requirements.md:<br/>- Goals<br/>- Functional requirements<br/>- Guardrails<br/>- Tests]
    REQ_DOC --> REQ_CHECK[✅ Check against checklist]
    REQ_CHECK --> REQ_STOP[⏸️ STOP: Student approval needed]
    
    REQ -->|Done| STORIES{User Stories?}
    
    STORIES -->|Module requires| STORIES_DOC[📄 Write user stories<br/>One persona per file]
    STORIES_DOC --> STORIES_CHECK[✅ Check against checklist]
    STORIES_CHECK --> STORIES_STOP[⏸️ STOP: Student approval needed]
    
    STORIES -->|Not required or done| EXEC{Execution Plan?}
    
    EXEC -->|Not done| EXEC_DOC[📄 Write execution-plan.md:<br/>- Files to change<br/>- Tests to write<br/>- What NOT to do]
    EXEC_DOC --> EXEC_CHECK[✅ Check against checklist]
    EXEC_CHECK --> EXEC_STOP[⏸️ STOP: Student approval needed]
    
    EXEC -->|Done| CODE_PLAN{Code Gen Plan?}
    
    CODE_PLAN -->|Not done| CODE_PLAN_DOC[📄 Write code generation plan<br/>with checkboxes]
    CODE_PLAN_DOC --> CODE_PLAN_CHECK[✅ Check against checklist]
    CODE_PLAN_CHECK --> CODE_PLAN_STOP[⏸️ STOP: Student approval needed]
    
    CODE_PLAN -->|Done| CODE{Code & Test?}
    
    CODE -->|Not done| WRITE_CODE[💻 Write code<br/>Tick checkboxes as done]
    WRITE_CODE --> RUN_TESTS[🧪 Run tests:<br/>- Module tests<br/>- uv run check.py<br/>- POST /api/chat test]
    RUN_TESTS --> TEST_REPORT[📊 Write test report<br/>Quote real output]
    TEST_REPORT --> CODE_CHECK[✅ Check against checklist]
    CODE_CHECK --> CODE_STOP[⏸️ STOP: Student manual checks]
    
    CODE -->|Done| FINISH{Finish?}
    
    FINISH -->|Not done| AUDIT[📝 Write Finish entry in audit.md]
    AUDIT --> UPDATE_STATE[📝 Update guide-state.md]
    UPDATE_STATE --> KEY_CHECK[🔐 Check for API keys in staged files:<br/>git diff --cached --name-only | xargs grep...]
    KEY_CHECK --> SHOW_STAGED[📋 Show student staged files list]
    SHOW_STAGED --> FINISH_STOP[⏸️ STOP: Student commits]
    
    FINISH -->|Done| END([Module Complete])
    
    REQ_STOP --> |Student approves| STORIES
    STORIES_STOP --> |Student approves| EXEC
    EXEC_STOP --> |Student approves| CODE_PLAN
    CODE_PLAN_STOP --> |Student approves| CODE
    CODE_STOP --> |Student approves| FINISH
    FINISH_STOP --> |Student commits| END
    
    style START fill:#e1f5ff,stroke:#0288d1,stroke-width:2px
    style REQ_WAIT fill:#fff9c4,stroke:#f9a825,stroke-width:2px
    style REQ_STOP fill:#fff9c4,stroke:#f9a825,stroke-width:2px
    style STORIES_STOP fill:#fff9c4,stroke:#f9a825,stroke-width:2px
    style EXEC_STOP fill:#fff9c4,stroke:#f9a825,stroke-width:2px
    style CODE_PLAN_STOP fill:#fff9c4,stroke:#f9a825,stroke-width:2px
    style CODE_STOP fill:#fff9c4,stroke:#f9a825,stroke-width:2px
    style FINISH_STOP fill:#fff9c4,stroke:#f9a825,stroke-width:2px
    style END fill:#c8e6c9,stroke:#388e3c,stroke-width:2px
    style WRITE_CODE fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    style RUN_TESTS fill:#e0f2f1,stroke:#00897b,stroke-width:2px
```

## Data Storage Schema

```mermaid
erDiagram
    EMPLOYEE ||--o{ CLAIM : "submits"
    EMPLOYEE ||--o{ EMPLOYEE : "manages"
    CLAIM ||--o| RECEIPT : "has"
    CLAIM ||--o| DECISION : "receives"
    MANAGER ||--o{ DECISION : "makes"
    HANDBOOK_CHUNK ||--o{ RULE : "contains"

    EMPLOYEE {
        string employee_id PK "E12345"
        string name "John Doe"
        string email "john@finworks.local"
        string manager_id FK "E00123"
    }

    CLAIM {
        string id PK "claim_1234567890_abc123"
        string employee_id FK "E12345"
        float amount "1250.50"
        string category "travel|meals|office|other"
        date date "2026-12-05"
        string vendor "Airport Taxi"
        string description "Taxi to meeting"
        string receipt_path "receipts/claim_*.jpg"
        string status "waiting|pending|approved|rejected"
        datetime created_at "2026-12-09T10:30:00+05:30"
    }

    RECEIPT {
        string claim_id PK "claim_1234567890_abc123"
        string file_path "receipts/claim_*.jpg"
        string mime_type "image/jpeg"
        int file_size "245678"
    }

    DECISION {
        string claim_id PK "claim_1234567890_abc123"
        string outcome "approved|rejected|auto_approved"
        string reason "Within policy limits"
        string decided_by "E00123|auto"
        datetime decided_at "2026-12-09T14:45:00+05:30"
        string note "Optional manager note"
        array rules_checked "['FIN-001', 'FIN-012']"
    }

    MANAGER {
        string employee_id PK "E00123"
        string name "Jane Manager"
        int approval_limit "50000"
    }

    HANDBOOK_CHUNK {
        string id PK "chunk_001"
        string rule_id "FIN-001"
        string title "Travel Expenses"
        string content "Full rule text..."
        array embedding "768-dim vector"
        float similarity "0.85"
    }

    RULE {
        string rule_id PK "FIN-001"
        string category "travel"
        float amount_limit "50000"
        int receipt_required_above "500"
        int days_valid "90"
        string description "Travel expense policy"
    }
```

## Git History Structure

```mermaid
gitGraph
    commit id: "Initial commit"
    commit id: "Module 1: FastAPI setup"
    commit id: "Module 1: Chat endpoint"
    commit id: "Module 1 complete" tag: "module-1"
    
    commit id: "Start Module 2 (given starter)"
    commit id: "Module 2: ChromaDB setup"
    commit id: "Module 2: Semantic search"
    commit id: "Module 2 complete" tag: "module-2"
    
    commit id: "Start Module 3a (given starter)" type: HIGHLIGHT
    commit id: "Module 3a: MCP server"
    commit id: "Module 3a: Tools"
    commit id: "Module 3a complete" tag: "module-3a"
    
    commit id: "Start Module 3b (given starter)" type: HIGHLIGHT
    commit id: "Module 3b: Guard"
    commit id: "Module 3b: LangGraph agent"
    commit id: "Module 3b complete" tag: "module-3b"
    
    commit id: "Start Module 4 (given starter)" type: HIGHLIGHT
    commit id: "Module 4: Receipt reader"
    commit id: "Module 4: Receipt flow"
    commit id: "Module 4 complete" tag: "module-4"
    
    commit id: "Start Module 5 (given starter)" type: HIGHLIGHT
    commit id: "Module 5: Claim rules (YOUR CODE)"
    commit id: "Module 5: Decision engine"
    commit id: "Module 5: Manager dashboard"
    commit id: "Module 5 complete" tag: "module-5"
    
    commit id: "Start Module 6 (given starter)" type: HIGHLIGHT
    commit id: "Module 6: Test suite"
    commit id: "Module 6: Evals & recording"
    commit id: "Module 6 complete" tag: "module-6"
```

## Project Folder Structure

```mermaid
graph TD
    ROOT[FinnacleDesk/] --> MAIN[main.py<br/>FastAPI server<br/>Module 1]
    ROOT --> HANDLER[handler.py<br/>Message handler<br/>Orchestration]
    ROOT --> AGENT[agent.py<br/>LangGraph agent<br/>Module 3b]
    ROOT --> TOOLS[model_tools.py<br/>Tool registry<br/>Module 3a/3b]
    
    ROOT --> GUIDE_DOCS[guide-docs/<br/>Current module work]
    GUIDE_DOCS --> GD_STATE[guide-state.md<br/>Current stage]
    GUIDE_DOCS --> GD_AUDIT[audit.md<br/>Full conversation log]
    GUIDE_DOCS --> GD_DISC[discover/<br/>Requirements & plans]
    GUIDE_DOCS --> GD_BUILD[build/<br/>Code plans & tests]
    
    ROOT --> GUIDE_HIST[guide-history/<br/>Earlier modules]
    GUIDE_HIST --> GH_MOD2[module-2/<br/>Module 2 notes]
    GUIDE_HIST --> GH_MOD3A[module-3a/<br/>Module 3a notes]
    GUIDE_HIST --> GH_MOD3B[module-3b/<br/>Module 3b notes]
    
    ROOT --> UI[ui/<br/>Chat page frontend]
    UI --> UI_HTML[index.html<br/>Chat interface]
    UI --> UI_CSS[assets/style.css]
    UI --> UI_JS[assets/app.js]
    
    ROOT --> DATA[data/<br/>JSON storage]
    DATA --> DATA_EMP[employees.csv<br/>Employee validation]
    DATA --> DATA_CLAIMS[claims.json<br/>Filed claims]
    DATA --> DATA_WAIT[waiting_claims.json<br/>Unconfirmed receipts]
    DATA --> DATA_DEC[decisions.json<br/>Approval log]
    
    ROOT --> RECEIPTS[receipts/<br/>Receipt images]
    
    ROOT --> CHROMA[chroma_data/<br/>Vector DB]
    CHROMA --> CHROMA_IDX[Handbook index<br/>Module 2]
    
    ROOT --> HANDBOOK[handbook/<br/>Policy documents]
    HANDBOOK --> HB_FIN[finance-rules.md<br/>FIN-001 to FIN-030]
    
    ROOT --> MCP[finnacle_mcp_server/<br/>MCP tools Module 3a]
    MCP --> MCP_SERVER[server.py<br/>YOUR CODE]
    
    ROOT --> TESTS[tests/<br/>Test suite Module 6]
    TESTS --> TEST_HANDLER[test_handler.py]
    TESTS --> TEST_AGENT[test_agent.py]
    TESTS --> TEST_RULES[test_claim_rules.py]
    
    ROOT --> EVALS[evals/<br/>Eval cases Module 6]
    EVALS --> EVAL_CASES[cases.py]
    EVALS --> EVAL_REC[recordings/]
    
    ROOT --> CHECKLISTS[checklists/<br/>Module checklists]
    CHECKLISTS --> CL_MOD5[module-5.md<br/>Requirements checklist]
    
    ROOT --> ENV[.env<br/>API keys<br/>⚠️ NEVER COMMIT]
    ROOT --> GITIGNORE[.gitignore<br/>.env listed]
    
    style MAIN fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    style AGENT fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    style GUIDE_DOCS fill:#fff9c4,stroke:#f9a825,stroke-width:2px
    style MCP fill:#e8f5e9,stroke:#388e3c,stroke-width:3px
    style ENV fill:#ffcdd2,stroke:#c62828,stroke-width:3px
    style DATA fill:#e0f2f1,stroke:#00897b,stroke-width:2px
    style CHROMA fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
```

## LangSmith Trace Structure

```mermaid
graph TD
    TRACE[📊 Trace: One message] --> HANDLER_SPAN[handler.handle]
    
    HANDLER_SPAN --> VALIDATE[1. Validate employee<br/>employees.csv lookup]
    HANDLER_SPAN --> GUARD_SPAN[2. guard.refusal_for]
    HANDLER_SPAN --> AGENT_SPAN[3. agent.answer]
    HANDLER_SPAN --> CITATIONS[4. Add citations]
    
    AGENT_SPAN --> MODEL_CALL_1[🤖 Model Call 1<br/>Gemini 2.0 Flash]
    MODEL_CALL_1 --> TOKENS_1[📊 Tokens:<br/>Input: 1250<br/>Output: 180<br/>Cost: $0.0023]
    MODEL_CALL_1 --> TOOL_CALLS_1[Tool calls requested:<br/>search_handbook]
    
    TOOL_CALLS_1 --> TOOL_EXEC_1[🔧 Tool: search_handbook<br/>MCP call]
    TOOL_EXEC_1 --> CHROMA_QUERY[ChromaDB query<br/>Similarity search]
    CHROMA_QUERY --> TOOL_RESULT_1[Results: FIN-001, FIN-012]
    
    TOOL_RESULT_1 --> MODEL_CALL_2[🤖 Model Call 2<br/>With tool results]
    MODEL_CALL_2 --> TOKENS_2[📊 Tokens:<br/>Input: 1680<br/>Output: 240<br/>Cost: $0.0031]
    MODEL_CALL_2 --> FINAL_REPLY[Final reply with citations]
    
    FINAL_REPLY --> TRACE_END[📈 Trace complete<br/>Total tokens: 3350<br/>Total cost: $0.0054<br/>Duration: 2.3s]
    
    style TRACE fill:#fff9c4,stroke:#f9a825,stroke-width:3px
    style MODEL_CALL_1 fill:#ffe0b2,stroke:#f57c00,stroke-width:2px
    style MODEL_CALL_2 fill:#ffe0b2,stroke:#f57c00,stroke-width:2px
    style TOKENS_1 fill:#e1f5ff,stroke:#0288d1,stroke-width:2px
    style TOKENS_2 fill:#e1f5ff,stroke:#0288d1,stroke-width:2px
    style TOOL_EXEC_1 fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    style CHROMA_QUERY fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style TRACE_END fill:#c8e6c9,stroke:#388e3c,stroke-width:2px
```

---

## How to Use These Diagrams

### 📖 View on GitHub
All Mermaid diagrams render automatically when you view this file on GitHub.

### 💻 View Locally in VS Code
1. Install extension: "Markdown Preview Mermaid Support"
2. Open this file
3. Press `Ctrl+Shift+V` (Windows) or `Cmd+Shift+V` (Mac)

### 🌐 View Online
Copy any diagram to [Mermaid Live Editor](https://mermaid.live/) for interactive editing.

### 📸 Export to Images
```bash
# Install mermaid-cli
npm install -g @mermaid-js/mermaid-cli

# Export individual diagrams
mmdc -i ARCHITECTURE_MERMAID.md -o architecture.png

# Or extract and export single diagram
mmdc -i single-diagram.mmd -o diagram.png
```

### 📊 Use in Presentations
1. Export diagrams to PNG/SVG
2. Import into PowerPoint, Google Slides, or Keynote
3. Diagrams are vector-based and scale perfectly

---

## Diagram Legend

🌐 = External API  
💾 = Data Storage  
🤖 = AI Model  
🔧 = Tool/Service  
📋 = Document  
✅ = Approval/Success  
❌ = Rejection/Error  
⏸️ = Stop Point (Wait for Student)  
⏫ = Escalation  
📊 = Metrics/Tracing  

---

## Module-Specific Views

Each diagram shows how the modules integrate:

- **Module 1**: FastAPI + UI (blue)
- **Module 2**: ChromaDB + Search (purple)
- **Module 3a/3b**: MCP + Agent (green)
- **Module 4**: Receipt OCR (orange)
- **Module 5**: Approvals (pink)
- **Module 6**: Testing (teal)

The color coding is consistent across all diagrams.
