# Zeitgeist Agent - Architecture

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     ZEITGEIST AGENT                          │
│                      (agent.py)                              │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        │ orchestrates
                        ▼
        ┌───────────────────────────────────┐
        │   LangChain Agent Executor        │
        │   - Tool Calling                  │
        │   - Workflow Management           │
        │   - Error Handling                │
        └───────────┬───────────────────────┘
                    │
        ┌───────────┴────────────┐
        │                        │
        ▼                        ▼
┌──────────────┐        ┌──────────────┐
│   LLM Brain  │        │  Tool Layer  │
│              │        │              │
│  Gemini 1.5  │        │  Firecrawl   │
│     Pro      │        │    Tools     │
│              │        │              │
│ via Vertex   │        │ - Scrape     │
│     AI       │        │ - Search     │
└──────┬───────┘        └──────┬───────┘
       │                       │
       │                       │
       ▼                       ▼
┌──────────────┐        ┌──────────────┐
│  LangFuse    │        │  External    │
│ Observability│        │    APIs      │
│              │        │              │
│ - Traces     │        │ - Firecrawl  │
│ - Tokens     │        │ - LinkedIn   │
│ - Debug      │        │ - Web        │
└──────────────┘        └──────────────┘
```

---

## 🔄 Agent Workflow

```
INPUT: sprint_brief.json
  │
  ├─ User Context (topics, voice, LinkedIn URL)
  ├─ Research Sources (HN, Reddit)
  └─ Output Format Requirements
  │
  ▼
┌─────────────────────────────────────┐
│  STEP 1: INGEST BRIEF               │
│  Parse configuration and context    │
└────────────┬────────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│  STEP 2: ANALYZE USER VOICE         │
│  Tool: FirecrawlScrapeTool          │
│  Input: LinkedIn Profile URL        │
│  Output: User's writing style       │
└────────────┬────────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│  STEP 3: RESEARCH TRENDS            │
│  Tool: FirecrawlSearchTool          │
│  Input: Core topics keywords        │
│  Output: Trending discussions       │
└────────────┬────────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│  STEP 4: GENERATE IDEAS             │
│  LLM: Gemini 1.5 Pro                │
│  Task: Find intersection            │
│  Output: 10 raw ideas               │
└────────────┬────────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│  STEP 5: REFINE & FORMAT            │
│  LLM: Gemini 1.5 Pro                │
│  Task: Select top 3, structure      │
│  Output: JSON with 3 ideas          │
└────────────┬────────────────────────┘
             │
             ▼
OUTPUT: output_TIMESTAMP.json
  │
  ├─ Title
  ├─ Hook
  ├─ Key Points
  ├─ Call to Action
  └─ Reasoning
```

---

## 🧩 Component Details

### 1. Agent Orchestrator (`agent.py`)

**Responsibility:** Control flow and coordination

```python
class ZeitgeistAgent:
    - _load_brief()         # Parse config
    - _initialize_llm()     # Setup Gemini
    - _initialize_tools()   # Create Firecrawl tools
    - _create_agent()       # Build LangChain agent
    - run()                 # Execute workflow
```

**Key Features:**
- Environment validation
- LangFuse callback integration
- Error handling and logging
- Output formatting and persistence

---

### 2. Custom Tools (`tools/firecrawl_tools.py`)

#### FirecrawlScrapeTool

**Purpose:** Extract content from web pages

```python
Input: URL (string)
Process: Firecrawl API scrape
Output: Markdown content + metadata
```

**Use Case:** Analyze LinkedIn profiles for voice/style

#### FirecrawlSearchTool

**Purpose:** Find trending content across the web

```python
Input: Search query (string) + limit (int)
Process: Firecrawl API search
Output: Structured results with titles, URLs, descriptions
```

**Use Case:** Market research for trending topics

---

### 3. LLM Integration

**Model:** Google Gemini 1.5 Pro via Vertex AI

**Configuration:**
```python
temperature: 0.7      # Balance creativity/consistency
max_tokens: 8192      # Long-form output capacity
project: GCP_PROJECT  # Your Google Cloud project
```

**Role:** The "brain" that:
- Analyzes user voice from scraped content
- Synthesizes trends with user context
- Generates creative content ideas
- Refines and ranks ideas

---

### 4. Observability Layer

**Tool:** LangFuse (Cloud Hosted)

**Tracks:**
- Full execution traces (step-by-step)
- Tool calls (inputs + outputs)
- LLM generations (prompts + completions)
- Token usage (cost tracking)
- Latency metrics (performance)
- Error events (debugging)

**Access:** https://cloud.langfuse.com dashboard

---

## 🔌 External Dependencies

### APIs & Services

| Service | Purpose | Auth Method | Cost Model |
|---------|---------|-------------|------------|
| **Firecrawl** | Web scraping & search | API Key | Pay per request |
| **Google Vertex AI** | LLM inference | Service Account | Pay per token |
| **LangFuse** | Observability | API Keys (Public + Secret) | Free tier available |
| **LinkedIn** | User profile data | None (public scraping) | Free |
| **Web** | Market research | None (via Firecrawl) | Free |

---

## 📊 Data Flow

```
Configuration (JSON)
    ↓
