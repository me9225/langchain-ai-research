"""
Demo: Stage B - Human in the Loop System (without API calls)
Shows how source approval and checkpointing work
"""

from hitl_middleware import HITLContext
from checkpointer import FileCheckpointer
import uuid


def demo_hitl_workflow():
    """
    Demonstrate the complete HITL workflow with mock data.
    """
    print("\n" + "="*80)
    print("🎬 DEMO: STAGE B - HUMAN IN THE LOOP WORKFLOW")
    print("="*80 + "\n")
    
    # Initialize HITL context
    hitl = HITLContext()
    checkpointer = FileCheckpointer()
    
    # Mock research topic and sources
    topic = "Machine Learning Best Practices"
    session_id = f"demo_{uuid.uuid4().hex[:8]}"
    
    print(f"📋 Research Topic: {topic}")
    print(f"🔑 Session ID: {session_id}\n")
    
    # Mock sources that would be discovered
    mock_sources = [
        {
            "title": "Scikit-learn Documentation",
            "url": "https://scikit-learn.org/",
            "content": "Official documentation for scikit-learn machine learning library with tutorials and API reference...",
            "relevance_score": 9,
            "source_type": "official_docs"
        },
        {
            "title": "ML Best Practices Guide",
            "url": "https://example.com/ml-best-practices",
            "content": "Comprehensive guide covering data preparation, model selection, hyperparameter tuning, and evaluation...",
            "relevance_score": 8,
            "source_type": "article"
        },
        {
            "title": "Fast.ai Practical Deep Learning",
            "url": "https://fast.ai/",
            "content": "Top-down approach to deep learning with practical examples and best practices...",
            "relevance_score": 7,
            "source_type": "course"
        },
        {
            "title": "Random Blog Post",
            "url": "https://random-blog.example.com/ml-tips",
            "content": "Some random tips about machine learning that may or may not be accurate...",
            "relevance_score": 3,
            "source_type": "blog"
        }
    ]
    
    print(f"✅ Agent found {len(mock_sources)} sources\n")
    
    # Step 1: Save initial state
    initial_state = {
        "topic": topic,
        "stage": "source_review",
        "status": "awaiting_approval",
        "sources_found": len(mock_sources)
    }
    
    checkpointer.save_checkpoint(session_id, initial_state)
    print(f"✅ Initial state checkpointed\n")
    
    # Step 2: Present sources to user (HITL)
    print("⏸️  PAUSING FOR HUMAN APPROVAL\n")
    hitl.pause_for_approval(topic, mock_sources)
    
    # Step 3: Get approved sources
    approved_sources = hitl.get_approved_sources()
    rejected_sources = [s for s in mock_sources if s not in approved_sources]
    
    print(f"\n✅ User approved {len(approved_sources)} sources")
    print(f"❌ User rejected {len(rejected_sources)} sources\n")
    
    # Step 4: Save approval decisions
    checkpointer.save_sources(session_id, mock_sources)
    checkpointer.save_approval(
        session_id,
        [s.get("title") for s in approved_sources],
        [s.get("title") for s in rejected_sources]
    )
    
    # Step 5: Update and save final state
    final_state = {
        "topic": topic,
        "stage": "complete",
        "status": "approved_and_summarized",
        "sources_found": len(mock_sources),
        "approved_count": len(approved_sources),
        "rejected_count": len(rejected_sources),
        "approved_sources": [s.get("title") for s in approved_sources],
        "decision_history": hitl.middleware.get_decision_history()
    }
    
    checkpointer.save_checkpoint(session_id, final_state)
    
    # Step 6: Summary
    print("\n" + "="*80)
    print("📊 WORKFLOW COMPLETE")
    print("="*80)
    print(f"Session ID: {session_id}")
    print(f"Topic: {topic}")
    print(f"Total Sources: {len(mock_sources)}")
    print(f"Approved: {len(approved_sources)}")
    print(f"Rejected: {len(rejected_sources)}")
    print(f"\n✅ Checkpoints saved in: checkpoints/")
    print(f"   - {session_id}_checkpoint.json (state)")
    print(f"   - {session_id}_sources.json (all sources)")
    print(f"   - {session_id}_approval.json (user decisions)")
    
    # Step 7: Show how to resume
    print(f"\n🔄 To resume this session later:")
    print(f"   checkpointer.load_checkpoint('{session_id}')")
    
    # Step 8: List all sessions
    print(f"\n📋 All saved sessions:")
    sessions = checkpointer.list_sessions()
    for session in sessions:
        print(f"   - {session}")


if __name__ == "__main__":
    demo_hitl_workflow()
