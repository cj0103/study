# 英语听写服务
import random
import json
import os
from typing import List, Dict, Any
from config import get_english_vocabulary, get_english_modules, get_english_config

class EnglishService:
    """英语学习服务"""
    
    def __init__(self):
        self.vocabulary = get_english_vocabulary()
        self.modules = get_english_modules()
        self.config = get_english_config()
        self.listening_data = self._load_listening_data()
        self.choice_data = self._load_choice_data()
    
    def _load_listening_data(self) -> Dict[str, Any]:
        """加载听力理解数据"""
        config_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config')
        listening_file = os.path.join(config_dir, 'listening_comprehension.json')
        
        try:
            with open(listening_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载听力数据失败: {e}")
            return {}
    
    def _load_choice_data(self) -> Dict[str, Any]:
        """加载选择题数据"""
        config_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config')
        choice_file = os.path.join(config_dir, 'multiple_choice.json')
        
        try:
            with open(choice_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载选择题数据失败: {e}")
            return {}
    
    def get_available_modules(self, grade: str) -> List[Dict[str, Any]]:
        """获取可用的模块列表"""
        return self.modules
    
    def get_words_by_unit(self, grade: str, module: str) -> List[Dict[str, Any]]:
        """获取指定单元的单词列表"""
        grade_data = self.vocabulary.get(grade, [])
        if not grade_data:
            return []
        
        if isinstance(grade_data, list):
            return [w for w in grade_data if module in w.get('unit', '')]
        
        return grade_data.get(module, [])
    
    def generate_dictation(self, grade: str, module: str, count: int = 5) -> List[Dict[str, Any]]:
        """生成听写题目"""
        words = self.get_words_by_unit(grade, module)
        if not words:
            return []
        
        selected = random.sample(words, min(count, len(words)))
        return selected
    
    def check_dictation_answer(self, user_answer: str, correct_answer: str) -> Dict[str, Any]:
        """检查听写答案（忽略大小写和空格）"""
        user = user_answer.strip().lower()
        correct = correct_answer.strip().lower()
        
        # 标准化答案
        user_normalized = ' '.join(user.split())
        correct_normalized = ' '.join(correct.split())
        
        is_correct = user_normalized == correct_normalized
        
        return {
            'is_correct': is_correct,
            'correct_answer': correct_answer,
            'user_answer': user_answer
        }
    
    def get_listening_items(self, grade: str, count: int = 5) -> List[Dict[str, Any]]:
        """获取听力理解题目"""
        grade_data = self.listening_data.get(grade, {})
        listening_items = grade_data.get('听力理解', [])
        
        if not listening_items:
            return []
        
        selected = random.sample(listening_items, min(count, len(listening_items)))
        
        # 返回简化版题目（不包含答案）
        result = []
        for item in selected:
            result.append({
                'id': item.get('id'),
                'title': item.get('title'),
                'audio_text': item.get('audio_text'),
                'audio_file': f"/static/audio/listening/{item.get('id')}.mp3",
                'questions': [
                    {
                        'question': q.get('question'),
                        'options': q.get('options', []),
                        'type': q.get('type')
                    }
                    for q in item.get('questions', [])
                ]
            })
        
        return result
    
    def check_listening_answer(self, item_id: str, question_index: int, user_answer: str) -> Dict[str, Any]:
        """检查听力理解答案"""
        grade_data = self.listening_data.get('三年级上册', {})
        listening_items = grade_data.get('听力理解', [])
        
        # 找到对应的题目
        target_item = None
        for item in listening_items:
            if item.get('id') == item_id:
                target_item = item
                break
        
        if not target_item:
            return {'error': '题目不存在'}
        
        questions = target_item.get('questions', [])
        if question_index >= len(questions):
            return {'error': '问题不存在'}
        
        question = questions[question_index]
        correct_answer = question.get('answer', '')
        options = question.get('options', [])
        
        # 检查答案
        is_correct = user_answer.upper() == correct_answer.upper()
        
        return {
            'is_correct': is_correct,
            'correct_answer': correct_answer,
            'user_answer': user_answer,
            'correct_option': options[ord(correct_answer.upper()) - ord('A')] if correct_answer and options else '',
            'explanation': target_item.get('transcript', '')
        }
    
    def get_choice_questions(self, grade: str, count: int = 10, question_type: str = None) -> List[Dict[str, Any]]:
        """获取选择题题目"""
        grade_data = self.choice_data.get(grade, {})
        
        # 中文类型名到英文type的映射
        type_mapping = {
            '词汇': ['word_meaning', 'pronunciation'],
            '阅读理解': ['sentence_context', 'context_meaning']
        }
        
        # 获取所有题目
        all_questions = []
        for key, value in grade_data.items():
            if isinstance(value, list):
                all_questions.extend(value)
        
        # 根据类型过滤
        if question_type:
            allowed_types = type_mapping.get(question_type, [])
            if allowed_types:
                questions = [q for q in all_questions if q.get('type') in allowed_types]
            else:
                questions = all_questions
        else:
            questions = all_questions
        
        if not questions:
            return []
        
        selected = random.sample(questions, min(count, len(questions)))
        
        # 返回简化版题目（不包含答案）
        result = []
        for q in selected:
            result.append({
                'id': q.get('id'),
                'question': q.get('question'),
                'options': q.get('options', []),
                'type': q.get('type'),
                'category': q.get('category')
            })
        
        return result
    
    def check_choice_answer(self, question_id: str, user_answer: str) -> Dict[str, Any]:
        """检查选择题答案"""
        grade_data = self.choice_data.get('三年级上册', {})
        
        # 在所有类型中查找题目
        target_question = None
        for questions in grade_data.values():
            if isinstance(questions, list):
                for q in questions:
                    if q.get('id') == question_id:
                        target_question = q
                        break
        
        if not target_question:
            return {'error': '题目不存在'}
        
        correct_answer = target_question.get('answer', '')
        options = target_question.get('options', [])
        
        is_correct = user_answer.upper() == correct_answer.upper()
        
        return {
            'is_correct': is_correct,
            'correct_answer': correct_answer,
            'user_answer': user_answer,
            'correct_option': options[ord(correct_answer.upper()) - ord('A')] if correct_answer and options else '',
            'explanation': target_question.get('explanation', '')
        }

# 创建全局服务实例
english_service = EnglishService()