Agent Initialization
    ↓
User Context → [Scrape Tool] → Profile Content
    ↓
Core Topics → [Search Tool] → Trending Content
    ↓
Profile + Trends → [LLM] → 10 Raw Ideas
    ↓
Raw Ideas → [LLM] → 3 Refined Ideas
    ↓
Structured Output (JSON)

(All steps traced in LangFuse)
```

---

## 🎯 Integration Points

### Input Sources
1. **sprint_brief.json** - Static configuration
2. **Environment Variables** - API credentials
3. **LinkedIn Profile** - Dynamic user data
4. **Web Search Results** - Dynamic market data

### Output Destinations
1. **Console** - Real-time logging
2. **JSON File** - Structured results
3. **LangFuse** - Trace data
4. **Pain Journal** - Manual documentation

---

## 🔐 Security & Configuration

### Secrets Management
- All API keys in `.env` (git-ignored)
- GCP service account key as file (not in env)
- No hardcoded credentials
- Environment validation on startup

### Configuration Layers
1. **Hard-coded defaults** - In agent.py
2. **sprint_brief.json** - User preferences
3. **.env** - API credentials
4. **Runtime overrides** - Environment variables

---

## 🚨 Error Handling Strategy

### Philosophy: "Fail Visibly"

This is a learning project, so we **intentionally** have minimal error recovery:

- ❌ No retries (see failures immediately)
- ❌ No fallbacks (understand dependencies)
- ❌ No silent failures (all errors logged)
- ✅ Clear error messages
- ✅ Full traces in LangFuse
- ✅ Verbose console output

### Where Errors Can Occur

1. **Setup Phase**
   - Missing API keys
   - Invalid credentials
   - Service unavailable

2. **Tool Execution**
   - Rate limits hit
   - Scraping failures
   - Empty search results
   - Malformed data

3. **LLM Generation**
   - Timeout/quota exceeded
   - Invalid response format
   - Context length exceeded

4. **Output Phase**
   - JSON serialization errors
   - File write failures

---

## 📈 Performance Characteristics

### Expected Latency (per run)

| Phase | Time | API Calls |
|-------|------|-----------|
| Setup | < 1s | 0 |
| Profile Scrape | 10-20s | 1 Firecrawl |
| Trend Search | 15-30s | 3-5 Firecrawl |
| Idea Generation | 30-60s | 1-2 LLM |
| Refinement | 20-40s | 1 LLM |
| **Total** | **~3-4 min** | **5-9 API calls** |

### Resource Usage

- **Network:** ~5-10 MB per run (scraped content)
- **Memory:** ~200-500 MB (LangChain + dependencies)
- **Tokens:** ~5,000-15,000 tokens per run
- **Cost:** ~$0.10-0.50 per run (estimated)

---

## 🔄 Extensibility Points

### Easy to Modify
- ✅ System prompt (agent behavior)
- ✅ Number of ideas generated
- ✅ Output format structure
- ✅ Search queries and sources

### Medium Difficulty
- ⚠️ Add new tools (requires LangChain knowledge)
- ⚠️ Change LLM model
- ⚠️ Modify workflow steps
- ⚠️ Add validation steps

### Hard to Change
- 🔴 Replace LangChain framework
- 🔴 Change observability system
- 🔴 Fundamentally alter agent architecture
- 🔴 Add multi-agent collaboration

---

## 🎓 Design Decisions & Tradeoffs

### Why LangChain?
**Pro:** Industry standard, good tool support, Vertex AI integration  
**Con:** Heavy abstraction, learning curve, debugging complexity

### Why Gemini 1.5 Pro?
**Pro:** Large context window, strong reasoning, GCP credits  
**Con:** Requires GCP setup, not the absolute latest model

### Why Firecrawl?
**Pro:** Clean API, handles JS rendering, returns markdown  
**Con:** Paid service, rate limits, potential scraping failures

### Why Hosted LangFuse?
**Pro:** No infrastructure management, fast setup  
**Con:** Another service to manage, data leaves localhost

---

## 🔍 Observability Design

### What We Track
- ✅ Every tool call (input → output)
- ✅ Every LLM generation (prompt → completion)
- ✅ Token usage and costs
- ✅ Latency for each step
- ✅ Full agent reasoning chain

### What We Don't Track (but could)
- ❌ User interactions (no UI)
- ❌ A/B test variations
- ❌ Quality metrics (subjective)
- ❌ Production usage patterns

---

## 💡 Future Enhancements

If this were a real product, we'd add:

1. **Caching** - Avoid re-scraping same profiles
2. **Rate Limiting** - Respect API limits
3. **Retry Logic** - Handle transient failures
4. **Batch Processing** - Multiple users at once
5. **Quality Scoring** - Rank ideas automatically
6. **Feedback Loop** - Learn from user preferences
7. **Multi-Source** - More than just Firecrawl
8. **Real-time Streaming** - Progressive results
9. **Cost Optimization** - Cheaper models for some steps
10. **Production Deployment** - API/web interface

But for this sprint, we keep it simple to **maximize learning**.

---

**This architecture is intentionally simple to expose pain points.** Every limitation is an opportunity to document what Kernel should solve.
