import json
import os
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional

WRONG_BOOK_FILE = "wrong_questions.json"

def load_wrong_questions() -> List[Dict[str, Any]]:
    if os.path.exists(WRONG_BOOK_FILE):
        try:
            with open(WRONG_BOOK_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载错题本失败: {e}")
    return []

def save_wrong_questions(questions: List[Dict[str, Any]]) -> bool:
    try:
        with open(WRONG_BOOK_FILE, 'w', encoding='utf-8') as f:
            json.dump(questions, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"保存错题本失败: {e}")
        return False

def get_problem_type_keywords() -> Dict[str, List[str]]:
    return {
        "planting": ["植树", "路灯", "安装", "每隔", "距离", "棵树", "棵数", "路长", "段数"],
        "cycle": ["周期", "重复", "循环", "第几天", "排列", "规律", "依次"],
        "division": ["除法", "平均分", "余数", "剩下", "分组", "分配", "每组", "每人"],
        "shopping": ["购物", "单价", "总价", "数量", "元", "角", "分", "花钱", "买", "价格"],
        "time": ["时间", "年", "月", "日", "星期", "闰年", "平年", "小时", "分钟", "几点"],
        "geometry": ["图形", "三角形", "正方形", "长方形", "面积", "周长", "对称", "轴对称", "边", "角"],
        "chain_calc": ["连乘", "连除", "逐步", "分步", "依次", "连续"],
        "flowchart": ["流程", "步骤", "方框", "计算过程", "顺序"],
        "unit": ["单位", "换算", "米", "厘米", "千米", "分米", "毫米", "长度"],
        "multiple": ["倍数", "几倍", "是几倍", "倍", "倍数的"]
    }

def classify_question(question: str, answer: str) -> str:
    question_full = question + " " + answer
    keywords = get_problem_type_keywords()
    
    scores = {}
    for type_id, words in keywords.items():
        score = sum(1 for word in words if word in question_full)
        scores[type_id] = score
    
    max_score = max(scores.values()) if scores else 0
    if max_score > 0:
        for type_id, score in scores.items():
            if score == max_score:
                return type_id
    
    return "other"

classify_question = classify_question

class WrongBookService:
    def __init__(self):
        self.questions = load_wrong_questions()
    
    def reload(self):
        self.questions = load_wrong_questions()
    
    def get_all(self, only_active: bool = False) -> List[Dict[str, Any]]:
        questions = self.questions
        if only_active:
            questions = [q for q in questions if q.get('active', True)]
        return sorted(questions, key=lambda x: x.get('created_at', ''), reverse=True)
    
    def get_by_grade(self, grade: str, only_active: bool = False) -> List[Dict[str, Any]]:
        questions = [q for q in self.questions if q.get('grade') == grade]
        if only_active:
            questions = [q for q in questions if q.get('active', True)]
        return sorted(questions, key=lambda x: x.get('created_at', ''), reverse=True)
    
    def get_by_type(self, type_id: str, only_active: bool = False) -> List[Dict[str, Any]]:
        questions = [q for q in self.questions if q.get('type') == type_id]
        if only_active:
            questions = [q for q in questions if q.get('active', True)]
        return sorted(questions, key=lambda x: x.get('created_at', ''), reverse=True)
    
    def get_by_type_and_grade(self, type_id: str, grade: str, only_active: bool = False) -> List[Dict[str, Any]]:
        questions = [q for q in self.questions if q.get('type') == type_id and q.get('grade') == grade]
        if only_active:
            questions = [q for q in questions if q.get('active', True)]
        return sorted(questions, key=lambda x: x.get('created_at', ''), reverse=True)
    
    def get_types(self, grade: str = None) -> List[Dict[str, Any]]:
        questions = self.questions
        if grade:
            questions = [q for q in questions if q.get('grade') == grade]
        
        type_count = {}
        type_active_count = {}
        for q in questions:
            t = q.get('type', 'other')
            type_count[t] = type_count.get(t, 0) + 1
            if q.get('active', True):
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
        
        config = self._load_config_types()
        for cfg_type in config:
            all_type_ids.add(cfg_type.get('id'))
            if cfg_type.get('id') not in type_names:
                type_names[cfg_type.get('id')] = cfg_type.get('name', cfg_type.get('id'))
        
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
    
    def _load_config_types(self) -> List[Dict[str, Any]]:
        try:
            config_file = os.path.join(os.path.dirname(__file__), "problem_config.json")
            if os.path.exists(config_file):
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    return config.get("problem_types", [])
        except Exception as e:
            print(f"加载配置类型失败: {e}")
        return []
    
    def add(self, question: str, answer: Optional[str] = "", grade: str = "", type: str = "", source: str = "manual") -> Dict[str, Any]:
        q_type = type if type else classify_question(question, answer or "")
        
        new_question = {
            'id': str(uuid.uuid4()),
            'question': question,
            'answer': answer or "",
            'type': q_type,
            'grade': grade,
            'source': source,
            'created_at': datetime.now().isoformat(),
            'solved_count': 0,
            'correct_count': 0,
            'active': True
        }
        
        self.questions.append(new_question)
        save_wrong_questions(self.questions)
        return new_question
    
    def update(self, question_id: str, question: str = None, answer: str = None, active: bool = None) -> Optional[Dict[str, Any]]:
        for q in self.questions:
            if q.get('id') == question_id:
                if question is not None:
                    q['question'] = question
                if answer is not None:
                    q['answer'] = answer
                if active is not None:
                    q['active'] = active
                q['updated_at'] = datetime.now().isoformat()
                save_wrong_questions(self.questions)
                return q
        return None
    
    def delete(self, question_id: str) -> bool:
        original_count = len(self.questions)
        self.questions = [q for q in self.questions if q.get('id') != question_id]
        if len(self.questions) < original_count:
            save_wrong_questions(self.questions)
            return True
        return False
    
    def record_result(self, question_id: str, is_correct: bool):
        for q in self.questions:
            if q.get('id') == question_id:
                if is_correct:
                    q['correct_count'] = q.get('correct_count', 0) + 1
                    if q['correct_count'] >= 10:
                        q['active'] = False
                else:
                    q['correct_count'] = 0
                q['last_result'] = 'correct' if is_correct else 'wrong'
                q['last_tested_at'] = datetime.now().isoformat()
                save_wrong_questions(self.questions)
                break
    
    def get_for_review(self, count: int = 5, type_id: str = None) -> List[Dict[str, Any]]:
        import random
        
        if type_id:
            available = [q for q in self.questions if q.get('type') == type_id and q.get('active', True)]
        else:
            available = [q for q in self.questions if q.get('active', True)]
        
        if not available:
            return []
        
        # 按权重排序：做错的次数越多、正确次数越少的题目优先
        weighted = []
        for q in available:
            weight = q.get('solved_count', 0) * 2 - q.get('correct_count', 0)
            if q.get('last_result') == 'wrong':
                weight += 5
            weighted.append((weight, q))
        
        weighted.sort(key=lambda x: -x[0])
        
        if len(weighted) <= count:
            all_questions = [q for _, q in weighted]
            if len(all_questions) >= count:
                return random.sample(all_questions, count)
            while len(all_questions) < count:
                all_questions.append(random.choice(all_questions))
            return all_questions[:count]
        
        top_count = max(count, len(weighted) // 2)
        top_questions = [q for _, q in weighted[:top_count]]
        
        return random.sample(top_questions, min(count, len(top_questions)))

wrong_book_service = WrongBookService()
