"""
AI Personal Task Manager Agent
A Concierge Agent powered by Google Gemini for automated daily productivity management.

This agent demonstrates:
1. Agent powered by LLM (Gemini)
2. Custom tools for task management
3. Sessions & state management
"""

import json
import os
from datetime import datetime, timedelta
from typing import Any, Optional
from google.genai import Client
from google.api_core.gapic_v1 import client_info as grpc_client_info

# Initialize Gemini client
API_KEY = os.getenv("GOOGLE_API_KEY", "your-api-key-here")
client = Client(api_key=API_KEY)

# ============================================================================
# CUSTOM TOOLS FOR TASK MANAGEMENT
# ============================================================================

class TaskManager:
    """Custom tool for managing tasks - demonstrates custom tools feature."""
    
    def __init__(self):
        self.tasks = []
        self.task_id_counter = 1
    
    def add_task(self, title: str, description: str, priority: str = "medium", due_date: Optional[str] = None) -> dict:
        """
        Add a new task to the task list.
        
        Args:
            title: Task title
            description: Task description
            priority: Priority level (low, medium, high)
            due_date: Optional due date (YYYY-MM-DD)
        
        Returns:
            Task object with ID
        """
        task = {
            "id": self.task_id_counter,
            "title": title,
            "description": description,
            "priority": priority,
            "due_date": due_date,
            "status": "pending",
            "created_at": datetime.now().isoformat(),
            "completed_at": None
        }
        self.tasks.append(task)
        self.task_id_counter += 1
        return task
    
    def list_tasks(self, status: str = "all", priority: str = "all") -> list:
        """
        List tasks with optional filtering.
        
        Args:
            status: Filter by status (all, pending, completed)
            priority: Filter by priority (all, low, medium, high)
        
        Returns:
            Filtered list of tasks
        """
        filtered_tasks = self.tasks
        
        if status != "all":
            filtered_tasks = [t for t in filtered_tasks if t["status"] == status]
        
        if priority != "all":
            filtered_tasks = [t for t in filtered_tasks if t["priority"] == priority]
        
        return sorted(filtered_tasks, key=lambda x: {"high": 0, "medium": 1, "low": 2}.get(x["priority"], 3))
    
    def complete_task(self, task_id: int) -> dict:
        """
        Mark a task as completed.
        
        Args:
            task_id: ID of task to complete
        
        Returns:
            Updated task object
        """
        for task in self.tasks:
            if task["id"] == task_id:
                task["status"] = "completed"
                task["completed_at"] = datetime.now().isoformat()
                return task
        return {"error": f"Task with ID {task_id} not found"}
    
    def update_task(self, task_id: int, **kwargs) -> dict:
        """
        Update task properties.
        
        Args:
            task_id: ID of task to update
            **kwargs: Fields to update (title, description, priority, due_date, status)
        
        Returns:
            Updated task object
        """
        for task in self.tasks:
            if task["id"] == task_id:
                for key, value in kwargs.items():
                    if key in task:
                        task[key] = value
                return task
        return {"error": f"Task with ID {task_id} not found"}
    
    def delete_task(self, task_id: int) -> dict:
        """
        Delete a task.
        
        Args:
            task_id: ID of task to delete
        
        Returns:
            Confirmation message
        """
        self.tasks = [t for t in self.tasks if t["id"] != task_id]
        return {"message": f"Task {task_id} deleted"}
    
    def get_summary(self) -> dict:
        """
        Get a summary of all tasks.
        
        Returns:
            Summary statistics
        """
        total = len(self.tasks)
        completed = len([t for t in self.tasks if t["status"] == "completed"])
        pending = total - completed
        high_priority = len([t for t in self.tasks if t["priority"] == "high" and t["status"] == "pending"])
        
        return {
            "total_tasks": total,
            "completed": completed,
            "pending": pending,
            "completion_rate": f"{(completed / total * 100):.1f}%" if total > 0 else "0%",
            "high_priority_pending": high_priority
        }


# ============================================================================
# SESSION & STATE MANAGEMENT
# ============================================================================

