#!/usr/bin/env python3
"""
数据库迁移脚本
用于添加新的字段

用法：在backend目录下运行
    cd backend
    python ../scripts/migrate.py
"""
import sys
import os

# 切换到backend目录
backend_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(backend_dir)
sys.path.insert(0, backend_dir)

from database import Base, engine

def migrate():
    print("开始数据库迁移...")
    print(f"数据库文件: {os.path.join('data', 'wrong_questions.db')}")
    
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ 数据库迁移完成！")
        print("\n新增字段:")
        print("  - wrong_questions.pre_generated_questions (TEXT): 预生成的相似题目")
    except Exception as e:
        print(f"❌ 迁移失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    migrate()
