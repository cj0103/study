import sqlite3
import os
from typing import Dict, List, Any, Optional
from datetime import datetime

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
DB_FILE = os.path.join(DB_DIR, 'english_learning.db')

os.makedirs(DB_DIR, exist_ok=True)

def get_db_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """初始化数据库表"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dictation_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            word TEXT NOT NULL,
            module TEXT NOT NULL,
            grade TEXT NOT NULL,
            is_correct INTEGER NOT NULL,
            created_at TEXT NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS learning_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            module TEXT NOT NULL,
            grade TEXT NOT NULL,
            total_words INTEGER DEFAULT 0,
            learned_words INTEGER DEFAULT 0,
            last_study_time TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

class EnglishLearningDBService:
    """英语学习进度数据库服务"""
    
    def __init__(self):
        init_db()
    
    def record_dictation_result(
        self,
        word: str,
        module: str,
        grade: str,
        is_correct: bool
    ) -> int:
        """记录听写结果"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO dictation_records (word, module, grade, is_correct, created_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (word, module, grade, 1 if is_correct else 0, datetime.now().isoformat()))
        
        record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return record_id
    
    def get_module_progress(self, grade: str, module: str) -> Dict[str, Any]:
        """获取模块学习进度"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                COUNT(*) as total,
                SUM(is_correct) as correct_count
            FROM dictation_records
            WHERE grade = ? AND module = ?
        ''', (grade, module))
        
        row = cursor.fetchone()
        total = row['total'] or 0
        correct = row['correct_count'] or 0
        
        accuracy = round(correct / total * 100, 1) if total > 0 else 0.0
        
        conn.close()
        
        return {
            'module': module,
            'grade': grade,
            'total_attempts': total,
            'correct_count': correct,
            'accuracy': accuracy
        }
    
    def get_all_modules_progress(self, grade: str) -> List[Dict[str, Any]]:
        """获取所有模块的学习进度"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT module, grade,
                COUNT(*) as total,
                SUM(is_correct) as correct_count
            FROM dictation_records
            WHERE grade = ?
            GROUP BY module
            ORDER BY module
        ''', (grade,))
        
        results = []
        for row in cursor.fetchall():
            total = row['total']
            correct = row['correct_count'] or 0
            accuracy = round(correct / total * 100, 1) if total > 0 else 0.0
            
            results.append({
                'module': row['module'],
                'grade': row['grade'],
                'total_attempts': total,
                'correct_count': correct,
                'accuracy': accuracy
            })
        
        conn.close()
        return results
    
    def get_word_mastery(self, grade: str, module: str, word: str) -> Dict[str, Any]:
        """获取单词掌握情况"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                COUNT(*) as total,
                SUM(is_correct) as correct_count
            FROM dictation_records
            WHERE grade = ? AND module = ? AND word = ?
        ''', (grade, module, word))
        
        row = cursor.fetchone()
        total = row['total'] or 0
        correct = row['correct_count'] or 0
        accuracy = round(correct / total * 100, 1) if total > 0 else 0.0
        
        conn.close()
        
        return {
            'word': word,
            'module': module,
            'grade': grade,
            'total_attempts': total,
            'correct_count': correct,
            'accuracy': accuracy
        }
    
    def get_recent_records(self, grade: str, module: str = None, limit: int = 20) -> List[Dict[str, Any]]:
        """获取最近的记录"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if module:
            cursor.execute('''
                SELECT word, module, is_correct, created_at
                FROM dictation_records
                WHERE grade = ? AND module = ?
                ORDER BY created_at DESC
                LIMIT ?
            ''', (grade, module, limit))
        else:
            cursor.execute('''
                SELECT word, module, is_correct, created_at
                FROM dictation_records
                WHERE grade = ?
                ORDER BY created_at DESC
                LIMIT ?
            ''', (grade, limit))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'word': row['word'],
                'module': row['module'],
                'is_correct': bool(row['is_correct']),
                'created_at': row['created_at']
            })
        
        conn.close()
        return results
    
    def get_overall_stats(self, grade: str) -> Dict[str, Any]:
        """获取整体学习统计"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                COUNT(*) as total_records,
                SUM(is_correct) as total_correct,
                COUNT(DISTINCT module) as modules_learned,
                COUNT(DISTINCT word) as words_practiced
            FROM dictation_records
            WHERE grade = ?
        ''', (grade,))
        
        row = cursor.fetchone()
        total = row['total_records'] or 0
        correct = row['total_correct'] or 0
        
        accuracy = round(correct / total * 100, 1) if total > 0 else 0.0
        
        conn.close()
        
        return {
            'grade': grade,
            'total_records': total,
            'total_correct': correct,
            'accuracy': accuracy,
            'modules_learned': row['modules_learned'] or 0,
            'words_practiced': row['words_practiced'] or 0
        }
    
    def reset_module_progress(self, grade: str, module: str) -> bool:
        """重置模块进度"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            DELETE FROM dictation_records
            WHERE grade = ? AND module = ?
        ''', (grade, module))
        
        deleted = cursor.rowcount
        conn.commit()
        conn.close()
        
        return deleted > 0
    
    def get_weak_words(self, grade: str, module: str = None, accuracy_threshold: float = 60.0) -> List[Dict[str, Any]]:
        """获取薄弱单词（正确率低于阈值）"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if module:
            cursor.execute('''
                SELECT word, module,
                    COUNT(*) as total,
                    SUM(is_correct) as correct_count
                FROM dictation_records
                WHERE grade = ? AND module = ?
                GROUP BY word
                HAVING (CAST(SUM(is_correct) AS FLOAT) / COUNT(*) * 100) < ?
                ORDER BY (CAST(SUM(is_correct) AS FLOAT) / COUNT(*)) ASC
            ''', (grade, module, accuracy_threshold))
        else:
            cursor.execute('''
                SELECT word, module,
                    COUNT(*) as total,
                    SUM(is_correct) as correct_count
                FROM dictation_records
                WHERE grade = ?
                GROUP BY word
                HAVING (CAST(SUM(is_correct) AS FLOAT) / COUNT(*) * 100) < ?
                ORDER BY (CAST(SUM(is_correct) AS FLOAT) / COUNT(*)) ASC
            ''', (grade, accuracy_threshold))
        
        results = []
        for row in cursor.fetchall():
            total = row['total']
            correct = row['correct_count'] or 0
            accuracy = round(correct / total * 100, 1) if total > 0 else 0.0
            
            results.append({
                'word': row['word'],
                'module': row['module'],
                'grade': grade,
                'total_attempts': total,
                'correct_count': correct,
                'accuracy': accuracy
            })
        
        conn.close()
        return results

english_learning_db_service = EnglishLearningDBService()
