"""
Checkpointer for managing agent state and memory across interactions.
Stores agent execution state, tool results, and user decisions.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional


class FileCheckpointer:
    """
    Simple file-based checkpointer for storing agent state.
    Stores execution history and allows resuming from saved checkpoints.
    """
    
    def __init__(self, storage_dir: str = "checkpoints"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
    
    def save_checkpoint(self, session_id: str, state: Dict[str, Any]) -> str:
        """
        Save an agent execution state checkpoint.
        
        Args:
            session_id: Unique identifier for the session
            state: Agent state dictionary to save
        
        Returns:
            Path to saved checkpoint
        """
        checkpoint = {
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
            "state": state
        }
        
        checkpoint_file = self.storage_dir / f"{session_id}_checkpoint.json"
        
        with open(checkpoint_file, "w") as f:
            json.dump(checkpoint, f, indent=2, default=str)
        
        print(f"✅ Checkpoint saved: {checkpoint_file}")
        return str(checkpoint_file)
    
    def load_checkpoint(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Load a previously saved checkpoint.
        
        Args:
            session_id: Unique identifier for the session
        
        Returns:
            Saved state or None if not found
        """
        checkpoint_file = self.storage_dir / f"{session_id}_checkpoint.json"
        
        if not checkpoint_file.exists():
            print(f"⚠️ No checkpoint found for session: {session_id}")
            return None
        
        with open(checkpoint_file, "r") as f:
            checkpoint = json.load(f)
        
        print(f"✅ Checkpoint loaded: {checkpoint_file}")
        return checkpoint["state"]
    
    def save_sources(self, session_id: str, sources: list) -> str:
        """
        Save discovered sources for review.
        
        Args:
            session_id: Unique identifier for the session
            sources: List of source dictionaries
        
        Returns:
            Path to saved sources file
        """
        sources_file = self.storage_dir / f"{session_id}_sources.json"
        
        sources_data = {
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
            "total_sources": len(sources),
            "sources": sources
        }
        
        with open(sources_file, "w") as f:
            json.dump(sources_data, f, indent=2, default=str)
        
        print(f"✅ Sources saved: {sources_file}")
        return str(sources_file)
    
    def save_approval(self, session_id: str, approved_sources: list, rejected_sources: list) -> str:
        """
        Save user's source approval decisions.
        
        Args:
            session_id: Unique identifier for the session
            approved_sources: List of approved source IDs
            rejected_sources: List of rejected source IDs
        
        Returns:
            Path to saved approval file
        """
        approval_file = self.storage_dir / f"{session_id}_approval.json"
        
        approval_data = {
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
            "approved_count": len(approved_sources),
            "rejected_count": len(rejected_sources),
            "approved_sources": approved_sources,
            "rejected_sources": rejected_sources
        }
        
        with open(approval_file, "w") as f:
            json.dump(approval_data, f, indent=2)
        
        print(f"✅ Approval saved: {approval_file}")
        return str(approval_file)
    
    def list_sessions(self) -> list:
        """List all saved sessions."""
        sessions = set()
        for file in self.storage_dir.glob("*_checkpoint.json"):
            session_id = file.name.replace("_checkpoint.json", "")
            sessions.add(session_id)
        return sorted(list(sessions))
