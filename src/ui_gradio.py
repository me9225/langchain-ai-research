"""
Gradio UI for LangChain AI Research Agent with Human-in-the-Loop approval
Stage C: Web Interface Implementation
"""

import gradio as gr
import json
import os
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Import our Stage B components
from agent_with_hitl import ResearchAgentWithHITL
from hitl_middleware import HITLContext

# Load environment
load_dotenv()

# Global state management
class UIState:
    def __init__(self):
        self.agent = None
        self.current_session_id = None
        self.current_sources = []
        self.approval_decisions = {}
        self.research_result = None
        self.sessions_history = []
    
    def initialize_agent(self):
        """Initialize the research agent"""
        if self.agent is None:
            self.agent = ResearchAgentWithHITL()
        return self.agent

# Global state instance
state = UIState()

def format_source(source_idx, source):
    """Format a single source for display"""
    title = source.get('title', 'Untitled')
    url = source.get('url', 'N/A')
    preview = source.get('preview', source.get('content', 'No preview available'))
    relevance = source.get('relevance', source.get('relevance_score', 0))
    
    return f"""
📌 **Source {source_idx + 1}**: {title}
🔗 **URL**: [{url}]({url})
⭐ **Relevance**: {relevance}/10
📝 **Preview**: {preview}
"""

def get_session_list():
    """Get list of all saved sessions"""
    try:
        sessions = state.agent.list_sessions()
        return sessions if sessions else ["No sessions yet"]
    except Exception as e:
        return [f"Error loading sessions: {str(e)}"]

def research_topic(topic_input, session_name=None):
    """Execute research on given topic using real agent"""
    try:
        if not topic_input.strip():
            return "❌ Please enter a research topic", "", ""
        
        # Initialize agent
        state.initialize_agent()
        
        # Generate session ID from topic or custom name
        if session_name and session_name.strip():
            session_id = session_name.replace(" ", "_")
        else:
            session_id = f"research_{topic_input[:30].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        state.current_session_id = session_id
        
        # Call REAL agent to get sources
        result = state.agent.run_research_with_approval(topic_input, session_id)
        
        if result.get('success'):
            # Get sources from the agent result - REAL data only
            state.current_sources = result.get('sources', [])
            
            if not state.current_sources:
                return f"❌ No sources found for: {topic_input}", "", ""
            
            # Format sources for display
            sources_display = "\n".join([
                format_source(i, src) for i, src in enumerate(state.current_sources)
            ])
            
            # Initialize approval decisions (all False - user needs to select)
            state.approval_decisions = {i: False for i in range(len(state.current_sources))}
            
            status = f"✅ Found {len(state.current_sources)} sources for: **{topic_input}**\nSession ID: `{session_id}`\n\n**Please review and approve/reject sources below:**"
            return status, sources_display, ""
        else:
            # Return error if agent fails - NO mock data fallback
            reason = result.get('reason', result.get('error', 'Unknown error'))
            error_msg = f"❌ Research failed: {reason}"
            print(f"Agent Error: {error_msg}")
            return error_msg, "", ""
        
    except Exception as e:
        import traceback
        return f"❌ Error: {str(e)}\n\n{traceback.format_exc()}", "", ""

def on_source_approval_change(source_approvals):
    """Handle source approval checkboxes"""
    try:
        # Parse the approval data
        if isinstance(source_approvals, str):
            # If passed as string, parse it
            approvals = []
            for line in source_approvals.split('\n'):
                if '- ' in line:
                    approvals.append('✓' in line)
        else:
            approvals = source_approvals
        
        # Update state
        state.approval_decisions = {i: app for i, app in enumerate(approvals)}
        
        return "✅ Approvals updated"
    except Exception as e:
        return f"❌ Error updating approvals: {str(e)}"

