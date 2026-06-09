# 🚀 Quick Reference - Commands & Entry Points

## Getting Started (First Time)

### 1. Setup Environment
```bash
# Navigate to project
cd c:\Users\USER\Desktop\Projects\AIAgents\langchain-ai-research

# Create/activate virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
# Edit .env with your API keys
```

### 2. Verify Installation
```bash
# Test Stage B demo (should create 3 checkpoint files)
python src/demo_hitl_simple.py

# Test Stage C UI (should show Gradio interface)
python src/ui_gradio.py
# Open: http://localhost:7861
```

---

## Running the Application

### Demo Mode (No API calls needed)
```bash
python src/demo_hitl_simple.py
```
✅ Shows complete workflow with mock sources  
⏱️ Runtime: ~5 seconds  
📁 Output: 3 JSON files in `checkpoints/`

### Web UI Mode (Development)
```bash
python src/ui_gradio.py
```
✅ Starts Gradio server  
🌐 Access: http://localhost:7861  
📊 Features: 3 tabs (Research, History, Help)  
⏱️ Runs until stopped (Ctrl+C)

### Using the UI
1. **New Research Tab**:
   - Enter topic: "Machine Learning"
   - Optional: Add session name
   - Click: "🔍 Start Research"
   - See: 4 mock sources appear
   - Action: Check/uncheck to approve/reject
   - Save: Click "💾 Save Research & Approvals"

2. **Session History Tab**:
   - Click: "🔄 Refresh Sessions"
   - Select: Previous session from dropdown
   - Click: "📂 Load Session"
   - View: Session details and sources

3. **Help Tab**:
   - Read: Usage instructions
   - Learn: Architecture (Stage A, B, C)
   - Links: Documentation

---

## File Locations & Structure

### Source Code
```
src/
├── agent.py                    # Stage A: Basic agent
├── checkpointer.py             # Stage B: State persistence
├── hitl_middleware.py          # Stage B: User approval
├── agent_with_hitl.py          # Stage B: Integration
├── demo_hitl_simple.py         # Stage B: Demo (✅ WORKS)
├── ui_gradio.py                # Stage C: Web UI (✅ WORKS)
├── app.py                      # Flask alternative (not used)
└── templates/                  # HTML templates (Flask)
```

### Data Storage
```
checkpoints/
├── research_*.json             # Auto-created session files
├── *_checkpoint.json           # Execution state
├── *_sources.json              # Discovered sources
└── *_approval.json             # User decisions
```

### Documentation
```
ROOT/
├── README.md                   # Main documentation
├── STATUS_REPORT.md            # 📍 Current status (START HERE)
├── PROJECT_CONTINUATION_GUIDE.md    # Architecture & guide
├── DEVELOPMENT_ROADMAP.md      # Phase breakdown
├── SUMMARY_HEBREW.md           # Hebrew summary
└── QUICK_REFERENCE.md          # This file
```

---

## Key Code Entry Points

### For UI Modification
```python
# File: src/ui_gradio.py

# Main function
build_ui()  # Line ~250

# Research handling
research_topic()  # Line ~65
# MODIFY THIS to integrate real agent

# Approval handling
save_research_result()  # Line ~160

# Session loading
load_session()  # Line ~200
```

### For Agent Integration
```python
# File: src/agent_with_hitl.py

# Main class
class ResearchAgentWithHITL:
    run_research_with_approval()  # Main method to call
    list_sessions()              # Get all sessions
    resume_session()             # Load previous session

# File: src/checkpointer.py
class FileCheckpointer:
    save_checkpoint()            # Save execution state
    load_checkpoint()            # Load state
    save_sources()               # Save source list
    save_approval()              # Save user decisions
    list_sessions()              # List all sessions
```

---

## Common Tasks

### Restart Web UI on Different Port
```bash
# Change port in ui_gradio.py line ~410
python src/ui_gradio.py  # Currently: 7861
# Edit line: server_port=7862
```

### Check Saved Sessions
```bash
# List all session files
dir checkpoints\

# View specific session
type checkpoints\research_*.json

# Delete all sessions (caution!)
del checkpoints\*.json
```

### Debug Mode
```bash
# Run with verbose output
set PYTHONUNBUFFERED=1
python src/ui_gradio.py

# Or in PowerShell
$env:PYTHONUNBUFFERED=1
python src/ui_gradio.py
```

