# 数据库连接和模型
import os
from sqlalchemy import create_engine, Column, String, Text, Boolean, Integer, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

# 数据库路径
DATA_DIR = "data"
DB_FILE = os.path.join(DATA_DIR, "wrong_questions.db")
DATABASE_URL = f"sqlite:///{DB_FILE}"

# 确保 data 目录存在
os.makedirs(DATA_DIR, exist_ok=True)

# 创建引擎
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class WrongQuestionModel(Base):
    """错题数据模型"""
    __tablename__ = "wrong_questions"
    
    id = Column(String(36), primary_key=True)
    question = Column(Text, nullable=False)
    answer = Column(String(255), default="")
    type = Column(String(50), default="other")
    grade = Column(String(20), default="")
    source = Column(String(20), default="manual")
    active = Column(Boolean, default=True)
    solved_count = Column(Integer, default=0)
    correct_count = Column(Integer, default=0)
    last_result = Column(String(10), default=None)
    pre_generated_questions = Column(Text, default="[]")
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

class ProblemTypeModel(Base):
    """问题类型配置模型"""
    __tablename__ = "problem_types"
    
    id = Column(String(50), primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, default="")
    tip = Column(Text, default="")
    grade = Column(String(20), default="三年级上")
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

def init_database():
    """初始化数据库表"""
    Base.metadata.create_all(bind=engine)

def get_session():
    """获取数据库会话"""
    return SessionLocal()

def migrate_from_json(json_file: str = "wrong_questions.json"):
    """从 JSON 文件迁移数据到数据库"""
    if not os.path.exists(json_file):
        print(f"JSON 文件不存在: {json_file}")
        return
    
    import json
    with open(json_file, 'r', encoding='utf-8') as f:
        questions = json.load(f)
    
    session = get_session()
    try:
        for q in questions:
            # 检查是否已存在
            existing = session.query(WrongQuestionModel).filter_by(id=q.get('id')).first()
            if not existing:
                wq = WrongQuestionModel(
                    id=q.get('id', str(datetime.now().timestamp())),
                    question=q.get('question', ''),
                    answer=q.get('answer', ''),
                    type=q.get('type', 'other'),
                    grade=q.get('grade', ''),
                    source=q.get('source', 'manual'),
                    active=q.get('active', True),
                    solved_count=q.get('solved_count', 0),
                    correct_count=q.get('correct_count', 0),
                    last_result=q.get('last_result'),
                    created_at=datetime.fromisoformat(q.get('created_at', datetime.now().isoformat())) if q.get('created_at') else datetime.now()
                )
                session.add(wq)
        session.commit()
        print(f"迁移完成，共导入 {len(questions)} 条错题")
    except Exception as e:
        session.rollback()
        print(f"迁移失败: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    init_database()
    print(f"数据库已初始化: {DB_FILE}")
