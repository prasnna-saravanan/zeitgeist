# The Zeitgeist Agent

> A multi-step AI agent for personal content ideation - Built to experience the pain points of production AI systems.

## 🎯 Mission

This is **not** a commercial product. It's an intelligence-gathering sprint designed to experience firsthand the **4 Pillars of Pain** in AI agent development:

1. **Integration Pain** - Connecting LangChain, Firecrawl, LangFuse, and Vertex AI
2. **Data Quality Pain** - Dealing with inconsistent web data and API responses
3. **Observability Pain** - Understanding what the agent is actually doing
4. **Extensibility Pain** - Adapting and extending the system

## 🏗️ Architecture

### The Stack
- **Framework:** LangChain (agent orchestration)
- **LLM:** Google Gemini 1.5 Pro via Vertex AI
- **Data Ingestion:** Firecrawl (web scraping & search)
- **Observability:** LangFuse (hosted cloud)

### The Workflow

The agent executes a 5-step chain of thought:

1. **Ingest Brief** → Read `sprint_brief.json` for context and goals
2. **Search Trends** → Find trending URLs for each core topic
3. **Deep Analysis** → Scrape full content from 3-5 most relevant URLs
4. **Ideate** → Generate 10 raw content ideas at the intersection
5. **Refine** → Select top 3 and format as structured JSON

## 🚀 Quick Start

### Prerequisites

- Python 3.13+
- Google Cloud Project with Vertex AI enabled
- Firecrawl API key
- LangFuse account (cloud hosted)

### Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

3. **Update sprint brief:**
   Edit `sprint_brief.json` with your topics and voice characteristics.

4. **Run the agent:**
   ```bash
   python agent.py
   ```

### Environment Variables

```env
# Firecrawl
FIRECRAWL_API_KEY=fc-...

# Google Vertex AI
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json

# LangFuse (Hosted)
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_HOST=https://cloud.langfuse.com

# Optional: Override LinkedIn URL
LINKEDIN_PROFILE_URL=https://www.linkedin.com/in/yourprofile
```

## 📊 Output

The agent produces a JSON output with 3 refined content ideas:

```json
{
  "ideas": [
    {
      "title": "Why AI Agents Are the New APIs",
      "hook": "APIs transformed how we build software. AI agents are about to do the same thing again.",
      "key_points": [
        "The shift from request/response to autonomous execution",
        "Why observability becomes critical",
        "The new infrastructure requirements"
      ],
      "call_to_action": "What's your biggest challenge with AI agents?",
      "reasoning": "Hot topic on HN this week, aligns with your expertise in developer tools"
    }
  ]
}
```

## 🔍 Observability

All agent executions are traced in LangFuse. Check your dashboard at [cloud.langfuse.com](https://cloud.langfuse.com) to see:

- Full execution traces
- Tool calls and responses
- LLM generations
- Token usage
- Latency metrics

## 📝 Pain Journal

As you work with this project, **document every friction point** in `PAIN_JOURNAL.md`. This is the primary deliverable - understanding where the stack breaks down and why.

### Key Questions to Answer:

- Where did you waste time on non-core tasks?
- What documentation was confusing or missing?
- What errors were hard to debug?
- What would you change about the stack?

## 🛠️ Project Structure

```
zeitgeist/
├── agent.py              # Main agent orchestrator
├── sprint_brief.json     # Configuration and context
├── tools/
│   ├── __init__.py
│   └── firecrawl_tools.py  # Custom LangChain tools
├── requirements.txt      # Python dependencies
├── .env.example         # Environment template
├── PAIN_JOURNAL.md      # Your learnings (IMPORTANT!)
└── README.md           # This file
```

## 🎓 Learning Goals

By the end of this sprint, you should have direct experience with:

- ✅ Building a multi-step agent with LangChain
- ✅ Creating custom tools with proper schemas
- ✅ Integrating multiple external APIs
- ✅ Instrumenting for observability
- ✅ Debugging complex agent behaviors
- ✅ Understanding the real pain points of AI development

## 🚨 Known Limitations

This is a sprint project, not production code:

- ❌ No UI - command line only
- ❌ No deployment - runs locally
- ❌ Minimal error handling - we want to see where it breaks
- ❌ No retry logic - failure is a learning opportunity
- ❌ No caching - every run is fresh

## 📚 Resources

- [LangChain Docs](https://python.langchain.com/)
- [Firecrawl Docs](https://docs.firecrawl.dev/)
- [LangFuse Docs](https://langfuse.com/docs)
- [Vertex AI Docs](https://cloud.google.com/vertex-ai/docs)

## 💡 Next Steps

After this sprint:

1. Review your `PAIN_JOURNAL.md`
2. Identify the biggest pain points
3. Brainstorm how Kernel would solve them
4. Use this experience to inform product development

---

**Remember:** The goal isn't perfection. The goal is understanding. Every failure is data. Every frustration is insight. Document everything.
