# FinnacleDesk Architecture - Beginner Guide

> **What is this?** This document explains how FinnacleDesk works using simple diagrams. Each diagram shows one part of the system in an easy-to-understand way.

---

## 🏢 What is FinnacleDesk?

FinnacleDesk is an **AI-powered chatbot** that helps employees with:
- Asking questions about company policies
- Submitting expense claims with receipt photos
- Getting expenses approved by managers

---

## 📱 How Users See FinnacleDesk

```mermaid
graph LR
    A[👤 Employee] -->|Opens browser| B[💬 Chat Page<br/>127.0.0.1:8080]
    B -->|Types message<br/>or uploads receipt| C[🤖 FinnacleDesk<br/>AI Assistant]
    C -->|Sends reply| B
    B -->|Shows answer| A
    
    style A fill:#e1f5ff,stroke:#0288d1,stroke-width:3px
    style B fill:#fff4e6,stroke:#f57c00,stroke-width:3px
    style C fill:#c8e6c9,stroke:#388e3c,stroke-width:3px
```

**Simple explanation:**
1. Employee opens a chat page in their browser
2. They type a question or upload a receipt photo
3. FinnacleDesk (the AI) thinks and replies
4. Employee sees the answer

---

## 🧩 The Three Main Parts

```mermaid
graph TB
    subgraph "🖥️ FRONTEND - What You See"
        UI[Chat Page<br/>HTML + CSS + JavaScript<br/>Like WhatsApp web]
    end
    
    subgraph "⚙️ BACKEND - The Brain"
        SERVER[FastAPI Server<br/>Python code running<br/>on your laptop]
    end
    
    subgraph "🤖 AI - The Smart Part"
        AI[Google Gemini<br/>The AI that understands<br/>and answers questions]
    end
    
    UI <-->|Sends messages<br/>Gets replies| SERVER
    SERVER <-->|Asks AI for help<br/>Gets smart answers| AI
    
    style UI fill:#e1f5ff,stroke:#0288d1,stroke-width:3px
    style SERVER fill:#fff4e6,stroke:#f57c00,stroke-width:3px
    style AI fill:#c8e6c9,stroke:#388e3c,stroke-width:3px
```

**Simple explanation:**
- **Frontend**: The chat page you see (like WhatsApp or Facebook Messenger)
- **Backend**: Python code that handles messages and stores data
- **AI**: Google's Gemini - the smart brain that understands questions

---

## 💬 What Happens When You Send a Message

```mermaid
sequenceDiagram
    participant 👤 Employee
    participant 💻 Chat Page
    participant 🏢 Server
    participant 🤖 AI Brain
    participant 📚 Handbook

    👤 Employee->>💻 Chat Page: Types: "What's the travel policy?"
    💻 Chat Page->>🏢 Server: Send message
    🏢 Server->>📚 Handbook: Search for "travel policy"
    📚 Handbook->>🏢 Server: Found rules FIN-001, FIN-012
    🏢 Server->>🤖 AI Brain: Answer using these rules
    🤖 AI Brain->>🏢 Server: "Travel expenses up to ₹50,000..."
    🏢 Server->>💻 Chat Page: Send reply
    💻 Chat Page->>👤 Employee: Shows answer
```

**Simple explanation:**
1. You type a question
2. Chat page sends it to the server
3. Server searches the handbook
4. AI brain writes a smart answer
5. You see the reply

---

## 📸 What Happens When You Upload a Receipt

```mermaid
flowchart TD
    START[👤 Employee uploads<br/>receipt photo] --> SEND[💻 Send to server]
    
    SEND --> OCR[🤖 AI reads the photo<br/>Like scanning with your phone]
    
    OCR --> EXTRACT[📋 AI finds:<br/>• Shop name<br/>• Date<br/>• Amount<br/>• What you bought]
    
    EXTRACT --> SHOW[💬 Shows you what it found:<br/>'Is this correct?']
    
    SHOW --> CHOICE{What do you do?}
    
    CHOICE -->|✅ Yes, correct| CHECK[⚖️ Check the rules]
    CHOICE -->|✏️ Fix amount/date| SHOW
    CHOICE -->|❌ Cancel| DELETE[🗑️ Delete it]
    
    CHECK --> AMOUNT{How much?}
    
    AMOUNT -->|Less than ₹5,000| APPROVE[✅ Auto-approved!<br/>No manager needed]
    AMOUNT -->|₹5,000 or more| MANAGER[📧 Sent to your manager<br/>Wait for approval]
    
    DELETE --> END1[Done]
    APPROVE --> END2[✅ Claim filed!]
    MANAGER --> END3[⏳ Waiting...]
    
    style START fill:#e1f5ff,stroke:#0288d1,stroke-width:3px
    style OCR fill:#fff4e6,stroke:#f57c00,stroke-width:2px
    style APPROVE fill:#c8e6c9,stroke:#388e3c,stroke-width:3px
    style MANAGER fill:#fff9c4,stroke:#f9a825,stroke-width:2px
    style DELETE fill:#ffcdd2,stroke:#c62828,stroke-width:2px
```