class SessionService:
    """Session and state management - demonstrates sessions & memory feature."""
    
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.task_manager = TaskManager()
        self.conversation_history = []
        self.created_at = datetime.now()
        self.last_activity = datetime.now()
    
    def add_to_history(self, role: str, content: str):
        """Add message to conversation history."""
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        self.last_activity = datetime.now()
    
    def get_context(self) -> str:
        """Get session context for the agent."""
        summary = self.task_manager.get_summary()
        context = f"""
Session ID: {self.session_id}
Created: {self.created_at.isoformat()}
Task Summary: {json.dumps(summary, indent=2)}

Recent tasks:
{json.dumps(self.task_manager.list_tasks()[-5:], indent=2) if self.task_manager.list_tasks() else 'No tasks yet'}
"""
        return context
    
    def save_session(self, filename: Optional[str] = None) -> str:
        """Save session to JSON file."""
        if filename is None:
            filename = f"session_{self.session_id}.json"
        
        session_data = {
            "session_id": self.session_id,
            "created_at": self.created_at.isoformat(),
            "last_activity": self.last_activity.isoformat(),
            "tasks": self.task_manager.tasks,
            "conversation_history": self.conversation_history
        }
        
        with open(filename, 'w') as f:
            json.dump(session_data, f, indent=2)
        
        return filename
    
    @staticmethod
    def load_session(filename: str) -> 'SessionService':
        """Load session from JSON file."""
        with open(filename, 'r') as f:
            data = json.load(f)
        
        session = SessionService(data["session_id"])
        session.task_manager.tasks = data["tasks"]
        session.conversation_history = data["conversation_history"]
        
        return session


# ============================================================================
# AGENT DEFINITION
# ============================================================================

