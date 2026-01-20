# 错题本数据库服务
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
import json
import os

from database import (
    get_session, WrongQuestionModel, ProblemTypeModel,
    init_database, migrate_from_json
)

WRONG_BOOK_FILE = "wrong_questions.json"

class DatabaseService:
    """错题本数据库服务"""
    
    def __init__(self):
        init_database()
    
    # ==================== 错题操作 ====================
    
    def get_all(self, only_active: bool = False) -> List[Dict[str, Any]]:
        """获取所有错题"""
        session = get_session()
        try:
            query = session.query(WrongQuestionModel)
            if only_active:
                query = query.filter(WrongQuestionModel.active == True)
            questions = query.order_by(WrongQuestionModel.created_at.desc()).all()
            return [self._model_to_dict(q) for q in questions]
        finally:
            session.close()
    
    def get_by_type(self, type_id: str, only_active: bool = False) -> List[Dict[str, Any]]:
        """按类型获取错题"""
        session = get_session()
        try:
            query = session.query(WrongQuestionModel).filter(WrongQuestionModel.type == type_id)
            if only_active:
                query = query.filter(WrongQuestionModel.active == True)
            questions = query.order_by(WrongQuestionModel.created_at.desc()).all()
            return [self._model_to_dict(q) for q in questions]
        finally:
            session.close()
    
    def get_by_grade(self, grade: str, only_active: bool = False) -> List[Dict[str, Any]]:
        """按年级获取错题"""
        session = get_session()
        try:
            query = session.query(WrongQuestionModel).filter(WrongQuestionModel.grade == grade)
            if only_active:
                query = query.filter(WrongQuestionModel.active == True)
            questions = query.order_by(WrongQuestionModel.created_at.desc()).all()
            return [self._model_to_dict(q) for q in questions]
        finally:
            session.close()
    
    def get_by_type_and_grade(self, type_id: str, grade: str, only_active: bool = False) -> List[Dict[str, Any]]:
        """按类型和年级获取错题"""
        session = get_session()
        try:
            query = session.query(WrongQuestionModel).filter(
                WrongQuestionModel.type == type_id,
                WrongQuestionModel.grade == grade
            )
            if only_active:
                query = query.filter(WrongQuestionModel.active == True)
            questions = query.order_by(WrongQuestionModel.created_at.desc()).all()
            return [self._model_to_dict(q) for q in questions]
        finally:
            session.close()
    
    def add(self, question: str, answer: str = "", grade: str = "", type: str = "other", source: str = "manual") -> Dict[str, Any]:
        """添加错题"""
        session = get_session()
        try:
            new_id = str(uuid.uuid4())
            wq = WrongQuestionModel(
                id=new_id,
                question=question,
                answer=answer or "",
                type=type,
                grade=grade,
                source=source,
                active=True,
                solved_count=0,
                correct_count=0,
                created_at=datetime.now()
            )
            session.add(wq)
            session.commit()
            return self._model_to_dict(wq)
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def update(self, question_id: str, question: str = None, answer: str = None, active: bool = None) -> Optional[Dict[str, Any]]:
        """更新错题"""
        session = get_session()
        try:
            wq = session.query(WrongQuestionModel).filter_by(id=question_id).first()
            if not wq:
                return None
            if question is not None:
                wq.question = question
            if answer is not None:
                wq.answer = answer
            if active is not None:
                wq.active = active
            wq.updated_at = datetime.now()
            session.commit()
            return self._model_to_dict(wq)
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def delete(self, question_id: str) -> bool:
        """删除错题"""
        session = get_session()
        try:
            wq = session.query(WrongQuestionModel).filter_by(id=question_id).first()
            if not wq:
                return False
            session.delete(wq)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def record_result(self, question_id: str, is_correct: bool):
        """记录答题结果"""
        session = get_session()
        try:
            wq = session.query(WrongQuestionModel).filter_by(id=question_id).first()
            if wq:
                if is_correct:
                    wq.correct_count = (wq.correct_count or 0) + 1
                    if wq.correct_count >= 10:
                        wq.active = False
                else:
                    wq.correct_count = 0
                wq.last_result = 'correct' if is_correct else 'wrong'
                wq.last_tested_at = datetime.now()
                session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    # ==================== 预生成题目操作 ====================
    
    def save_pre_generated_questions(self, wrong_question_id: str, questions: List[Dict[str, Any]]) -> bool:
        """保存预生成的相似题目"""
        session = get_session()
        try:
            wq = session.query(WrongQuestionModel).filter_by(id=wrong_question_id).first()
            if not wq:
                return False
            wq.pre_generated_questions = json.dumps(questions, ensure_ascii=False)
            wq.updated_at = datetime.now()
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_pre_generated_questions(self, wrong_question_id: str) -> List[Dict[str, Any]]:
        """获取预生成的相似题目"""
        session = get_session()
        try:
            wq = session.query(WrongQuestionModel).filter_by(id=wrong_question_id).first()
            if not wq or not wq.pre_generated_questions:
                return []
            return json.loads(wq.pre_generated_questions)
        except Exception as e:
            return []
        finally:
            session.close()
    
    def get_all_pre_generated_questions(self, count: int = 5, type_id: str = None, grade: str = None) -> List[Dict[str, Any]]:
        """从所有预生成题目中随机抽取"""
        import random
        session = get_session()
        try:
            query = session.query(WrongQuestionModel).filter(
                WrongQuestionModel.active == True,
                WrongQuestionModel.pre_generated_questions != "[]"
            )
            if type_id:
                query = query.filter(WrongQuestionModel.type == type_id)
            if grade:
                query = query.filter(WrongQuestionModel.grade == grade)
            
            questions = query.all()
            if not questions:
                return []
            
            all_pre_generated = []
            for q in questions:
                pre_qs = json.loads(q.pre_generated_questions) if q.pre_generated_questions else []
                for pgq in pre_qs:
                    pgq['source_wrong_id'] = q.id
                    pgq['source_wrong_type'] = q.type
                    pgq['source_wrong_question'] = q.question
                    pgq['source_wrong_answer'] = q.answer
                all_pre_generated.extend(pre_qs)
            
            if not all_pre_generated:
                return []
            
            return random.sample(all_pre_generated, min(count, len(all_pre_generated)))
        finally:
            session.close()
    
    def get_for_review(self, count: int = 5, type_id: str = None, grade: str = None) -> List[Dict[str, Any]]:
        """获取复习题目（按权重）"""
        import random
        session = get_session()
        try:
            query = session.query(WrongQuestionModel).filter(WrongQuestionModel.active == True)
            if type_id:
                query = query.filter(WrongQuestionModel.type == type_id)
            if grade:
                query = query.filter(WrongQuestionModel.grade == grade)
            
            questions = query.all()
            if not questions:
                return []
            
            # 按权重排序
            weighted = []
            for q in questions:
                weight = (q.solved_count or 0) * 2 - (q.correct_count or 0)
                if q.last_result == 'wrong':
                    weight += 5
                weighted.append((weight, q))
            
            weighted.sort(key=lambda x: -x[0])
            
            if len(weighted) <= count:
                all_qs = [self._model_to_dict(q) for _, q in weighted]
                # 重复使用以凑够数量
                while len(all_qs) < count:
                    all_qs.append(all_qs[0])
                return all_qs[:count]
            
            top_count = max(count, len(weighted) // 2)
            top_questions = [q for _, q in weighted[:top_count]]
            selected = random.sample(top_questions, min(count, len(top_questions)))
            return [self._model_to_dict(q) for q in selected]
        finally:
            session.close()
    
    # ==================== 类型统计 ====================
    
    def get_types(self, grade: str = None) -> List[Dict[str, Any]]:
        """获取类型统计"""
        session = get_session()
        try:
            query = session.query(WrongQuestionModel)
            if grade:
                query = query.filter(WrongQuestionModel.grade == grade)
            questions = query.all()
            
            type_count = {}
            type_active_count = {}
            for q in questions:
                t = q.type or 'other'
                type_count[t] = type_count.get(t, 0) + 1
                if q.active:
                    type_active_count[t] = type_active_count.get(t, 0) + 1
            
            type_names = {
                "planting": "植树/路灯问题",
                "cycle": "周期问题",
                "division": "除法应用问题",
                "shopping": "单价数量总价问题",
                "time": "时间问题",
                "geometry": "几何问题",
                "chain_calc": "连乘连除问题",
                "flowchart": "流程图问题",
                "unit": "单位换算问题",
                "multiple": "倍数关系问题",
                "other": "其他"
            }
            
            all_type_ids = set(type_names.keys())
            all_type_ids.update(type_count.keys())
            all_type_ids.update(type_active_count.keys())
            
            types = []
            for type_id in sorted(all_type_ids):
                name = type_names.get(type_id, type_id)
                types.append({
                    'id': type_id,
                    'name': name,
                    'count': type_count.get(type_id, 0),
                    'active_count': type_active_count.get(type_id, 0)
                })
            
            return types
        finally:
            session.close()
    
    # ==================== 数据迁移 ====================
    
    def migrate_from_json(self, json_file: str = WRONG_BOOK_FILE):
        """从 JSON 文件迁移数据"""
        if not os.path.exists(json_file):
            print(f"JSON 文件不存在: {json_file}")
            return
        
        session = get_session()
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                questions = json.load(f)
            
            migrated = 0
            for q in questions:
                existing = session.query(WrongQuestionModel).filter_by(id=q.get('id')).first()
                if not existing:
                    wq = WrongQuestionModel(
                        id=q.get('id', str(uuid.uuid4())),
                        question=q.get('question', ''),
                        answer=q.get('answer', ''),
                        type=q.get('type', 'other'),
                        grade=q.get('grade', ''),
                        source=q.get('source', 'manual'),
                        active=q.get('active', True),
                        solved_count=q.get('solved_count', 0),
                        correct_count=q.get('correct_count', 0),
                        last_result=q.get('last_result'),
                        created_at=datetime.fromisoformat(q['created_at']) if q.get('created_at') else datetime.now()
                    )
                    session.add(wq)
                    migrated += 1
            
            session.commit()
            print(f"迁移完成，共导入 {migrated} 条新错题")
        except Exception as e:
            session.rollback()
            print(f"迁移失败: {e}")
        finally:
            session.close()
    
    def _model_to_dict(self, model) -> Dict[str, Any]:
        """模型转字典"""
        return {
            'id': model.id,
            'question': model.question,
            'answer': model.answer or '',
            'type': model.type or 'other',
            'grade': model.grade or '',
            'source': model.source or 'manual',
            'active': model.active if model.active is not None else True,
            'solved_count': model.solved_count or 0,
            'correct_count': model.correct_count or 0,
            'last_result': model.last_result,
            'created_at': model.created_at.isoformat() if model.created_at else datetime.now().isoformat()
        }

# 创建全局服务实例
db_service = DatabaseService()
