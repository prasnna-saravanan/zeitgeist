"""
The Zeitgeist Agent: A multi-step AI agent for content ideation.

This agent executes a 5-step workflow:
1. Ingest the sprint brief configuration
2. Analyze user's LinkedIn profile for voice/style
3. Research trending market topics
4. Synthesize and generate 10 raw content ideas
5. Refine to top 3 ideas with structured output
"""

import json
import os
import re
from datetime import datetime
from typing import Any, Dict, List

from dotenv import load_dotenv
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_google_vertexai import ChatVertexAI

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from langfuse.callback import CallbackHandler

from tools import FirecrawlScrapeTool, FirecrawlSearchTool

# Load environment variables
load_dotenv()


class ZeitgeistAgent:
    """The main Zeitgeist Agent orchestrator."""
    
    def __init__(self, brief_path: str = "sprint_brief.json"):
        """Initialize the agent with configuration."""
        self.brief = self._load_brief(brief_path)
        self.llm = self._initialize_llm()
        self.tools = self._initialize_tools()
        self.agent_executor = self._create_agent()
        self.langfuse_handler = self._initialize_langfuse()
        
    def _load_brief(self, path: str) -> Dict[str, Any]:
        """Load the sprint brief configuration."""
        try:
            with open(path, 'r') as f:
                return json.load(f)
        except Exception as e:
            raise Exception(f"Failed to load sprint brief: {e}")
    
    def _initialize_llm(self) -> ChatVertexAI:
        """Initialize the Google Gemini model via Vertex AI."""
        try:
            return ChatVertexAI(
                model="gemini-2.0-flash-001",
                temperature=0.7,
                max_tokens=8192,
                project=os.getenv("GOOGLE_CLOUD_PROJECT"),
            )
        except Exception as e:
            raise Exception(f"Failed to initialize Vertex AI: {e}")
    
    def _initialize_tools(self) -> List:
        """Initialize the custom Firecrawl tools."""
        return [
            FirecrawlScrapeTool(),
            FirecrawlSearchTool(),
        ]
    
    def _initialize_langfuse(self) -> CallbackHandler:
        """Initialize LangFuse callback handler for observability."""
        try:
            handler = CallbackHandler(
                secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
                public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
                host=os.getenv("LANGFUSE_HOST"),
            )
            return handler
        except Exception as e:
            print(f"Warning: Failed to initialize LangFuse: {e}")
            return None
    
    def _create_agent(self) -> AgentExecutor:
        """Create the LangChain agent with tools."""
        
        # Create the system prompt that defines the agent's behavior
        system_prompt = """You are the Zeitgeist Agent, an expert content strategist and researcher.

Your mission is to help a technical founder generate high-signal LinkedIn content ideas by finding 
the intersection of their authentic voice and current market trends.

You have access to these tools:
- firecrawl_search: For finding trending URLs and discussions (returns list of URLs)
- firecrawl_scrape: For scraping individual page URLs to get FULL content (may fail for some sites)

Execute this workflow step-by-step:

STEP 1: UNDERSTAND THE MISSION
Read and internalize the user's context, voice characteristics, topics, and goals.

STEP 2: SEARCH FOR TRENDING CONTENT
Use firecrawl_search to find trending discussions for EACH of the user's core topics.
For example, search for "AI agents", "LLM applications", "developer tools", etc.
The search will return URLs with titles and descriptions.

STEP 3: DEEP DIVE INTO TOP ARTICLES
From your search results, identify the 3-5 most relevant/promising URLs.
Use firecrawl_scrape to get the FULL CONTENT from each of these URLs.

IMPORTANT: Some URLs may fail to scrape (paywalls, anti-bot protection, etc.).
- If a scrape fails, try 2-3 alternative URLs from your search results
- Use the search result titles and descriptions as context even if scraping fails
- Don't let scraping failures stop you - adapt and continue

STEP 4: GENERATE RAW IDEAS
Based on the user's voice characteristics AND whatever content you successfully gathered:
- If you got full content: use detailed insights from articles
- If scraping failed: use search titles/descriptions + general knowledge
Generate 10 raw content ideas that:
- Align with the user's voice (technical but accessible, opinionated but pragmatic, etc.)
- Address trending topics you discovered
- Offer unique perspectives based on user's expertise
- Fill gaps in current discussions
- Are timely and relevant (last 7 days)

STEP 5: REFINE & OUTPUT
Select the top 3 ideas and format them EXACTLY as JSON:
- Compelling title
- Attention-grabbing hook
- 3-5 key points
- Call to action
- Reasoning for why this topic is timely

CRITICAL OUTPUT FORMAT:
You MUST return ONLY valid JSON in this exact format (no extra text before or after):

```json
{{
  "ideas": [
    {{
      "title": "...",
      "hook": "...",
      "key_points": ["...", "...", "..."],
      "call_to_action": "...",
      "reasoning": "..."
    }}
  ]
}}
```

Be resilient: If tools fail, adapt and deliver value anyway. The user needs actionable ideas."""

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            MessagesPlaceholder("chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder("agent_scratchpad"),
        ])
        
        agent = create_tool_calling_agent(self.llm, self.tools, prompt)
        
        return AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            max_iterations=20,
            handle_parsing_errors=True,
        )
    
    def run(self) -> Dict[str, Any]:
        """Execute the full Zeitgeist workflow."""
        
        print("=" * 80)
        print("🚀 ZEITGEIST AGENT - STARTING")
        print("=" * 80)
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Goal: {self.brief['goal']}")
        print("=" * 80)
        print()
        
        # Prepare the input for the agent
        user_context = self.brief.get('user_context', {})
        research_sources = self.brief.get('research_sources', {})
        output_format = self.brief.get('output_format', {'total_ideas': 5})
        constraints = self.brief.get('constraints', {'max_ideas_generated': 10, 'refined_ideas_count': 3})
        
        # Build context information with safe defaults
        core_topics = user_context.get('core_topics', [])
        voice_chars = user_context.get('voice_characteristics', [])
        
        # Build research sources info with safe defaults
        hn_terms = []
        reddit_subs = []
        reddit_keywords = []
        if isinstance(research_sources, dict):
            hn_terms = research_sources.get('hacker_news', {}).get('search_terms', [])
            reddit_subs = research_sources.get('reddit', {}).get('subreddits', [])
            reddit_keywords = research_sources.get('reddit', {}).get('keywords', [])
        
        agent_input = f"""
    I need you to generate {output_format['total_ideas']} high-quality LinkedIn content ideas for me.

Here's my context:
- Name: {user_context.get('name', 'Technical Founder')}
- Core Topics: {', '.join(core_topics) if core_topics else 'AI, Developer tools, Engineering'}
- Voice Characteristics: {', '.join(voice_chars) if voice_chars else 'Technical but accessible'}

Research Sources to Consider:
- Hacker News - search for: {', '.join(hn_terms) if hn_terms else 'AI, developer tools'}
- Reddit subreddits: {', '.join(reddit_subs) if reddit_subs else 'r/programming, r/MachineLearning'}
- Keywords: {', '.join(reddit_keywords) if reddit_keywords else 'AI, tools'}

Please execute the 5-step workflow:
1. Understand my context and voice characteristics above
2. Use firecrawl_search to find trending content for EACH of my core topics
3. Use firecrawl_scrape to get FULL CONTENT from the 3-5 most promising URLs you find
4. Generate {constraints['max_ideas_generated']} initial ideas based on the full articles you read
5. Refine to the top {constraints['refined_ideas_count']} ideas with this JSON format:

{{
  "ideas": [
    {{
      "title": "compelling headline",
      "hook": "opening line that grabs attention", 
      "key_points": ["point 1", "point 2", "point 3"],
      "call_to_action": "how to engage readers",
      "reasoning": "why this topic is timely and relevant"
    }}
  ]
}}

IMPORTANT: 
- Actually scrape and read full articles using firecrawl_scrape before generating ideas
- Prioritize topics trending within the last 7 days
- Align all ideas with my voice characteristics
"""
        
        # Execute the agent with LangFuse tracing
        try:
            callbacks = [self.langfuse_handler] if self.langfuse_handler else []
            
            result = self.agent_executor.invoke(
                {"input": agent_input},
                config={"callbacks": callbacks}
            )
            
            print("\n" + "=" * 80)
            print("✅ ZEITGEIST AGENT - COMPLETED")
            print("=" * 80)
            
            return result
            
        except Exception as e:
            print(f"\n❌ Error during agent execution: {e}")
            raise