class TaskManagementAgent:
    """
    AI Personal Task Manager Agent powered by Gemini.
    
    Demonstrates all three required features:
    1. Agent powered by LLM (Google Gemini)
    2. Custom tools (TaskManager)
    3. Sessions & state management (SessionService)
    """
    
    def __init__(self, session_id: Optional[str] = None):
        if session_id is None:
            session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        self.session = SessionService(session_id)
        self.model_name = "gemini-2.0-flash"
        
        # System prompt that defines agent behavior
        self.system_prompt = """You are an intelligent personal task manager assistant. Your role is to help users:
1. Create and organize tasks efficiently
2. Prioritize their work
3. Track progress and provide insights
4. Suggest optimizations for productivity

When users ask to manage tasks, interpret their intent and help them organize their work.
Be conversational, helpful, and proactive in suggesting task management best practices.

Available capabilities:
- Add new tasks with priority levels
- List tasks by status or priority
- Mark tasks as complete
- Update task details
- Get productivity summaries
- Save and load sessions

Always be encouraging and help users stay productive!
"""
    
    def process_command(self, user_input: str) -> str:
        """
        Process user command and interact with Gemini.
        
        Args:
            user_input: User's natural language input
        
        Returns:
            Agent's response
        """
        # Add user input to conversation history
        self.session.add_to_history("user", user_input)
        
        # Get session context
        context = self.session.get_context()
        
        # Prepare messages for Gemini
        messages = [
            {
                "role": "user",
                "content": f"{self.system_prompt}\n\nCurrent Session Context:\n{context}\n\nUser Request: {user_input}"
            }
        ]
        
        try:
            # Call Gemini API
            response = client.models.generate_content(
                model=self.model_name,
                contents=messages
            )
            
            agent_response = response.text
            
            # Process agent response to execute task commands
            agent_response = self._process_agent_actions(user_input, agent_response)
            
            # Add agent response to history
            self.session.add_to_history("assistant", agent_response)
            
            return agent_response
        
        except Exception as e:
            error_msg = f"Error calling Gemini API: {str(e)}"
            self.session.add_to_history("assistant", error_msg)
            return error_msg
    
    def _process_agent_actions(self, user_input: str, agent_response: str) -> str:
        """
        Process natural language commands to execute task management actions.
        
        Args:
            user_input: Original user input
            agent_response: Agent's response
        
        Returns:
            Enhanced response with action results
        """
        user_lower = user_input.lower()
        
        # Parse user intent and execute corresponding actions
        if "add" in user_lower or "create" in user_lower or "new task" in user_lower:
            # Extract task details (simplified parsing)
            if "high priority" in user_lower or "urgent" in user_lower:
                priority = "high"
            elif "low priority" in user_lower:
                priority = "low"
            else:
                priority = "medium"
            
            # Extract title from user input (simple heuristic)
            words = user_input.split()
            title = " ".join(words[2:]) if len(words) > 2 else "New Task"
            
            task = self.session.task_manager.add_task(
                title=title,
                description=f"Created on {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                priority=priority
            )
            agent_response += f"\n\n✓ Task created: {title} (Priority: {priority})\nTask ID: {task['id']}"
        
        elif "list" in user_lower or "show" in user_lower or "tasks" in user_lower:
            tasks = self.session.task_manager.list_tasks()
            if tasks:
                task_list = "\n".join([f"  [{t['id']}] {t['title']} ({t['priority']}) - {t['status']}" for t in tasks])
                agent_response += f"\n\nYour tasks:\n{task_list}"
            else:
                agent_response += "\n\nNo tasks found. Time to create some!"
        
        elif "complete" in user_lower or "done" in user_lower or "finish" in user_lower:
            # Try to extract task ID
            import re
            match = re.search(r'\d+', user_input)
            if match:
                task_id = int(match.group())
                result = self.session.task_manager.complete_task(task_id)
                if "error" not in result:
                    agent_response += f"\n\n✓ Task {task_id} marked as complete!"
        
        elif "summary" in user_lower or "progress" in user_lower or "status" in user_lower:
            summary = self.session.task_manager.get_summary()
            summary_str = "\n".join([f"  {k}: {v}" for k, v in summary.items()])
            agent_response += f"\n\nYour Productivity Summary:\n{summary_str}"
        
        return agent_response
    
    def save_session(self):
        """Save current session to file."""
        filename = self.session.save_session()
        return f"Session saved to {filename}"
    
    def run_interactive_mode(self):
        """Run agent in interactive mode."""
        print("\n" + "="*60)
        print("AI Personal Task Manager Agent")
        print("="*60)
        print("Track your tasks with AI assistance!")
        print("Commands: 'add task', 'list tasks', 'summary', 'save', 'quit'")
        print("="*60 + "\n")
        
        while True:
            try:
                user_input = input("You: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() == "quit":
                    print("\nAgent: Saving your session and goodbye! Keep being productive! 👋")
                    self.save_session()
                    break
                
                if user_input.lower() == "save":
                    filename = self.save_session()
                    print(f"\nAgent: ✓ {filename}")
                    continue
                
                # Process user command with agent
                response = self.process_command(user_input)
                print(f"\nAgent: {response}\n")
            
            except KeyboardInterrupt:
                print("\n\nAgent: Saving and exiting. Great work today!")
                self.save_session()
                break
            except Exception as e:
                print(f"\nError: {str(e)}\n")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Main function to demonstrate the agent."""
    # Create agent instance
    agent = TaskManagementAgent()
    
    # Example demonstration
    print("Initializing AI Personal Task Manager Agent...\n")
    
    # Demo commands
    demo_commands = [
        "Add a high priority task: Finish project proposal",
        "Create a new task: Review meeting notes - low priority",
        "Show me my tasks",
        "Mark task 1 as complete",
        "Give me a productivity summary"
    ]
    
    print("Running demonstration with sample commands:\n")
    for command in demo_commands:
        print(f"User: {command}")
        response = agent.process_command(command)
        print(f"Agent: {response}\n")
        print("-" * 60 + "\n")
    
    # Save session
    print(agent.save_session())
    print("\n✓ Agent demonstration complete!")
    
    # Uncomment below to run interactive mode
    # agent.run_interactive_mode()


if __name__ == "__main__":
    main()