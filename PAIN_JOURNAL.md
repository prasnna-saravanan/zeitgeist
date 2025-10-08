 # Pain Journal: Zeitgeist Agent Sprint

**Project:** Building a multi-step AI agent with LangChain, Firecrawl, LangFuse, and Vertex AI  
**Week Of:** [Insert Date]  
**Mission:** Experience firsthand the "4 Pillars of Pain" that Kernel will solve

---

## The 4 Pillars of Pain

### 1. Integration Pain
*Difficulty connecting different tools, APIs, and services*

#### Pain Points Encountered:
- [x] **Dependency Conflict Hell**: Immediate conflict between `pydantic==2.10.5` and `langchain-google-vertexai==2.0.11` which requires `pydantic<2.10`. This is the classic Python dependency nightmare.
  - Error message wasn't immediately clear about which package needed what
  - Required loosening version constraints from `==` to `>=X,<Y`
  - This happens BEFORE writing any code - just setting up the environment

- [x] **API Version Breaking Changes**: Firecrawl upgraded from v3 to v4 with BREAKING API changes:
  - `app.scrape_url()` → `app.scrape()` (different parameters)
  - `app.search()` returns different data structure (SearchData object vs dict)
  - Old code: `result['data']` → New code: `result.web` and `result.news`
  - **NO VERSION WARNING** in package name or imports
  - Required reading source code and testing to discover correct API
  - Time wasted: ~30 minutes debugging "why isn't this working?"

- [x] **Template Escaping Hell**: LangChain's `ChatPromptTemplate` interprets `{ }` as variables:
  - Included JSON example in prompt with `{"ideas": [...]}`
  - LangChain tried to parse it as a template variable named `"\n  "ideas""`
  - Error message was cryptic: "missing variables {'\n  "ideas"'}"
  - Fix: Escape ALL curly braces with double braces `{{ }}`
  - **Hidden gotcha**: Not documented prominently in examples
  - Time wasted: ~15 minutes debugging cryptic error message

#### Time Wasted:
- ~10 minutes debugging dependency conflicts
- ~30 minutes debugging Firecrawl API version changes
- ~15 minutes debugging template escaping
- Total: ~55 minutes on integration issues alone
- Would have been worse without clear error messages from pip

#### Lessons Learned:
- Never pin exact versions (==) in requirements.txt for libraries that have their own dependencies
- Use version ranges that allow pip to resolve conflicts
- The Python packaging ecosystem is still a major pain point for integration
- **API version changes are INVISIBLE** - package name stays the same but API breaks
- Need to test tools independently before integrating into larger system
- **Template systems have hidden syntax rules** - always escape literal braces in LangChain prompts
- Error messages for template issues are confusing (shows internal parsing state)
- **Kernel Insight**: A tool that pre-checks dependency compatibility, API version changes, AND validates prompt templates would save hours

---

### 2. Data Quality Pain
*Issues with inconsistent, unreliable, or poorly structured data from external sources*

#### Pain Points Encountered:
- [ ] 

#### Time Wasted:
- 

#### Lessons Learned:
- 

---

### 3. Observability Pain
*Difficulty debugging, tracing, and understanding what the agent is actually doing*

#### Pain Points Encountered:
- [ ] 

#### Time Wasted:
- 

#### Lessons Learned:
- 

---

### 4. Extensibility Pain
*Challenges in adding new capabilities, modifying behavior, or adapting to new requirements*

#### Pain Points Encountered:
- [ ] 

#### Time Wasted:
- 

#### Lessons Learned:
- 

---

## Daily Log

### Day 1: [Date]
**Time Spent:** 
**What Worked:**
- 

**What Broke:**
- 

**Insights:**
- 

---

### Day 2: [Date]
**Time Spent:** 
**What Worked:**
- 

**What Broke:**
- 

**Insights:**
- 

---

## Summary of Learnings

### Biggest Surprise:


### Most Painful Moment:


### Most Valuable Insight for Kernel:


### Would I Use This Stack Again?

