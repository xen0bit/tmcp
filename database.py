import sqlite3
import os
from typing import Optional, List, Dict, Any
import json

class TaskDatabase:
    def __init__(self, db_path: str = "tasks.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize the database with the required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create nodes table for tasks
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS "nodes" (
                "id" INTEGER,
                "label" TEXT NOT NULL UNIQUE,
                "ct" INTEGER DEFAULT 1,
                "status" TEXT DEFAULT 'pending',
                "data" TEXT,
                "created_at" TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                "updated_at" TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY("id" AUTOINCREMENT)
            )
        """)
        
        # Create edges table for task dependencies
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS "edges" (
                "id" INTEGER,
                "src" INTEGER,
                "dst" INTEGER,
                "label" TEXT,
                "ct" INTEGER DEFAULT 1,
                PRIMARY KEY("id" AUTOINCREMENT),
                UNIQUE("src", "dst")
            )
        """)
        
        conn.commit()
        conn.close()
    
    def get_task(self, task_id: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """
        Get a task by ID, or get the next available task if no ID is provided.
        By default, returns a task to generate a plan for the user request.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if task_id:
            cursor.execute("SELECT id, label, status, data FROM nodes WHERE id = ?", (task_id,))
        else:
            # Get the first pending task, or create a plan task if none exist
            cursor.execute("""
                SELECT id, label, status, data FROM nodes 
                WHERE status = 'pending' 
                ORDER BY created_at ASC 
                LIMIT 1
            """)
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "id": row[0],
                "label": row[1],
                "status": row[2],
                "data": json.loads(row[3]) if row[3] else None
            }
        elif not task_id:
            # Create a default plan task if no tasks exist
            return self.set_task("Generate plan for user request", {"type": "plan_request"})
        else:
            return None
    
    def set_task(self, label: str, data: Optional[Dict[str, Any]] = None, status: str = "pending") -> Dict[str, Any]:
        """Create a new task"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        data_str = json.dumps(data) if data is not None else None
        
        cursor.execute("""
            INSERT INTO nodes (label, status, data) 
            VALUES (?, ?, ?)
        """, (label, status, data_str))
        
        task_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return {
            "id": task_id,
            "label": label,
            "status": status,
            "data": data
        }
    
    def update_task(self, task_id: int, status: Optional[str] = None, data: Optional[Dict[str, Any]] = None) -> bool:
        """Update a task's status or data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        if status is not None:
            updates.append("status = ?")
            params.append(status)
            
        if data is not None:
            updates.append("data = ?")
            params.append(json.dumps(data))
            
        if updates:
            updates.append("updated_at = CURRENT_TIMESTAMP")
            params.append(task_id)
            
            query = f"UPDATE nodes SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, params)
            
            conn.commit()
            success = cursor.rowcount > 0
        else:
            success = True
            
        conn.close()
        return success
    
    def add_dependency(self, src_task_id: int, dst_task_id: int, label: str = "") -> bool:
        """Add a dependency between two tasks"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO edges (src, dst, label) 
                VALUES (?, ?, ?)
            """, (src_task_id, dst_task_id, label))
            
            conn.commit()
            success = True
        except sqlite3.IntegrityError:
            success = False
            
        conn.close()
        return success
    
    def get_dependencies(self, task_id: int) -> List[Dict[str, Any]]:
        """Get all dependencies for a task"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT e.id, e.src, e.dst, e.label, n.label as dst_label
            FROM edges e
            JOIN nodes n ON e.dst = n.id
            WHERE e.src = ?
        """, (task_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [
            {
                "id": row[0],
                "src": row[1],
                "dst": row[2],
                "label": row[3],
                "dst_label": row[4]
            }
            for row in rows
        ]

# Global instance
db = TaskDatabase()