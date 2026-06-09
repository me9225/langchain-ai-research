"""
Stage B: Agent with Human in the Loop (HITL) and Checkpointer
Integrates memory management and human approval workflows
"""

import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_groq import ChatGroq
from checkpointer import FileCheckpointer
from hitl_middleware import HITLContext

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is not set in environment variables")
if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY is not set in environment variables")


class ResearchAgentWithHITL:
    """
    Research Agent with Human in the Loop approval and checkpointing.
    Manages source discovery, user approval, and execution state persistence.
    """
    
    def __init__(self):
        self.checkpointer = FileCheckpointer()
        self.hitl_context = HITLContext()
        self.hitl_context.checkpointer = self.checkpointer
        self.agent = self._create_agent()
    
    def _create_agent(self):
        """Create the research agent with Groq and Tavily."""
        llm = ChatGroq(
            model="mixtral-8x7b-32768",
            temperature=0.3,
            api_key=GROQ_API_KEY,
            timeout=30,
            max_retries=2
        )
        
        tools = [
            TavilySearchResults(
                api_key=TAVILY_API_KEY,
                max_results=5
            )
        ]
        
        system_prompt = """You are an expert Research Agent. Your task is to gather information and reliable sources on selected topics.

Instructions:
1. Execute internet searches using the Tavily search tool with diverse queries
2. Gather multiple relevant and reliable sources on the topic
3. Analyze and summarize the key information found
4. Present findings in a structured format with references

Requirements:
- Perform multiple searches with varied keywords to ensure comprehensive coverage
- Prioritize sources: academic papers, official websites, recent articles
- Filter out irrelevant or biased sources
- Always cite sources and provide URLs
- Be concise but thorough in summaries"""
        
        agent = create_agent(
            model=llm,
            tools=tools,
            system_prompt=system_prompt
        )
        
        return agent
    
    def run_research_with_approval(self, topic: str, session_id: str = None):
        """
        Run research with Human in the Loop approval workflow.
        
        Args:
            topic: Research topic
            session_id: Optional session ID for checkpointing
        
        Returns:
            Dictionary with results and approvals
        """
        if not session_id:
            session_id = f"research_{topic[:20].replace(' ', '_')}"
        
        print(f"\n📋 Starting research session: {session_id}")
        print(f"🔍 Topic: {topic}\n")
        
        # Create initial state
        state = {
            "topic": topic,
            "stage": "research",
            "status": "running"
        }
        
        # Save initial checkpoint
        self.checkpointer.save_checkpoint(session_id, state)
        
        # Prepare query
        query = f"""Please perform comprehensive research on the topic: {topic}

Do the following:
1. Perform multiple searches with different queries to achieve comprehensive coverage
2. Gather the most relevant sources
3. Summarize the key information you find
4. Present the findings in a structured format

Format your response as a list of sources with:
- Title
- URL
- Brief summary
- Relevance score (1-10)"""
        
        print("⏳ Searching for sources...\n")
        
        try:
            # Run agent
            result = self.agent.invoke({"input": query})
            
            # Extract sources from result
            sources = self._extract_sources_from_result(result)
            
            if sources:
                print(f"\n✅ Found {len(sources)} sources\n")
                
                # Save discovered sources
                self.checkpointer.save_sources(session_id, sources)
                
                # Return sources for UI to handle approval
                # The UI will collect user approvals and call save_approvals()
                state["stage"] = "approval_pending"
                state["status"] = "awaiting_user_approval"
                state["sources_count"] = len(sources)
                self.checkpointer.save_checkpoint(session_id, state)
                
                return {
                    "success": True,
                    "topic": topic,
                    "total_sources": len(sources),
                    "sources": sources,  # Return all sources for UI to display
                    "session_id": session_id,
                    "stage": "approval_pending"
                }
            else:
                print("⚠️ No sources found in results")
                return {
                    "success": False,
                    "reason": "No sources found",
                    "session_id": session_id
                }
        
        except Exception as e:
            print(f"❌ Error during research: {str(e)}")
            state["status"] = "error"
            state["error"] = str(e)
            self.checkpointer.save_checkpoint(session_id, state)
            return {
                "success": False,
                "reason": f"Research error: {str(e)}",
                "session_id": session_id
            }
    
    def save_approvals(self, session_id: str, approved_sources: list, rejected_sources: list):
        """
        Save user approval decisions and finalize the research session.
        
        Args:
            session_id: Research session ID
            approved_sources: List of approved sources
            rejected_sources: List of rejected sources
        """
        try:
            # Save approval decisions
            self.checkpointer.save_approval(
                session_id,
                [s.get("title", "") for s in approved_sources],
                [s.get("title", "") for s in rejected_sources]
            )
            
            # Update final state
            state = {
                "topic": "Research topic",
                "stage": "complete",
                "status": "approved",
                "approved_count": len(approved_sources),
                "rejected_count": len(rejected_sources)
            }
            
            self.checkpointer.save_checkpoint(session_id, state)
            
            print(f"✅ Session {session_id} finalized: {len(approved_sources)} approved, {len(rejected_sources)} rejected")
            
        except Exception as e:
            print(f"❌ Error saving approvals: {str(e)}")
            raise
            self.checkpointer.save_checkpoint(session_id, state)
            return {
                "success": False,
                "error": str(e)
            }
    
    def _extract_sources_from_result(self, result) -> list:
        """
        Extract sources from Groq agent result with Tavily search.
        Handles structured data from Tavily search tool.
        """
        sources = []
        
        try:
            # The result structure from agent.invoke() with Tavily tool:
            # The agent returns the search results from Tavily in the output
            
            # Get the output from agent result
            output = result.get('output', '')
            
            # Check if output contains Tavily results (structured format)
            if isinstance(output, dict):
                # Direct dict with search results
                results = output.get('results', [])
            elif isinstance(output, str):
                # Try to parse string output - might contain JSON or formatted text
                import json
                try:
                    parsed = json.loads(output)
                    results = parsed.get('results', [])
                except:
                    # If not JSON, try to extract from text
                    results = []
            else:
                results = []
            
            # Convert Tavily results to our source format
            if results:
                for idx, item in enumerate(results[:10]):  # Max 10 sources
                    if isinstance(item, dict):
                        sources.append({
                            "title": item.get('title', f'Research Result {idx + 1}'),
                            "url": item.get('url', ''),
                            "content": item.get('content', item.get('snippet', item.get('text', ''))),
                            "relevance_score": max(1, 10 - idx)  # Decreasing relevance
                        })
                    elif isinstance(item, str):
                        # Fallback for string items
                        sources.append({
                            "title": f'Research Result {idx + 1}',
                            "url": '',
                            "content": item,
                            "relevance_score": max(1, 10 - idx)
                        })
            
            print(f"✅ Extracted {len(sources)} sources from agent result")
            return sources
            
        except Exception as e:
            print(f"❌ Error extracting sources: {str(e)}")
            import traceback
            traceback.print_exc()
            return []
    
    def resume_session(self, session_id: str):
        """Resume a previous research session from checkpoint."""
        print(f"\n📂 Resuming session: {session_id}")
        
        state = self.checkpointer.load_checkpoint(session_id)
        if state:
            print(f"✅ Loaded state: {state}")
            return state
        else:
            print("❌ Session not found")
            return None
    
    def list_sessions(self):
        """List all saved research sessions."""
        sessions = self.checkpointer.list_sessions()
        print(f"\n📋 Saved sessions: {len(sessions)}")
        for session in sessions:
            print(f"  - {session}")
        return sessions


if __name__ == "__main__":
    print("="*80)
    print("🤖 STAGE B: RESEARCH AGENT WITH HUMAN IN THE LOOP")
    print("="*80)
    
    agent_hitl = ResearchAgentWithHITL()
    
    # Example research with HITL
    topic = "What is LangChain and how is it used in AI development"
    result = agent_hitl.run_research_with_approval(topic)
    
    if result.get("success"):
        print("\n✅ RESEARCH COMPLETE")
        print(f"   Total sources found: {result['total_sources']}")
        print(f"   Approved sources: {len(result['approved_sources'])}")
        print(f"   Rejected sources: {result['rejected_count']}")
        print(f"   Session ID: {result['session_id']}")
    else:
        print(f"\n❌ Research failed: {result.get('reason', result.get('error', 'Unknown error'))}")