**Simple explanation:**
1. You take a photo of your receipt
2. AI reads the receipt (like a smart scanner)
3. AI shows you what it found
4. You confirm or fix any mistakes
5. If under ₹5,000: approved instantly
6. If ₹5,000 or more: your manager decides

---

## 🗂️ Where Data is Stored

```mermaid
graph TB
    subgraph "📁 Your Laptop Files"
        A[employees.csv<br/>List of all employees]
        B[claims.json<br/>All expense claims]
        C[receipts/<br/>Receipt photos]
        D[decisions.json<br/>Approval/rejection log]
        E[chroma_data/<br/>Searchable handbook]
    end
    
    subgraph "What's Stored"
        A --> A1[Employee ID, name,<br/>manager name]
        B --> B1[Amount, date, shop,<br/>approved or not]
        C --> C1[JPG/PNG files<br/>of receipts]
        D --> D1[Who approved,<br/>when, why]
        E --> E1[All company rules<br/>for quick search]
    end
    
    style A fill:#e1f5ff,stroke:#0288d1,stroke-width:2px
    style B fill:#fff4e6,stroke:#f57c00,stroke-width:2px
    style C fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style D fill:#c8e6c9,stroke:#388e3c,stroke-width:2px
    style E fill:#fff9c4,stroke:#f9a825,stroke-width:2px
```

**Simple explanation:**
- All data stays on your laptop (not on the internet)
- Files store employees, claims, receipts, and decisions
- Handbook is stored in a special way for fast searching

---

## 👔 Manager Approval Flow

```mermaid
flowchart LR
    A[💰 Expensive claim<br/>₹5,000+] --> B[📧 Manager gets notified]
    B --> C[👔 Manager opens<br/>approval page]
    C --> D{Manager decides}
    
    D -->|✅ Approve| E[Claim approved<br/>Employee notified]
    D -->|❌ Reject| F[Claim rejected<br/>Reason recorded]
    
    E --> G[Logged in<br/>decisions.json]
    F --> G
    
    style A fill:#fff4e6,stroke:#f57c00,stroke-width:2px
    style C fill:#e1f5ff,stroke:#0288d1,stroke-width:2px
    style E fill:#c8e6c9,stroke:#388e3c,stroke-width:3px
    style F fill:#ffcdd2,stroke:#c62828,stroke-width:3px
```

**Simple explanation:**
1. Big expenses need manager approval
2. Manager opens a special page
3. Manager sees the receipt and details
4. Manager clicks Approve or Reject
5. Decision is saved and employee is told

---

## 🧠 How the AI Brain Works

```mermaid
graph TD
    START[Employee asks:<br/>'What's the meal policy?'] --> AI{🤖 AI Brain<br/>thinks}
    
    AI --> TOOLS[🔧 AI can use tools:]
    
    TOOLS --> T1[📚 Search handbook<br/>for rules]
    TOOLS --> T2[📋 Read your claims<br/>history]
    TOOLS --> T3[💾 Submit new claim]
    
    T1 --> RESULT1[Found: FIN-005<br/>Meal policy rules]
    T2 --> RESULT2[Your past<br/>3 meal claims]
    T3 --> RESULT3[Claim saved<br/>in system]
    
    RESULT1 --> ANSWER[AI writes answer<br/>using the rules]
    RESULT2 --> ANSWER
    RESULT3 --> ANSWER
    
    ANSWER --> REPLY[💬 You see:<br/>'Meals up to ₹500<br/>per day, receipt<br/>needed if over ₹200']
    
    style START fill:#e1f5ff,stroke:#0288d1,stroke-width:3px
    style AI fill:#c8e6c9,stroke:#388e3c,stroke-width:3px
    style T1 fill:#fff4e6,stroke:#f57c00,stroke-width:2px
    style T2 fill:#fff4e6,stroke:#f57c00,stroke-width:2px
    style T3 fill:#fff4e6,stroke:#f57c00,stroke-width:2px
    style REPLY fill:#e1f5ff,stroke:#0288d1,stroke-width:3px
```