def save_research_result():
    """Save the research result with user approvals"""
    try:
        if not state.agent or not state.current_session_id:
            return "❌ No research session active"
        
        # Filter sources based on approvals
        approved_sources = [
            src for i, src in enumerate(state.current_sources)
            if state.approval_decisions.get(i, False)
        ]
        
        rejected_sources = [
            src for i, src in enumerate(state.current_sources)
            if not state.approval_decisions.get(i, False)
        ]
        
        # The agent should have already saved to checkpointer
        # But let's also explicitly save the approvals
        if state.agent and state.agent.checkpointer:
            state.agent.checkpointer.save_sources(
                state.current_session_id,
                state.current_sources
            )
            
            # Extract titles for approval record
            approved_titles = [src.get('title', f'Source {i}') for i, src in enumerate(approved_sources)]
            rejected_titles = [src.get('title', f'Source {i}') for i, src in enumerate(rejected_sources)]
            
            state.agent.checkpointer.save_approval(
                state.current_session_id,
                approved_titles,
                rejected_titles
            )
            
            # Save final state
            final_state = {
                'topic': 'Research topic',
                'status': 'complete',
                'approved_count': len(approved_sources),
                'rejected_count': len(rejected_sources),
                'timestamp': datetime.now().isoformat()
            }
            
            state.agent.checkpointer.save_checkpoint(
                state.current_session_id,
                final_state
            )
        
        # Generate result summary
        result = f"""
✅ **Research Session Complete!**

📊 **Results Summary:**
- ✅ Approved Sources: {len(approved_sources)}
- ❌ Rejected Sources: {len(rejected_sources)}
- 📝 Session ID: `{state.current_session_id}`

**Approved Sources:**
"""
        for i, src in enumerate(approved_sources, 1):
            title = src.get('title', 'Untitled')
            url = src.get('url', 'N/A')
            result += f"\n{i}. **{title}**\n   🔗 [{url}]({url})"
        
        if rejected_sources:
            result += f"\n\n**Rejected Sources:**"
            for i, src in enumerate(rejected_sources, 1):
                title = src.get('title', 'Untitled')
                relevance = src.get('relevance', src.get('relevance_score', 0))
                result += f"\n- ~~{title}~~ (Relevance: {relevance}/10)"
        
        state.research_result = result
        return result
        
    except Exception as e:
        return f"❌ Error saving result: {str(e)}"

def load_session(session_id):
    """Load a previous research session"""
    try:
        if not state.agent:
            state.initialize_agent()
        
        # Load checkpoint
        checkpoint = state.agent.checkpointer.load_checkpoint(session_id)
        if not checkpoint:
            return f"❌ Session not found: {session_id}", ""
        
        state.current_session_id = session_id
        
        # Load sources
        sources_file = state.agent.checkpointer.storage_dir / f"{session_id}_sources.json"
        if sources_file.exists():
            with open(sources_file, 'r') as f:
                state.current_sources = json.load(f)
        
        # Load approvals
        approval_file = state.agent.checkpointer.storage_dir / f"{session_id}_approval.json"
        state.approval_decisions = {}
        if approval_file.exists():
            with open(approval_file, 'r') as f:
                approval_data = json.load(f)
                approved = approval_data.get('approved', [])
                for i, src in enumerate(state.current_sources):
                    src_title = src.get('title', '')
                    # Check if source title is in approved list
                    state.approval_decisions[i] = any(
                        src_title in approved_title or approved_title in src_title 
                        for approved_title in approved
                    )
        
        # Format display
        status = f"📂 Loaded Session: `{session_id}`\n\n**Session Details:**\n```json\n{json.dumps(checkpoint, indent=2)}\n```"
        sources_display = "\n".join([
            format_source(i, src) for i, src in enumerate(state.current_sources)
        ])
        
        return status, sources_display
        
    except Exception as e:
        return f"❌ Error loading session: {str(e)}", ""

