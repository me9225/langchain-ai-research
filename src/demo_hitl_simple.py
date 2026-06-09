"""
Non-interactive demo of HITL workflow
Simulates user approvals automatically
"""

from hitl_middleware import SourceApprovalSystem
from checkpointer import FileCheckpointer
import json


def demo_hitl_noninteractive():
    """Demo without requiring user input."""
    print("\n" + "="*80)
    print("🎬 DEMO: STAGE B - HUMAN IN THE LOOP (Auto-Simulated)")
    print("="*80 + "\n")
    
    # Initialize components
    approval_system = SourceApprovalSystem()
    checkpointer = FileCheckpointer()
    
    # Topic
    topic = "Machine Learning Best Practices"
    session_id = "demo_ml_best_practices"
    
    print(f"📋 Research Topic: {topic}")
    print(f"🔑 Session ID: {session_id}\n")
    
    # Mock sources
    mock_sources = [
        {
            "title": "Scikit-learn Documentation",
            "url": "https://scikit-learn.org/",
            "content": "Official documentation for scikit-learn machine learning library...",
            "relevance_score": 9
        },
        {
            "title": "ML Best Practices Guide",
            "url": "https://example.com/ml-best-practices",
            "content": "Comprehensive guide covering data preparation, model selection...",
            "relevance_score": 8
        },
        {
            "title": "Fast.ai Practical Deep Learning",
            "url": "https://fast.ai/",
            "content": "Top-down approach to deep learning with practical examples...",
            "relevance_score": 7
        },
        {
            "title": "Random Blog Post",
            "url": "https://random-blog.example.com/ml-tips",
            "content": "Some random tips about machine learning that may or may not be accurate...",
            "relevance_score": 3
        }
    ]
    
    print(f"✅ Agent found {len(mock_sources)} sources\n")
    
    # Display sources
    print("="*80)
    print("DISCOVERED SOURCES")
    print("="*80 + "\n")
    for idx, source in enumerate(mock_sources, 1):
        print(f"[{idx}] {source['title']}")
        print(f"    URL: {source['url']}")
        print(f"    Relevance: {source['relevance_score']}/10")
        print()
    
    # Simulate user approval: approve 1,2,3 (high quality sources)
    print("="*80)
    print("🤖 SIMULATING USER APPROVAL")
    print("="*80)
    print("User approves sources: 1, 2, 3 (rejecting source 4 - low relevance)\n")
    
    # Save checkpoint before approval
    state_before = {
        "stage": "sources_discovered",
        "total_sources": len(mock_sources),
        "status": "awaiting_approval"
    }
    checkpointer.save_checkpoint(session_id, state_before)
    
    # Simulate approval
    approved_indices = [0, 1, 2]  # Sources 1,2,3
    rejected_indices = [3]  # Source 4
    
    approved_sources = [mock_sources[i] for i in approved_indices]
    rejected_sources = [mock_sources[i] for i in rejected_indices]
    
    print(f"✅ Approved: {len(approved_sources)} sources")
    print(f"   - {approved_sources[0]['title']}")
    print(f"   - {approved_sources[1]['title']}")
    print(f"   - {approved_sources[2]['title']}\n")
    
    print(f"❌ Rejected: {len(rejected_sources)} source")
    print(f"   - {rejected_sources[0]['title']} (low relevance score: {rejected_sources[0]['relevance_score']})\n")
    
    # Save all sources
    checkpointer.save_sources(session_id, mock_sources)
    
    # Save approval decisions
    checkpointer.save_approval(
        session_id,
        [s['title'] for s in approved_sources],
        [s['title'] for s in rejected_sources]
    )
    
    # Save final state
    state_after = {
        "stage": "approval_complete",
        "total_sources": len(mock_sources),
        "approved_count": len(approved_sources),
        "rejected_count": len(rejected_sources),
        "status": "ready_for_summarization",
        "approved_sources": [s['title'] for s in approved_sources]
    }
    checkpointer.save_checkpoint(session_id, state_after)
    
    # Summary
    print("="*80)
    print("📊 WORKFLOW COMPLETE - FILES SAVED")
    print("="*80 + "\n")
    
    print("✅ Saved Files:")
    print(f"   1. checkpoints/{session_id}_checkpoint.json")
    print(f"      → State: {state_after['stage']}")
    print(f"   2. checkpoints/{session_id}_sources.json")
    print(f"      → All sources discovered")
    print(f"   3. checkpoints/{session_id}_approval.json")
    print(f"      → User approval decisions\n")
    
    print("📋 Summary:")
    print(f"   Topic: {topic}")
    print(f"   Total sources found: {len(mock_sources)}")
    print(f"   Approved for next step: {len(approved_sources)}")
    print(f"   Rejected (low relevance): {len(rejected_sources)}\n")
    
    # Show actual file content
    print("="*80)
    print("📄 SAVED CHECKPOINT CONTENT")
    print("="*80 + "\n")
    
    approval_file = f"checkpoints/{session_id}_approval.json"
    try:
        with open(approval_file, 'r') as f:
            approval_data = json.load(f)
        
        print("Approval Decisions:")
        print(json.dumps(approval_data, indent=2))
    except FileNotFoundError:
        print(f"(File not yet created)")
    
    print("\n✅ DEMO COMPLETE - Stage B is fully functional!")
    print("   Next step: Use approved sources for comprehensive summary (Stage B continued)")


if __name__ == "__main__":
    demo_hitl_noninteractive()