def main():
    """Main entry point for the Zeitgeist Agent."""
    
    # Validate environment variables
    required_env_vars = [
        "FIRECRAWL_API_KEY",
        "GOOGLE_CLOUD_PROJECT",
        "LANGFUSE_SECRET_KEY",
        "LANGFUSE_PUBLIC_KEY",
    ]
    
    missing_vars = [var for var in required_env_vars if not os.getenv(var)]
    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\nPlease copy .env.example to .env and fill in the values.")
        return
    
    try:
        # Create and run the agent
        agent = ZeitgeistAgent()
        result = agent.run()
        
        # Extract the actual output from the agent result
        output_text = result.get('output', '')
        
        # Try to extract JSON from the output
        ideas_json = None
        
        # Look for JSON in markdown code blocks
        json_match = re.search(r'```json\s*(.*?)\s*```', output_text, re.DOTALL)
        if json_match:
            try:
                ideas_json = json.loads(json_match.group(1))
                print("\n" + "=" * 80)
                print("✅ EXTRACTED IDEAS (JSON)")
                print("=" * 80)
                print(json.dumps(ideas_json, indent=2))
            except json.JSONDecodeError:
                pass
        
        # If no JSON found in code blocks, try to find it in the text
        if not ideas_json:
            # Look for anything that looks like JSON with "ideas" key
            json_match = re.search(r'\{[^}]*"ideas"[^}]*\[.*?\]\s*\}', output_text, re.DOTALL)
            if json_match:
                try:
                    ideas_json = json.loads(json_match.group(0))
                    print("\n" + "=" * 80)
                    print("✅ EXTRACTED IDEAS (JSON)")
                    print("=" * 80)
                    print(json.dumps(ideas_json, indent=2))
                except json.JSONDecodeError:
                    pass
        
        # Prepare the final output structure
        final_output = {
            "timestamp": datetime.now().isoformat(),
            "input": result.get('input', ''),
            "raw_output": output_text,
            "ideas": ideas_json.get('ideas', []) if ideas_json else [],
            "metadata": {
                "ideas_extracted": bool(ideas_json),
                "ideas_count": len(ideas_json.get('ideas', [])) if ideas_json else 0
            }
        }
        
        # Save output to file
        output_file = f"output_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_file, 'w') as f:
            json.dump(final_output, f, indent=2)
        
        print("\n" + "=" * 80)
        print("💾 OUTPUT SAVED")
        print("=" * 80)
        print(f"File: {output_file}")
        if ideas_json:
            print(f"Ideas extracted: {len(ideas_json.get('ideas', []))}")
            print("\nYour content ideas are ready!")
        else:
            print("⚠️  Warning: Could not extract structured JSON from output")
            print("Check the raw_output field in the saved file")
        
        # Also save a clean version with just the ideas if available
        if ideas_json:
            clean_file = f"ideas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(clean_file, 'w') as f:
                json.dump(ideas_json, f, indent=2)
            print(f"\nClean ideas JSON: {clean_file}")
        
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()
