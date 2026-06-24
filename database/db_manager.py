import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from contextlib import contextmanager
import bcrypt
from utils.logger import setup_logger

logger = setup_logger("database.db_manager")

class DBManager:
    def __init__(self, db_path: str = "startupsage.db"):
        self.db_path = db_path
        self.init_db()

    @contextmanager
    def get_connection(self):
        """Returns a connection to the SQLite database."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def init_db(self):
        """Initializes database tables if they do not exist."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Create users table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        username TEXT PRIMARY KEY,
                        password_hash TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Create analyses table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS analyses (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT NOT NULL,
                        title TEXT NOT NULL,
                        idea_details TEXT NOT NULL,
                        market_research TEXT,
                        competitor_analysis TEXT,
                        swot_analysis TEXT,
                        financial_insights TEXT,
                        innovation_suggestions TEXT,
                        pdf_path TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (username) REFERENCES users (username) ON DELETE CASCADE
                    )
                """)
                
                # Create chat history table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS chat_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        analysis_id INTEGER NOT NULL,
                        sender TEXT NOT NULL,
                        message TEXT NOT NULL,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (analysis_id) REFERENCES analyses (id) ON DELETE CASCADE
                    )
                """)
                
                conn.commit()
                logger.info("Database initialized successfully.")
        except Exception as e:
            logger.critical(f"Failed to initialize database: {e}")
            raise e

    # User Auth Methods
    def register_user(self, username: str, password: str) -> bool:
        """Registers a new user with a hashed password. Returns True if successful."""
        username = username.strip().lower()
        if not username or not password:
            return False
            
        try:
            hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                    (username, hashed)
                )
                conn.commit()
                logger.info(f"User '{username}' registered successfully.")
                return True
        except sqlite3.IntegrityError:
            logger.warning(f"Registration failed: User '{username}' already exists.")
            return False
        except Exception as e:
            logger.error(f"Error during registration: {e}")
            return False

    def verify_user(self, username: str, password: str) -> bool:
        """Verifies user credentials. Returns True if valid."""
        username = username.strip().lower()
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
                row = cursor.fetchone()
                if row:
                    password_hash = row['password_hash']
                    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
        except Exception as e:
            logger.error(f"Error during user verification: {e}")
        return False

    # Analyses Methods
    def save_analysis(self, username: str, title: str, idea_details: Dict[str, Any],
                      market_research: Dict[str, Any], competitor_analysis: Dict[str, Any],
                      swot_analysis: Dict[str, Any], financial_insights: Dict[str, Any],
                      innovation_suggestions: Dict[str, Any], pdf_path: Optional[str] = None) -> Optional[int]:
        """Saves a complete business analysis report. Returns the generated analysis ID."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO analyses (
                        username, title, idea_details, market_research, 
                        competitor_analysis, swot_analysis, financial_insights, 
                        innovation_suggestions, pdf_path
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    username.strip().lower(),
                    title,
                    json.dumps(idea_details),
                    json.dumps(market_research),
                    json.dumps(competitor_analysis),
                    json.dumps(swot_analysis),
                    json.dumps(financial_insights),
                    json.dumps(innovation_suggestions),
                    pdf_path
                ))
                conn.commit()
                analysis_id = cursor.lastrowid
                logger.info(f"Saved analysis '{title}' (ID: {analysis_id}) for user '{username}'.")
                return analysis_id
        except Exception as e:
            logger.error(f"Failed to save analysis: {e}")
            return None

    def get_user_analyses(self, username: str) -> List[Dict[str, Any]]:
        """Retrieves summary listing of all analyses for a user (no large JSON payloads)."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT id, title, created_at, pdf_path FROM analyses WHERE username = ? ORDER BY created_at DESC",
                    (username.strip().lower(),)
                )
                rows = cursor.fetchall()
                return [dict(r) for r in rows]
        except Exception as e:
            logger.error(f"Failed to fetch analyses for user '{username}': {e}")
            return []

    def get_analysis(self, analysis_id: int) -> Optional[Dict[str, Any]]:
        """Retrieves a full analysis report by ID, parsing JSON columns automatically."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM analyses WHERE id = ?", (analysis_id,))
                row = cursor.fetchone()
                if row:
                    res = dict(row)
                    res['idea_details'] = json.loads(res['idea_details'])
                    res['market_research'] = json.loads(res['market_research']) if res['market_research'] else {}
                    res['competitor_analysis'] = json.loads(res['competitor_analysis']) if res['competitor_analysis'] else {}
                    res['swot_analysis'] = json.loads(res['swot_analysis']) if res['swot_analysis'] else {}
                    res['financial_insights'] = json.loads(res['financial_insights']) if res['financial_insights'] else {}
                    res['innovation_suggestions'] = json.loads(res['innovation_suggestions']) if res['innovation_suggestions'] else {}
                    return res
        except Exception as e:
            logger.error(f"Failed to fetch analysis {analysis_id}: {e}")
        return None

    def delete_analysis(self, analysis_id: int) -> bool:
        """Deletes an analysis report from the database."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM analyses WHERE id = ?", (analysis_id,))
                conn.commit()
                logger.info(f"Deleted analysis ID: {analysis_id}")
                return True
        except Exception as e:
            logger.error(f"Failed to delete analysis {analysis_id}: {e}")
            return False

    # Chat Memory Methods
    def save_chat_message(self, analysis_id: int, sender: str, message: str) -> bool:
        """Saves a chat message related to a specific analysis session."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO chat_history (analysis_id, sender, message) VALUES (?, ?, ?)",
                    (analysis_id, sender, message)
                )
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"Failed to save chat message: {e}")
            return False

    def get_chat_history(self, analysis_id: int) -> List[Dict[str, Any]]:
        """Retrieves complete chat history for an analysis session."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT sender, message, timestamp FROM chat_history WHERE analysis_id = ? ORDER BY timestamp ASC",
                    (analysis_id,)
                )
                rows = cursor.fetchall()
                return [dict(r) for r in rows]
        except Exception as e:
            logger.error(f"Failed to get chat history for analysis {analysis_id}: {e}")
            return []