**Simple explanation:**
- AI doesn't know everything by itself
- It uses "tools" like search, read claims, submit claims
- It searches the handbook, finds the right rule
- Then writes an answer using that rule

---

## 🏗️ How the Course Builds FinnacleDesk (6 Modules)

```mermaid
graph TB
    M1[📦 Module 1<br/>BUILD THE BASICS<br/>• Web server<br/>• Chat page<br/>• Send/receive messages]
    
    M2[🔍 Module 2<br/>ADD SEARCH<br/>• Index the handbook<br/>• Search company rules<br/>• Show rule citations]
    
    M3[🤖 Module 3<br/>ADD AI BRAIN<br/>• Connect to Gemini<br/>• Let AI use tools<br/>• AI answers questions]
    
    M4[📸 Module 4<br/>ADD RECEIPTS<br/>• Upload photos<br/>• AI reads receipts<br/>• Confirm/correct data]
    
    M5[✅ Module 5<br/>ADD APPROVALS<br/>• Business rules (YOU CODE THIS!)<br/>• Auto-approve small amounts<br/>• Manager approval page]
    
    M6[🧪 Module 6<br/>ADD TESTING<br/>• Write tests<br/>• Check everything works<br/>• Deploy on GitHub]
    
    M1 --> M2
    M2 --> M3
    M3 --> M4
    M4 --> M5
    M5 --> M6
    
    style M1 fill:#e3f2fd,stroke:#1976d2,stroke-width:3px
    style M2 fill:#f3e5f5,stroke:#7b1fa2,stroke-width:3px
    style M3 fill:#e8f5e9,stroke:#388e3c,stroke-width:3px
    style M4 fill:#fff4e6,stroke:#f57c00,stroke-width:3px
    style M5 fill:#fce4ec,stroke:#c2185b,stroke-width:3px,stroke-dasharray: 5 5
    style M6 fill:#e0f2f1,stroke:#00897b,stroke-width:3px
```

**Simple explanation:**
- **Module 1**: Build the foundation (server + chat)
- **Module 2**: Add search through company handbook
- **Module 3**: Add AI brain that can answer questions
- **Module 4**: Add receipt photo uploads and reading
- **Module 5**: Add approval workflow (you write code here!)
- **Module 6**: Add tests and push to GitHub

**Note**: Module 5 has dashed border because that's where **YOU** write actual code!

---

## 📂 Project Folders - What's What

```mermaid
graph TD
    ROOT[📁 FinnacleDesk/<br/>Your project folder]
    
    ROOT --> CODE[📝 Python Files<br/>The code that runs]
    ROOT --> UI[🎨 ui/<br/>The chat page design]
    ROOT --> DATA[💾 data/<br/>Where info is saved]
    ROOT --> DOCS[📚 guide-docs/<br/>Kiro's work notes]
    ROOT --> HISTORY[📜 guide-history/<br/>Old module notes]
    
    CODE --> C1[main.py<br/>Starts the server]
    CODE --> C2[handler.py<br/>Handles messages]
    CODE --> C3[agent.py<br/>AI brain logic]
    
    UI --> U1[index.html<br/>Chat page]
    UI --> U2[style.css<br/>How it looks]
    
    DATA --> D1[employees.csv<br/>Employee list]
    DATA --> D2[claims.json<br/>All claims]
    DATA --> D3[receipts/<br/>Photos]
    
    DOCS --> DOC1[requirements.md<br/>What to build]
    DOCS --> DOC2[audit.md<br/>Conversation log]
    
    style ROOT fill:#e1f5ff,stroke:#0288d1,stroke-width:3px
    style CODE fill:#c8e6c9,stroke:#388e3c,stroke-width:2px
    style UI fill:#fff4e6,stroke:#f57c00,stroke-width:2px
    style DATA fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style DOCS fill:#fff9c4,stroke:#f9a825,stroke-width:2px
```

