"""
Conversation Memory and Context Management
Manages agent conversation history and context
"""

from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import logging

logger = logging.getLogger(__name__)


@dataclass
class ConversationMessage:
    """Represents a message in conversation history."""
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: str
    metadata: Optional[Dict[str, Any]] = None


class ConversationMemory:
    """Manages conversation memory and context."""
    
    def __init__(self, max_history: int = 20):
        """
        Initialize conversation memory.
        
        Args:
            max_history: Maximum number of messages to keep
        """
        self.max_history = max_history
        self.sessions: Dict[str, List[ConversationMessage]] = {}
        self.context_cache: Dict[str, Dict[str, Any]] = {}
        logger.info("Conversation memory initialized")
    
    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Add a message to conversation history.
        
        Args:
            session_id: Session identifier
            role: Message role (user/assistant)
            content: Message content
            metadata: Additional metadata
        """
        if session_id not in self.sessions:
            self.sessions[session_id] = []
        
        message = ConversationMessage(
            role=role,
            content=content,
            timestamp=datetime.utcnow().isoformat(),
            metadata=metadata
        )
        
        self.sessions[session_id].append(message)
        
        # Limit history size
        if len(self.sessions[session_id]) > self.max_history:
            self.sessions[session_id] = self.sessions[session_id][-self.max_history:]
        
        logger.debug(f"Message added to session: {session_id}")
    
    def get_history(
        self,
        session_id: str,
        limit: Optional[int] = None
    ) -> List[ConversationMessage]:
        """
        Get conversation history for session.
        
        Args:
            session_id: Session identifier
            limit: Max number of messages to return
            
        Returns:
            List of messages
        """
        if session_id not in self.sessions:
            return []
        
        messages = self.sessions[session_id]
        
        if limit:
            return messages[-limit:]
        
        return messages
    
    def get_conversation_context(
        self,
        session_id: str
    ) -> Dict[str, Any]:
        """
        Get conversation context for agent.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Context dictionary
        """
        messages = self.get_history(session_id)
        
        context = {
            "session_id": session_id,
            "message_count": len(messages),
            "messages": [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp
                }
                for msg in messages
            ]
        }
        
        # Add cached context if available
        if session_id in self.context_cache:
            context["cached"] = self.context_cache[session_id]
        
        return context
    
    def clear_session(self, session_id: str):
        """
        Clear conversation history for session.
        
        Args:
            session_id: Session identifier
        """
        if session_id in self.sessions:
            del self.sessions[session_id]
        
        if session_id in self.context_cache:
            del self.context_cache[session_id]
        
        logger.info(f"Session cleared: {session_id}")
    
    def cache_context(
        self,
        session_id: str,
        key: str,
        value: Any
    ):
        """
        Cache additional context data.
        
        Args:
            session_id: Session identifier
            key: Cache key
            value: Cache value
        """
        if session_id not in self.context_cache:
            self.context_cache[session_id] = {}
        
        self.context_cache[session_id][key] = value
        logger.debug(f"Cached context: {session_id}/{key}")
    
    def get_cached_context(
        self,
        session_id: str,
        key: Optional[str] = None
    ) -> Any:
        """
        Get cached context data.
        
        Args:
            session_id: Session identifier
            key: Optional cache key
            
        Returns:
            Cached value(s)
        """
        if session_id not in self.context_cache:
            return None if key else {}
        
        if key:
            return self.context_cache[session_id].get(key)
        
        return self.context_cache[session_id]


# Global memory instance
conversation_memory = ConversationMemory()