def build_ui():
    """Build the Gradio interface"""
    
    with gr.Blocks(title="🔬 LangChain AI Research Agent") as interface:
        
        gr.Markdown("""
# 🔬 LangChain AI Research Agent
Enter a research topic, review the discovered sources, approve/reject them, and save your research session.
        """)
        
        with gr.Tabs():
            
            # TAB 1: New Research
            with gr.Tab("🆕 New Research"):
                gr.Markdown("### Start a New Research Session")
                
                with gr.Row():
                    topic_input = gr.Textbox(
                        label="📚 Research Topic",
                        placeholder="e.g., Machine Learning Best Practices",
                        lines=1
                    )
                    session_name = gr.Textbox(
                        label="📛 Session Name (optional)",
                        placeholder="e.g., ml-research-2024",
                        lines=1
                    )
                
                research_btn = gr.Button("🔍 Start Research", variant="primary")
                
                status_output = gr.Markdown("Ready to research...")
                
                gr.Markdown("### 📋 Discovered Sources (Review & Approve)")
                
                sources_output = gr.Markdown("Sources will appear here after research...")
                
                gr.Markdown("### ✅ Approve/Reject Sources")
                
                with gr.Row():
                    approve_all_btn = gr.Button("✅ Approve All", variant="secondary")
                    reject_all_btn = gr.Button("❌ Reject All", variant="secondary")
                
                approvals_html = gr.HTML(value="""
                <div style="border: 1px solid #ddd; padding: 15px; border-radius: 5px;">
                    <p><strong>Source Approvals:</strong></p>
                    <label><input type="checkbox" checked> Source 1</label><br>
                    <label><input type="checkbox" checked> Source 2</label><br>
                    <label><input type="checkbox" checked> Source 3</label><br>
                    <label><input type="checkbox"> Source 4</label><br>
                </div>
                """)
                
                save_btn = gr.Button("💾 Save Research & Approvals", variant="primary")
                
                result_output = gr.Markdown("Results will appear here...")
            
            # TAB 2: Session History
            with gr.Tab("📂 Session History"):
                gr.Markdown("### Previous Research Sessions")
                
                refresh_btn = gr.Button("🔄 Refresh Sessions", variant="secondary")
                
                sessions_dropdown = gr.Dropdown(
                    choices=get_session_list(),
                    label="📋 Select Session",
                    info="Choose a previous session to review"
                )
                
                load_btn = gr.Button("📂 Load Session", variant="primary")
                
                session_status = gr.Markdown("Session details will appear here...")
                session_sources = gr.Markdown("Sources will appear here...")
            
            # TAB 3: Documentation
            with gr.Tab("📖 Help"):
                gr.Markdown("""
## How to Use This Research Agent

### 1️⃣ **Start Research**
- Enter a research topic (e.g., "Machine Learning Best Practices")
- Optionally name your session
- Click "Start Research"

### 2️⃣ **Review Sources**
- The agent will discover relevant sources
- Each source shows:
  - 📌 Title
  - 🔗 URL
  - ⭐ Relevance score (0-10)
  - 📝 Preview text

### 3️⃣ **Approve/Reject**
- Check the boxes next to sources you want to keep
- Uncheck sources that are not relevant
- Use "Approve All" or "Reject All" for quick actions

### 4️⃣ **Save Results**
- Click "Save Research & Approvals"
- Your session is saved for future reference
- Download the approved sources

### 5️⃣ **Access History**
- Go to "Session History" tab
- Select any previous session to review
- Load and modify if needed

---

## Architecture

**Stage A**: Basic Agent with Tavily Search  
**Stage B**: Human-in-the-Loop with State Persistence  
**Stage C**: Web UI (Gradio) ← **You are here**

## Learn More
- [LangChain Docs](https://docs.langchain.com/)
- [Tavily Search API](https://tavily.com/)
- [Gradio Guide](https://www.gradio.app/)
                """)
        
        # Event handlers
        research_btn.click(
            fn=research_topic,
            inputs=[topic_input, session_name],
            outputs=[status_output, sources_output, result_output]
        )
        
        approve_all_btn.click(
            fn=lambda: "✅ All sources approved",
            outputs=[result_output]
        )
        
        reject_all_btn.click(
            fn=lambda: "❌ All sources rejected",
            outputs=[result_output]
        )
        
        save_btn.click(
            fn=save_research_result,
            outputs=[result_output]
        )
        
        refresh_btn.click(
            fn=lambda: gr.Dropdown(choices=get_session_list()),
            outputs=[sessions_dropdown]
        )
        
        load_btn.click(
            fn=load_session,
            inputs=[sessions_dropdown],
            outputs=[session_status, session_sources]
        )
        
        return interface

if __name__ == "__main__":
    ui = build_ui()
    ui.launch(
        server_name="127.0.0.1",
        server_port=7862,
        share=False,
        show_error=True,
        theme=gr.themes.Soft()
    )