**Simple explanation:**
- **FinnacleDesk/**: Main folder with everything
- **Python files**: The code that makes it work
- **ui/**: The pretty chat page you see
- **data/**: Files that store claims and receipts
- **guide-docs/**: Notes Kiro writes while building
- **guide-history/**: Notes from finished modules

---

## 🔄 How Kiro Builds Each Module (G.U.I.D.E. Method)

```mermaid
flowchart TD
    START([📌 You paste<br/>module prompt]) --> Q[❓ Kiro asks<br/>6 questions]
    
    Q --> ANS[✍️ You answer<br/>the questions]
    
    ANS --> REQ[📋 Kiro writes<br/>Requirements:<br/>What to build]
    
    REQ --> APPROVE1{Do you<br/>approve?}
    
    APPROVE1 -->|No| FIX1[Kiro fixes it]
    FIX1 --> REQ
    APPROVE1 -->|✅ Yes| PLAN[📝 Kiro writes<br/>Execution Plan:<br/>How to build it]
    
    PLAN --> APPROVE2{Do you<br/>approve?}
    
    APPROVE2 -->|No| FIX2[Kiro fixes it]
    FIX2 --> PLAN
    APPROVE2 -->|✅ Yes| CODE[💻 Kiro writes<br/>the code]
    
    CODE --> TEST[🧪 Kiro runs<br/>tests]
    
    TEST --> APPROVE3{Tests pass?}
    
    APPROVE3 -->|No| FIX3[Kiro fixes bugs]
    FIX3 --> CODE
    APPROVE3 -->|✅ Yes| MANUAL[👀 You test it<br/>manually]
    
    MANUAL --> APPROVE4{Works<br/>correctly?}
    
    APPROVE4 -->|No| FIX4[Tell Kiro<br/>what's wrong]
    FIX4 --> CODE
    APPROVE4 -->|✅ Yes| COMMIT[📦 Kiro prepares<br/>for Git commit]
    
    COMMIT --> YOU_COMMIT[✅ You commit<br/>with git command]
    
    YOU_COMMIT --> END([🎉 Module done!])
    
    style START fill:#e1f5ff,stroke:#0288d1,stroke-width:3px
    style Q fill:#fff9c4,stroke:#f9a825,stroke-width:2px
    style REQ fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style PLAN fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style CODE fill:#c8e6c9,stroke:#388e3c,stroke-width:2px
    style TEST fill:#e0f2f1,stroke:#00897b,stroke-width:2px
    style END fill:#c8e6c9,stroke:#388e3c,stroke-width:3px
```

**Simple explanation:**
1. You paste the module instructions
2. Kiro asks questions to understand
3. Kiro writes what it will build (you approve)
4. Kiro writes how it will build (you approve)
5. Kiro writes the code and tests it
6. You test it manually
7. You save to Git when everything works

**Important**: Kiro **STOPS and WAITS** for your approval at each step!

---

## 🚀 How to Start FinnacleDesk

```mermaid
flowchart LR
    A[💻 Open Terminal<br/>in FinnacleDesk folder] --> B[⌨️ Type:<br/>uv run main.py]
    B --> C[✅ Server starts<br/>Running on 127.0.0.1:8080]
    C --> D[🌐 Open browser<br/>Go to 127.0.0.1:8080]
    D --> E[💬 Chat page opens!<br/>Start chatting]
    
    style A fill:#e1f5ff,stroke:#0288d1,stroke-width:2px
    style B fill:#fff4e6,stroke:#f57c00,stroke-width:2px
    style C fill:#c8e6c9,stroke:#388e3c,stroke-width:2px
    style D fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style E fill:#c8e6c9,stroke:#388e3c,stroke-width:3px
```

**Simple explanation:**
1. Open terminal (PowerShell on Windows, Terminal on Mac)
2. Type `uv run main.py` and press Enter
3. Wait for "Running on 127.0.0.1:8080"
4. Open browser and go to `127.0.0.1:8080`
5. Chat page appears and you can start!

**To stop**: Click terminal and press `Ctrl+C`

---

## 🔐 Important: Keep Your API Keys Safe!

```mermaid
graph TB
    A[🔑 API Keys] --> B[.env file<br/>On your laptop]
    
    B --> RULE1[✅ ALWAYS in .env file]
    B --> RULE2[❌ NEVER commit to Git]
    B --> RULE3[❌ NEVER share with anyone]
    B --> RULE4[❌ NEVER put in code files]
    
    style A fill:#ffcdd2,stroke:#c62828,stroke-width:3px
    style B fill:#fff9c4,stroke:#f9a825,stroke-width:3px
    style RULE1 fill:#c8e6c9,stroke:#388e3c,stroke-width:2px
    style RULE2 fill:#ffcdd2,stroke:#c62828,stroke-width:2px
    style RULE3 fill:#ffcdd2,stroke:#c62828,stroke-width:2px
    style RULE4 fill:#ffcdd2,stroke:#c62828,stroke-width:2px
```

**What are API keys?**
- Like passwords for Google Gemini and LangSmith
- Stored in `.env` file
- **Never** share them or put them in Git!

---

## 📊 Key Terms Explained Simply

| Term | Simple Meaning | Example |
|------|----------------|---------|
| **Frontend** | What you see in the browser | The chat page |
| **Backend** | Code that runs on your laptop | Python server |
| **API** | How frontend talks to backend | Sending/receiving messages |
| **AI Model** | The smart brain (Google Gemini) | Answers questions |
| **Receipt OCR** | AI reading text from photos | Like scanning with your phone |
| **ChromaDB** | Smart search through handbook | Google search for company rules |
| **LangGraph** | Lets AI use tools to help you | AI can search, read, submit |
| **127.0.0.1** | "This computer" (your laptop) | Not on the internet |
| **Port 8080** | The "door" the server listens at | Like apartment number |
| **Git** | Saves history of your work | Like "Save As" for code |
| **Commit** | Save a version in Git | Checkpoint in your work |
| **Tag** | Label on a finished module | module-1, module-2, etc. |

---

## ❓ Common Questions

### Q: Where does FinnacleDesk run?
**A**: On your laptop only! No one else can access it. That's why we use `127.0.0.1`.

### Q: Does it need internet?
**A**: Yes, but only to talk to Google Gemini (the AI brain). Your data stays on your laptop.

### Q: What is Kiro?
**A**: Kiro is the AI assistant (like ChatGPT) that writes the code FOR YOU. You just review and approve.

### Q: Do I need to know Python?
**A**: No! Kiro writes all the code. You just understand what it does and test it works.

### Q: What do I actually write?
**A**: Only 2 small pieces:
- Module 3a: MCP server (tool definitions)
- Module 5: Business rules (claim_rules.py)

### Q: What if something breaks?
**A**: Tell Kiro what's wrong. It will fix it. Never click "Revert changes"!

---

## 🎯 Summary - The Big Picture

```mermaid
graph TB
    YOU[👤 You - The Student] -->|Give instructions| KIRO[🤖 Kiro - AI Assistant]
    KIRO -->|Writes code| PROJECT[📦 FinnacleDesk Project]
    PROJECT -->|You test| BROWSER[🌐 Browser<br/>127.0.0.1:8080]
    BROWSER -->|Works?| YOU
    YOU -->|✅ Approve & Commit| GIT[📚 Git - Code History]
    GIT -->|Push| GITHUB[☁️ GitHub - Online Copy]
    
    style YOU fill:#e1f5ff,stroke:#0288d1,stroke-width:3px
    style KIRO fill:#c8e6c9,stroke:#388e3c,stroke-width:3px
    style PROJECT fill:#fff4e6,stroke:#f57c00,stroke-width:3px
    style GITHUB fill:#f3e5f5,stroke:#7b1fa2,stroke-width:3px
```

**The complete flow:**
1. **You** tell Kiro what to build (paste module instructions)
2. **Kiro** writes all the code for you
3. **You** test it in the browser
4. If it works, **you** save to Git
5. **You** push to GitHub (your online portfolio)

---

## 🎓 Ready to Start!

You now understand:
- ✅ What FinnacleDesk does
- ✅ How the AI brain works
- ✅ How receipts are processed
- ✅ How approvals work
- ✅ How the 6 modules build on each other
- ✅ How Kiro helps you build it
- ✅ What you need to do (mostly review and approve!)

**Next step**: Start Module 1 and let Kiro build your first AI assistant! 🚀
