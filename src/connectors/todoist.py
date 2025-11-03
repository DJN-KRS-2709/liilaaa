"""Todoist connector for task management."""

import requests
from datetime import datetime
from typing import List, Optional, Dict, Any
import pytz

from src.config import config


class TodoistTask:
    """Represents a Todoist task."""

    def __init__(
        self,
        task_id: str,
        content: str,
        description: str = None,
        due_date: datetime = None,
        priority: int = 1,
        completed: bool = False,
        project_id: str = None,
        labels: List[str] = None
    ):
        self.task_id = task_id
        self.content = content
        self.description = description
        self.due_date = due_date
        self.priority = priority  # 1-4 (4 is highest)
        self.completed = completed
        self.project_id = project_id
        self.labels = labels or []


class TodoistConnector:
    """Connector for Todoist API."""

    def __init__(self, api_token: str = None):
        """Initialize Todoist connector."""
        self.api_token = api_token or getattr(config, 'TODOIST_API_TOKEN', '')
        self.base_url = "https://api.todoist.com/rest/v2"
        self.headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }
        self.timezone = config.TIMEZONE

    def test_connection(self) -> Dict[str, Any]:
        """Test Todoist API connection.

        Returns:
            Dict with connection status
        """
        results = {
            'success': False,
            'error': None,
            'user': None,
            'projects': [],
            'tasks_count': 0
        }

        try:
            # Test with projects endpoint (simpler than tasks)
            url = f"{self.base_url}/projects"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                results['success'] = True
                projects = response.json()
                results['projects'] = [p['name'] for p in projects]
                
                # Get tasks count
                tasks_url = f"{self.base_url}/tasks"
                tasks_response = requests.get(tasks_url, headers=self.headers)
                if tasks_response.status_code == 200:
                    results['tasks_count'] = len(tasks_response.json())
            else:
                results['error'] = f"HTTP {response.status_code}: {response.text}"

        except Exception as e:
            results['error'] = str(e)

        return results

    def fetch_tasks(
        self,
        project_id: Optional[str] = None,
        filter_query: Optional[str] = None
    ) -> List[TodoistTask]:
        """Fetch tasks from Todoist.

        Args:
            project_id: Filter by specific project
            filter_query: Todoist filter (e.g., "today", "overdue")

        Returns:
            List of TodoistTask objects
        """
        tasks = []

        try:
            url = f"{self.base_url}/tasks"
            params = {}
            
            if project_id:
                params['project_id'] = project_id
            if filter_query:
                params['filter'] = filter_query

            response = requests.get(url, headers=self.headers, params=params)
            
            if response.status_code != 200:
                print(f"❌ Error fetching tasks: {response.status_code}")
                return tasks

            data = response.json()
            
            for item in data:
                task = self._parse_task(item)
                if task:
                    tasks.append(task)

            print(f"✅ Fetched {len(tasks)} task(s) from Todoist")

        except Exception as e:
            print(f"❌ Error fetching tasks: {e}")

        return tasks

    def _parse_task(self, item: Dict) -> Optional[TodoistTask]:
        """Parse Todoist task JSON into TodoistTask object.

        Args:
            item: Task data from Todoist API

        Returns:
            TodoistTask object or None
        """
        try:
            # Parse due date
            due_date = None
            if item.get('due'):
                due_str = item['due'].get('datetime') or item['due'].get('date')
                if due_str:
                    try:
                        # Try parsing with timezone
                        due_date = datetime.fromisoformat(due_str.replace('Z', '+00:00'))
                    except:
                        # Try parsing as date only
                        try:
                            due_date = datetime.strptime(due_str, '%Y-%m-%d')
                            due_date = self.timezone.localize(due_date)
                        except:
                            pass

            return TodoistTask(
                task_id=item['id'],
                content=item['content'],
                description=item.get('description', ''),
                due_date=due_date,
                priority=item.get('priority', 1),
                completed=item.get('is_completed', False),
                project_id=item.get('project_id'),
                labels=item.get('labels', [])
            )

        except Exception as e:
            print(f"⚠️  Error parsing task: {e}")
            return None

    def add_task(
        self,
        content: str,
        description: str = None,
        due_date: str = None,
        priority: int = 1,
        project_id: str = None,
        labels: List[str] = None
    ) -> Optional[TodoistTask]:
        """Add a task to Todoist.

        Args:
            content: Task title
            description: Task description
            due_date: Due date in natural language or ISO format
            priority: Priority 1-4 (4 is highest)
            project_id: Project ID to add task to
            labels: List of label names

        Returns:
            Created TodoistTask or None
        """
        try:
            url = f"{self.base_url}/tasks"
            
            payload = {
                "content": content,
                "priority": priority
            }
            
            if description:
                payload["description"] = description
            if due_date:
                payload["due_string"] = due_date
            if project_id:
                payload["project_id"] = project_id
            if labels:
                payload["labels"] = labels

            response = requests.post(url, headers=self.headers, json=payload)
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Task created in Todoist: {content}")
                return self._parse_task(data)
            else:
                print(f"❌ Error creating task: {response.status_code} - {response.text}")
                return None

        except Exception as e:
            print(f"❌ Error creating task: {e}")
            return None

    def complete_task(self, task_id: str) -> bool:
        """Mark a task as completed.

        Args:
            task_id: Todoist task ID

        Returns:
            True if successful
        """
        try:
            url = f"{self.base_url}/tasks/{task_id}/close"
            response = requests.post(url, headers=self.headers)
            
            if response.status_code == 204:
                print(f"✅ Task {task_id} marked as completed")
                return True
            else:
                print(f"❌ Error completing task: {response.status_code}")
                return False

        except Exception as e:
            print(f"❌ Error completing task: {e}")
            return False

    def get_projects(self) -> List[Dict[str, str]]:
        """Get all Todoist projects.

        Returns:
            List of project dicts with id and name
        """
        try:
            url = f"{self.base_url}/projects"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                projects = response.json()
                return [{'id': p['id'], 'name': p['name']} for p in projects]
            else:
                print(f"❌ Error fetching projects: {response.status_code}")
                return []

        except Exception as e:
            print(f"❌ Error fetching projects: {e}")
            return []