### Test Real Agent (When Firewall Fixed)
```python
# In Python terminal
from src.agent_with_hitl import ResearchAgentWithHITL

agent = ResearchAgentWithHITL()
result = agent.run_research_with_approval(
    topic="Machine Learning",
    session_id="test_session_001"
)
print(result)

# Check saved files
import os
print(os.listdir('checkpoints/'))
```

---

## Troubleshooting

### Port 7861 Already in Use
```bash
# Find and kill process on port 7861
netstat -ano | findstr :7861
taskkill /PID <PID> /F

# Or change port in ui_gradio.py
# Line ~410: server_port=7862
```

### Module Import Errors
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Or specific package
pip install gradio==6.17.3
pip install langchain==0.3.0
```

### API Keys Missing
```bash
# Copy template
cp .env.example .env

# Add your keys
# Edit .env:
# GROQ_API_KEY=your_key_here
# TAVILY_API_KEY=your_key_here

# Verify they're loaded
python -c "from dotenv import load_dotenv; load_dotenv(); import os; print('GROQ_API_KEY:', os.getenv('GROQ_API_KEY')[:10]+'...')"
```

### Gradio Display Issues
```bash
# Clear browser cache
# Or open in different browser

# Restart UI
# Press Ctrl+C to stop
# Then: python src/ui_gradio.py

# Check port is accessible
curl http://localhost:7861
```

---

## Environment Variables

### Required
```
GROQ_API_KEY=gsk_xxxxxxxxxxxxx
TAVILY_API_KEY=tvly_xxxxxxxxxxxxx
```

### Optional
```
MODEL_NAME=mixtral-8x7b-32768
TAVILY_MAX_RESULTS=5
FLASK_SECRET_KEY=dev-secret-key
```

---

## Testing Workflow

### Quick Validation
```bash
# 1. Test demo
python src/demo_hitl_simple.py
# Should complete in ~5 seconds with 3 files created

# 2. Test UI loads
python src/ui_gradio.py
# Should start without errors on port 7861

# 3. Test in browser
# Open: http://localhost:7861
# Fill form: "Test Topic"
# Click: "Start Research"
# See: 4 mock sources appear
```

### Full Workflow Test
```bash
# 1. Run UI
python src/ui_gradio.py

# 2. In browser:
#    Tab "New Research"
#    Topic: "Machine Learning"
#    Session: "test_ml_2024"
#    Click: "Start Research"
#    Check: First 3 sources
#    Uncheck: Last source
#    Click: "Save Research & Approvals"

# 3. Verify saved
dir checkpoints\test_ml_2024*.json
# Should show 3 files

# 4. Load from history
#    Tab "Session History"
#    Refresh Sessions
#    Select: test_ml_2024
#    Click: "Load Session"
```

---

## Architecture Quick View

```
User Input → Gradio UI → ResearchAgentWithHITL → Checkpointer
                              ↓
                    ┌─────────┴─────────┐
                    ↓                   ↓
                Groq LLM          Tavily Search
                    ↓                   ↓
                    └─────────┬─────────┘
                              ↓
                    Save to JSON files
                    (checkpoint/)
                              ↓
                    Display results in UI
```

---

## Next Development Steps

1. **Read** `STATUS_REPORT.md` (5 min read)
2. **Understand** `PROJECT_CONTINUATION_GUIDE.md` (10 min read)
3. **Review** `DEVELOPMENT_ROADMAP.md` for tasks
4. **Test** Demo: `python src/demo_hitl_simple.py`
5. **Verify** UI: `python src/ui_gradio.py`
6. **Start** Phase 1: Real agent integration

---

## Support

**Documentation Files**:
- `README.md` - Main overview
- `STATUS_REPORT.md` - ⭐ START HERE
- `PROJECT_CONTINUATION_GUIDE.md` - Detailed guide
- `DEVELOPMENT_ROADMAP.md` - Implementation tasks
- `SUMMARY_HEBREW.md` - Hebrew version

**Code Files**:
- `src/ui_gradio.py` - Web interface (main entry)
- `src/agent_with_hitl.py` - Agent class
- `src/checkpointer.py` - Data persistence
- `src/demo_hitl_simple.py` - Working example

---

**Last Updated**: 2026-06-09  
**Ready for**: Phase 2 development (Real agent integration + LLM summary)
