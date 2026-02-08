import sqlite3
import json
import os
from datetime import datetime
from app.utils.logger import LogManager

class SessionManager:
    """会话管理器"""
    
    def __init__(self, db_path="sessions.db"):
        self.db_path = db_path
        self.log = LogManager.get_instance()
        self.init_database()
    
    def init_database(self):
        """初始化数据库"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 创建会话表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    subtitle TEXT,
                    icon TEXT DEFAULT 'AI',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    is_archived INTEGER DEFAULT 0
                )
            ''')
            
            # 创建消息表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    is_self INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES sessions (id)
                )
            ''')
            
            conn.commit()
            conn.close()
            
            self.log.info("Database initialized successfully")
        except Exception as e:
            self.log.error(f"Failed to initialize database: {e}")
            self.log.exception("Database initialization error")
    
    def _get_connection(self):
        """获取数据库连接"""
        return sqlite3.connect(self.db_path)

    def create_session(self, title, subtitle="", icon="AI"):
        """创建新会话"""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            now = datetime.now().isoformat()
            cursor.execute(
                "INSERT INTO sessions (title, subtitle, icon, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                (title, subtitle, icon, now, now)
            )
            
            session_id = cursor.lastrowid
            conn.commit()
            
            self.log.info(f"Session created: {session_id} - {title}")
            return session_id
        except Exception as e:
            self.log.error(f"Failed to create session: {e}")
            return None
        finally:
            if conn:
                conn.close()
    
    def get_sessions(self, include_archived=False, limit=100, offset=0):
        """获取会话列表"""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            if include_archived:
                cursor.execute(
                    "SELECT * FROM sessions ORDER BY updated_at DESC LIMIT ? OFFSET ?",
                    (limit, offset)
                )
            else:
                cursor.execute(
                    "SELECT * FROM sessions WHERE is_archived = 0 ORDER BY updated_at DESC LIMIT ? OFFSET ?",
                    (limit, offset)
                )
            
            sessions = []
            for row in cursor.fetchall():
                sessions.append({
                    "id": row[0],
                    "title": row[1],
                    "subtitle": row[2],
                    "icon": row[3],
                    "created_at": row[4],
                    "updated_at": row[5],
                    "is_archived": row[6]
                })
            
            return sessions
        except Exception as e:
            self.log.error(f"Failed to get sessions: {e}")
            return []
        finally:
            if conn:
                conn.close()
    
    def get_session(self, session_id):
        """获取单个会话"""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM sessions WHERE id = ?", (session_id,))
            row = cursor.fetchone()
            
            if row:
                return {
                    "id": row[0],
                    "title": row[1],
                    "subtitle": row[2],
                    "icon": row[3],
                    "created_at": row[4],
                    "updated_at": row[5],
                    "is_archived": row[6]
                }
            return None
        except Exception as e:
            self.log.error(f"Failed to get session: {e}")
            return None
        finally:
            if conn:
                conn.close()
    
    def update_session(self, session_id, title=None, subtitle=None, icon=None):
        """更新会话"""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            updates = []
            params = []
            
            if title is not None:
                updates.append("title = ?")
                params.append(title)
            if subtitle is not None:
                updates.append("subtitle = ?")
                params.append(subtitle)
            if icon is not None:
                updates.append("icon = ?")
                params.append(icon)
            
            # 更新时间
            updates.append("updated_at = ?")
            params.append(datetime.now().isoformat())
            params.append(session_id)
            
            if updates:
                sql = f"UPDATE sessions SET {', '.join(updates)} WHERE id = ?"
                cursor.execute(sql, params)
                conn.commit()
                
                self.log.info(f"Session updated: {session_id}")
                return True
            return False
        except Exception as e:
            self.log.error(f"Failed to update session: {e}")
            return False
        finally:
            if conn:
                conn.close()
    
    def archive_session(self, session_id, archive=True):
        """归档会话"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute(
                "UPDATE sessions SET is_archived = ? WHERE id = ?",
                (1 if archive else 0, session_id)
            )
            
            conn.commit()
            conn.close()
            
            action = "archived" if archive else "unarchived"
            self.log.info(f"Session {action}: {session_id}")
            return True
        except Exception as e:
            self.log.error(f"Failed to archive session: {e}")
            return False
    
    def delete_session(self, session_id):
        """删除会话"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 先删除相关消息
            cursor.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
            
            # 再删除会话
            cursor.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
            
            conn.commit()
            conn.close()
            
            self.log.info(f"Session deleted: {session_id}")
            return True
        except Exception as e:
            self.log.error(f"Failed to delete session: {e}")
            return False
    
    def add_message(self, session_id, content, is_self):
        """添加消息"""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            now = datetime.now().isoformat()
            cursor.execute(
                "INSERT INTO messages (session_id, content, is_self, created_at) VALUES (?, ?, ?, ?)",
                (session_id, content, 1 if is_self else 0, now)
            )
            
            # 更新会话的更新时间
            cursor.execute(
                "UPDATE sessions SET updated_at = ? WHERE id = ?",
                (now, session_id)
            )
            
            conn.commit()
            return True
        except Exception as e:
            self.log.error(f"Failed to add message: {e}")
            return False
        finally:
            if conn:
                conn.close()
    
    def get_messages(self, session_id):
        """获取会话消息"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT id, content, is_self, created_at FROM messages WHERE session_id = ? ORDER BY created_at ASC",
                (session_id,)
            )
            
            messages = []
            for row in cursor.fetchall():
                messages.append({
                    "id": row[0],
                    "content": row[1],
                    "is_self": row[2] == 1,
                    "created_at": row[3]
                })
            
            conn.close()
            return messages
        except Exception as e:
            self.log.error(f"Failed to get messages: {e}")
            return []
    
    def clear_messages(self, session_id):
        """清空会话消息"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
            conn.commit()
            conn.close()
            
            self.log.info(f"Messages cleared for session: {session_id}")
            return True
        except Exception as e:
            self.log.error(f"Failed to clear messages: {e}")
            return False
    
    def export_session(self, session_id, export_path=None):
        """导出会话"""
        try:
            session = self.get_session(session_id)
            if not session:
                return None
            
            messages = self.get_messages(session_id)
            
            export_data = {
                "session": session,
                "messages": messages
            }
            
            if not export_path:
                export_path = f"session_{session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            
            self.log.info(f"Session exported: {export_path}")
            return export_path
        except Exception as e:
            self.log.error(f"Failed to export session: {e}")
            return None
    
    def import_session(self, import_path):
        """导入会话"""
        try:
            # 读取导入文件
            with open(import_path, 'r', encoding='utf-8') as f:
                import_data = json.load(f)
            
            # 提取会话数据
            session_data = import_data.get("session", {})
            messages_data = import_data.get("messages", [])
            
            # 验证数据完整性
            if not session_data or not "title" in session_data:
                self.log.error("Invalid session data in import file")
                return None
            
            # 创建新会话
            new_session_id = self.create_session(
                session_data["title"] + " (导入)",
                session_data.get("subtitle", ""),
                session_data.get("icon", "AI")
            )
            
            if not new_session_id:
                self.log.error("Failed to create new session for import")
                return None
            
            # 导入消息
            for msg in messages_data:
                content = msg.get("content", "")
                is_self = msg.get("is_self", False)
                if content:
                    self.add_message(new_session_id, content, is_self)
            
            self.log.info(f"Session imported successfully: {new_session_id}")
            return new_session_id
        except Exception as e:
            self.log.error(f"Failed to import session: {e}")
            return None
