"""
Human in the Loop (HITL) system for source approval and interaction.
Provides middleware for pausing agent execution to get user feedback.
"""

from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime


class SourceApprovalSystem:
    """
    System for presenting discovered sources to user and getting approval.
    Implements Human in the Loop decision-making.
    """
    
    def __init__(self):
        self.current_sources: List[Dict[str, Any]] = []
        self.session_id: str = str(uuid.uuid4())[:8]
    
    def display_sources(self, sources: List[Dict[str, Any]]) -> None:
        """
        Display sources in a formatted way for user review.
        
        Args:
            sources: List of source dictionaries with title, url, content
        """
        self.current_sources = sources
        
        print("\n" + "="*80)
        print("🔍 DISCOVERED SOURCES - PLEASE REVIEW")
        print("="*80 + "\n")
        
        for idx, source in enumerate(sources, 1):
            print(f"[{idx}] {source.get('title', 'Unknown')}")
            print(f"    URL: {source.get('url', 'N/A')}")
            print(f"    Content Preview: {source.get('content', 'N/A')[:150]}...")
            print(f"    Relevance: {source.get('relevance_score', 'N/A')}")
            print()
    
    def get_user_approval(self) -> Dict[str, Any]:
        """
        Interactive prompt for user to approve/reject sources.
        
        Returns:
            Dictionary with approved and rejected source indices
        """
        print("="*80)
        print("APPROVE SOURCES FOR NEXT STEP")
        print("="*80)
        print("\nEnter source numbers to APPROVE (comma-separated, e.g., 1,2,3)")
        print("Or press Enter to approve all, or type 'NONE' to reject all")
        print()
        
        while True:
            user_input = input("Your selection: ").strip()
            
            if user_input.lower() == "none":
                return {
                    "approved": [],
                    "rejected": list(range(len(self.current_sources))),
                    "all_rejected": True
                }
            
            if user_input == "":
                return {
                    "approved": list(range(len(self.current_sources))),
                    "rejected": [],
                    "all_approved": True
                }
            
            try:
                approved_indices = [int(x.strip()) - 1 for x in user_input.split(",")]
                rejected_indices = [i for i in range(len(self.current_sources)) if i not in approved_indices]
                
                if all(0 <= i < len(self.current_sources) for i in approved_indices):
                    return {
                        "approved": approved_indices,
                        "rejected": rejected_indices,
                        "count": len(approved_indices)
                    }
                else:
                    print("❌ Invalid indices. Please try again.")
            except ValueError:
                print("❌ Invalid input. Please enter numbers separated by commas.")
    
    def get_source_details(self, source_idx: int) -> Optional[Dict[str, Any]]:
        """Get full details of a specific source."""
        if 0 <= source_idx < len(self.current_sources):
            return self.current_sources[source_idx]
        return None
    
    def apply_approval_to_sources(self, approval: Dict[str, Any]) -> tuple:
        """
        Apply user approval decisions to sources.
        
        Returns:
            Tuple of (approved_sources, rejected_sources)
        """
        approved_indices = approval.get("approved", [])
        approved_sources = [self.current_sources[i] for i in approved_indices]
        rejected_sources = [self.current_sources[i] for i in approval.get("rejected", [])]
        
        return approved_sources, rejected_sources


class HITLMiddleware:
    """
    Middleware that pauses agent execution for human review.
    Integrates with the agent loop to collect user decisions.
    """
    
    def __init__(self):
        self.approval_system = SourceApprovalSystem()
        self.decision_history: List[Dict[str, Any]] = []
    
    def pause_for_source_review(self, sources: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Pause agent execution and present sources for user review.
        
        Args:
            sources: List of discovered sources
        
        Returns:
            Dictionary with user decisions
        """
        print("\n⏸️  PAUSING FOR HUMAN REVIEW")
        print("Agent has discovered sources. Please review and approve:\n")
        
        self.approval_system.display_sources(sources)
        
        approval = self.approval_system.get_user_approval()
        approved, rejected = self.approval_system.apply_approval_to_sources(approval)
        
        decision = {
            "timestamp": datetime.now().isoformat(),
            "total_sources": len(sources),
            "approved_count": len(approved),
            "rejected_count": len(rejected),
            "approved_sources": approved,
            "rejected_sources": rejected
        }
        
        self.decision_history.append(decision)
        
        print(f"\n✅ Decision recorded: {len(approved)} approved, {len(rejected)} rejected")
        return decision
    
    def get_decision_history(self) -> List[Dict[str, Any]]:
        """Get all user decisions made during the session."""
        return self.decision_history
    
    def confirm_continuation(self) -> bool:
        """Ask user if they want to continue with approved sources."""
        response = input("\nContinue with approved sources? (y/n): ").strip().lower()
        return response in ['y', 'yes']


class HITLContext:
    """Context for managing HITL state across agent execution."""
    
    def __init__(self):
        self.middleware = HITLMiddleware()
        self.checkpointer = None  # Will be set by agent
        self.paused = False
        self.current_query = None
        self.current_sources = None
    
    def pause_for_approval(self, query: str, sources: List[Dict[str, Any]]) -> bool:
        """
        Pause agent and wait for user approval.
        
        Args:
            query: Original user query
            sources: Discovered sources
        
        Returns:
            True if user wants to continue, False otherwise
        """
        self.paused = True
        self.current_query = query
        self.current_sources = sources
        
        decision = self.middleware.pause_for_source_review(sources)
        
        # Continue?
        continue_flag = self.middleware.confirm_continuation()
        self.paused = False
        
        return continue_flag
    
    def get_approved_sources(self) -> List[Dict[str, Any]]:
        """Get currently approved sources."""
        if self.middleware.decision_history:
            latest = self.middleware.decision_history[-1]
            return latest.get("approved_sources", [])
        return []
