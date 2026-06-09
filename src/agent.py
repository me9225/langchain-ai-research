import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_groq import ChatGroq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is not set in environment variables")
if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY is not set in environment variables")


def create_research_agent():
    """
    Create a basic Research Agent with Tavily as a search tool using Groq API
    """
    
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

def run_research(topic: str, agent):
    """
    Execute a research search on a specific topic
    
    Args:
        topic: The topic to research
        agent: The Agent created by create_agent()
    
    Returns:
        str: Research results including sources
    """
    print(f"\n🔍 Starting research on topic: {topic}\n")
    
    query = f"""Please perform comprehensive research on the topic: {topic}

Do the following:
1. Perform multiple searches with different queries to achieve comprehensive coverage
2. Gather the most relevant sources
3. Summarize the key information you find
4. Present the findings in a structured format"""
    
    try:
        result = agent.invoke({"input": query})
        return result
    except Exception as e:
        print(f"Error while performing research: {str(e)}")
        return None

if __name__ == "__main__":
    print("✅ Agent initializing...")
    
    agent = create_research_agent()
    print("✅ Agent ready successfully!\n")
    
    topic = "What is LangChain and how is it used in AI development"
    result = run_research(topic, agent)
    
    if result:
        print("\n✅ Research completed successfully!")
        print(f"\nResult:\n{result}")
    else:
        print("❌ Research failed")
