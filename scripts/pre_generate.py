#!/usr/bin/env python3
"""
预生成题目脚本

用法：在backend目录下运行
    cd backend
    python ../scripts/pre_generate.py                    # 为所有错题预生成题目
    python ../scripts/pre_generate.py --count 5          # 每道错题生成5道
    python ../scripts/pre_generate.py --type planting    # 只为植树问题预生成
    python ../scripts/pre_generate.py --grade "三年级上"  # 只为指定年级预生成
    python ../scripts/pre_generate.py --dry-run          # 试运行，不实际调用API
"""
import asyncio
import json
import sys
import os

# 切换到backend目录
backend_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(backend_dir)
sys.path.insert(0, backend_dir)

from llm_service import llm_service
from services.wrong_book_db_service import DatabaseService
from database import init_database

def parse_args():
    import argparse
    parser = argparse.ArgumentParser(description="预生成题目脚本")
    parser.add_argument("--count", type=int, default=3, help="每道错题预生成的题目数量")
    parser.add_argument("--type", type=str, default=None, help="只处理指定类型")
    parser.add_argument("--grade", type=str, default=None, help="只处理指定年级")
    parser.add_argument("--dry-run", action="store_true", help="试运行，不实际调用API")
    return parser.parse_args()

def main():
    args = parse_args()
    
    print("=" * 60)
    print("预生成题目脚本")
    print("=" * 60)
    print(f"每道错题生成 {args.count} 道预生成题目")
    if args.type:
        print(f"只处理类型: {args.type}")
    if args.grade:
        print(f"只处理年级: {args.grade}")
    if args.dry_run:
        print("模式: 试运行（不调用API）")
    print("=" * 60)
    
    init_database()
    db_service = DatabaseService()
    
    all_wrong_questions = db_service.get_all(only_active=True)
    
    if args.type:
        all_wrong_questions = [q for q in all_wrong_questions if q.get("type") == args.type]
    
    if args.grade:
        all_wrong_questions = [q for q in all_wrong_questions if q.get("grade") == args.grade]
    
    if not all_wrong_questions:
        print("没有找到符合条件的错题")
        return
    
    print(f"找到 {len(all_wrong_questions)} 道错题需要处理")
    
    total_generated = 0
    total_skipped = 0
    
    async def generate_for_question(wq):
        nonlocal total_generated, total_skipped
        
        if db_service.get_pre_generated_questions(wq["id"]):
            print(f"  ⏭️ 跳过 {wq['id'][:8]}... (已有预生成题目)")
            total_skipped += 1
            return
        
        if args.dry_run:
            print(f"  📝 会为 {wq['id'][:8]}... 生成题目")
            return
        
        pre_generated = await llm_service.pre_generate_similar_questions(
            grade=wq.get("grade", "三年级上"),
            wrong_question=wq["question"],
            wrong_answer=wq.get("answer", ""),
            problem_type=wq.get("type", "other"),
            count=args.count
        )
        
        if pre_generated:
            db_service.save_pre_generated_questions(wq["id"], pre_generated)
            print(f"  ✅ 为 {wq['id'][:8]}... 生成了 {len(pre_generated)} 道题目")
            total_generated += len(pre_generated)
        else:
            print(f"  ❌ 为 {wq['id'][:8]}... 生成失败")
    
    async def main_async():
        for i, wq in enumerate(all_wrong_questions):
            print(f"[{i+1}/{len(all_wrong_questions)}] 处理错题...")
            await generate_for_question(wq)
        
        print("\n" + "=" * 60)
        print(f"完成！")
        print(f"  - 处理错题数: {len(all_wrong_questions)}")
        print(f"  - 已跳过（已有）: {total_skipped}")
        print(f"  - 新生成题目数: {total_generated}")
        print("=" * 60)
    
    asyncio.run(main_async())

if __name__ == "__main__":
    main()
