"""
Session management service for maintaining conversation context
"""
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import json

class SessionContext:
    """Manages conversation context for each session"""
    
    def __init__(self):
        self.sessions: Dict[str, Dict] = {}
        self.max_context_messages = 5  # Keep last 5 messages for context
        self.session_timeout = timedelta(hours=24)  # Sessions expire after 24 hours
    
    def add_message(self, session_id: str, role: str, content: str, sources: List[Dict] = None) -> None:
        """Add a message to the session context"""
        try:
            if session_id not in self.sessions:
                self.sessions[session_id] = {
                    "messages": [],
                    "last_activity": datetime.now(),
                    "last_command_topic": None  # Track the last command/topic discussed
                }
            
            session = self.sessions[session_id]
            session["last_activity"] = datetime.now()
            
            # Add the message
            message_data = {
                "role": role,
                "content": content,
                "timestamp": datetime.now().isoformat(),
                "sources": sources or []
            }
            
            session["messages"].append(message_data)
            
            # Keep only the last N messages
            if len(session["messages"]) > self.max_context_messages:
                session["messages"] = session["messages"[-self.max_context_messages:]]
            
            # Extract command/topic from the message for context awareness
            if role == "assistant" and content:
                self._extract_command_topic(session_id, content)
        except Exception as e:
            print(f"Error adding message to session context: {e}")
            # Don't raise the error, just log it
            pass
    
    def get_context(self, session_id: str) -> str:
        """Get conversation context for a session"""
        try:
            if session_id not in self.sessions:
                return ""
            
            session = self.sessions[session_id]
            context_parts = []
            
            # Add recent conversation history
            for msg in session["messages"][-3:]:  # Last 3 messages for context
                role = "User" if msg["role"] == "user" else "Assistant"
                context_parts.append(f"{role}: {msg['content']}")
            
            # Add last command topic if available
            if session.get("last_command_topic"):
                context_parts.append(f"\nPrevious topic discussed: {session['last_command_topic']}")
            
            return "\n".join(context_parts)
        except Exception as e:
            print(f"Error getting session context: {e}")
            return ""
    
    def _extract_command_topic(self, session_id: str, content: str) -> None:
        """Extract the main command or topic from assistant response"""
        session = self.sessions[session_id]
        
        # Look for command mentions in the response
        command_keywords = [
            "ping", "cd", "ls", "pwd", "mkdir", "touch", "rm", "cp", "mv", 
            "echo", "cat", "grep", "ps", "kill", "chmod", "chown", "tar",
            "ssh", "scp", "git", "apt", "man", "awk", "sed", "wc"
        ]
        
        content_lower = content.lower()
        for cmd in command_keywords:
            if cmd in content_lower:
                session["last_command_topic"] = cmd
                break
    
    def get_last_command_topic(self, session_id: str) -> Optional[str]:
        """Get the last command/topic discussed in the session"""
        if session_id not in self.sessions:
            return None
        return self.sessions[session_id].get("last_command_topic")
    
    def cleanup_expired_sessions(self) -> None:
        """Remove expired sessions"""
        now = datetime.now()
        expired_sessions = [
            session_id for session_id, session in self.sessions.items()
            if now - session["last_activity"] > self.session_timeout
        ]
        
        for session_id in expired_sessions:
            del self.sessions[session_id]

# Global session context manager
session_context = SessionContext()
