import httpx
from typing import List, Dict, Any, Optional
from config.settings import settings
import json
import os

class LLMService:
    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=60.0,
            headers={"Authorization": f"Bearer {settings.API_KEY}"} if settings.API_KEY else {}
        )
        self.api_base = settings.API_BASE
    
    def reload_config(self):
        """重新加载配置"""
        from config import load_json_config
        self.config = load_json_config('math.json')
        self.difficulties = load_json_config('common.json').get('difficulties', {})
    
    def get_problem_types(self, grade: str = None) -> List[Dict[str, Any]]:
        """获取问题类型列表，可按年级筛选"""
        from config import get_math_config
        types = get_math_config().get("problem_types", [])
        if grade:
            types = [pt for pt in types if pt.get("grade", "") == grade]
        return types
    
    def get_difficulties(self) -> Dict[str, Any]:
        """获取难度配置"""
        from config import get_difficulties
        return get_difficulties()
    
    def get_problem_type(self, type_id: str) -> Optional[Dict[str, Any]]:
        """获取指定问题类型"""
        for pt in self.get_problem_types():
            if pt["id"] == type_id:
                return pt
        return None
    
    async def generate_by_problem_type(
        self,
        grade: str,
        problem_type: str,
        difficulty: str = "medium",
        count: int = 1
    ) -> List[Dict[str, Any]]:
        type_info = self.get_problem_type(problem_type)
        if not type_info:
            type_info = {"name": problem_type, "tip": ""}
        
        type_name = type_info.get("name", problem_type)
        type_tip = type_info.get("tip", "")
        
        difficulties = self.get_difficulties()
        diff_info = difficulties.get(difficulty, {})
        diff_suffix = diff_info.get("prompt_suffix", "")
        
        prompt = f"""{diff_suffix}

你是一位小学{grade}数学教师，请设计一道{type_name}的应用题。

要求：
1. 题目符合{grade}数学课程标准
2. 题目贴近学生日常生活（学校活动、家庭购物、运动比赛等）
3. 计算过程不超过两位数乘一位数或三位数除以一位数
4. 题目表述清晰，包含完整条件
5. 答案唯一且为整数，必须带单位（如：25个、10米、3小时）
6. 答案必须是具体数值+单位的形式
7. {type_tip}

请直接返回JSON数组，不要有其他文字：
[
    {{
        "question": "题目内容（完整的应用题）",
        "answer": "正确答案，必须带单位（如：25个）",
        "explanation": "解题步骤（最后必须明确写出：所以答案是 XX 个/米/...）"
    }}
]"""

        try:
            messages = [
                {"role": "system", "content": "你是一位专业的小学数学老师，擅长出题和讲解。题目要有趣味性。答案必须带单位。"},
                {"role": "user", "content": prompt}
            ]
            response = await self.client.post(
                f"{self.api_base}/chat/completions",
                json={
                    "model": settings.MODEL_NAME,
                    "messages": messages,
                    "temperature": 0.8
                }
            )
            response.raise_for_status()
            
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            
            json_start = content.find("[")
            json_end = content.rfind("]") + 1
            if json_start >= 0 and json_end > json_start:
                content = content[json_start:json_end]
            
            questions = json.loads(content)
            return questions
            
        except Exception as e:
            print(f"LLM Error: {e}")
            return []
    
    async def get_explanation(self, question: str, user_answer: str, correct_answer: str) -> str:
        prompt = f"""题目：{question}
学生答案：{user_answer}
正确答案：{correct_answer}

请以小学三年级学生能理解的语言，详细讲解这道题的解题步骤，帮助学生理解为什么正确答案是这样。"""

        try:
            response = await self.client.post(
                f"{self.api_base}/chat/completions",
                json={
                    "model": settings.MODEL_NAME,
                    "messages": [
                        {"role": "system", "content": "你是一位有耐心的小学数学老师，擅长用简单易懂的语言讲解题目。"},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.7
                }
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
            
        except Exception as e:
            print(f"LLM Error: {e}")
            return "抱歉，讲解生成失败，请稍后再试。"
    
    async def generate_similar_question(
        self,
        grade: str,
        wrong_question: str,
        wrong_answer: str,
        problem_type: str = "other"
    ) -> List[Dict[str, Any]]:
        type_info = self.get_problem_type(problem_type)
        type_name = type_info.get("name", "应用题") if type_info else "应用题"
        
        prompt = f"""原题：{wrong_question}
原题答案：{wrong_answer}

请根据上面的错题，设计一道【完全不同】但【考察相同知识点】的数学应用题。

要求：
1. 【重要】题目情境、人物、数据必须完全不同，不能只是简单改数字
2. 保持相同的解题思路和方法
3. 符合{grade}数学课程标准
4. 题目表述要自然，像一道全新的题目
5. 答案唯一且为整数，必须带单位（如：25个、10米、3小时）
6. 答案必须是具体数值+单位的形式
7. 题目要贴近学生日常生活（如：学校、家庭、超市、游乐场、运动等）

请直接返回JSON数组，不要有其他文字：
[
 {{
     "question": "题目内容（全新的应用题，情境和数字都要不同）",
     "answer": "正确答案，必须带单位（如：25个）",
     "explanation": "解题步骤（最后必须明确写出：所以答案是 XX 个/米/...）"
 }}
]"""

        try:
            messages = [
                {"role": "system", "content": f"你是一位富有创意的小学{grade}数学老师。你出的题目要有新意，同样的知识点要用完全不同的情境来呈现，让学生感觉是在做新题而不是改数字。答案必须带单位。"},
                {"role": "user", "content": prompt}
            ]
            response = await self.client.post(
                f"{self.api_base}/chat/completions",
                json={
                    "model": settings.MODEL_NAME,
                    "messages": messages,
                    "temperature": 0.7
                }
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            
            # 尝试提取JSON
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:-3]
            elif content.startswith("```"):
                content = content[3:-3]
            
            questions = json.loads(content)
            return questions if isinstance(questions, list) else [questions]
        except Exception as e:
            print(f"生成相似题目失败: {e}")
            return []
    
    async def pre_generate_similar_questions(
        self,
        grade: str,
        wrong_question: str,
        wrong_answer: str,
        problem_type: str = "other",
        count: int = 3
    ) -> List[Dict[str, Any]]:
        """预生成多道相似题目（用于添加到错题本时）"""
        type_info = self.get_problem_type(problem_type)
        type_name = type_info.get("name", "应用题") if type_info else "应用题"
        
        prompt = f"""原题：{wrong_question}
原题答案：{wrong_answer}

请根据上面的错题，一次性设计{count}道【完全不同】但【考察相同知识点】的数学应用题。

要求：
1. 【重要】每道题目的情境、人物、数据必须完全不同
2. 保持相同的解题思路和方法
3. 符合{grade}数学课程标准
4. 题目表述要自然，像真正的考试题
5. 答案唯一且为整数，必须带单位（如：25个、10米、3小时）
6. 答案必须是具体数值+单位的形式
7. 题目要贴近学生日常生活

请直接返回JSON数组，不要有其他文字：
[
 {{
     "question": "题目内容",
     "answer": "正确答案，必须带单位",
     "explanation": "解题步骤"
 }},
 ...
]"""

        try:
            messages = [
                {"role": "system", "content": f"你是一位富有创意的小学{grade}数学老师。你出的题目要有新意，同样的知识点要用完全不同的情境来呈现。答案必须带单位。一次生成{count}道不同的题目。"},
                {"role": "user", "content": prompt}
            ]
            response = await self.client.post(
                f"{self.api_base}/chat/completions",
                json={
                    "model": settings.MODEL_NAME,
                    "messages": messages,
                    "temperature": 0.8
                }
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:-3]
            elif content.startswith("```"):
                content = content[3:-3]
            
            questions = json.loads(content)
            if not isinstance(questions, list):
                questions = [questions]
            
            return questions[:count]
        except Exception as e:
            print(f"预生成相似题目失败: {e}")
            return []
    
    async def analyze_question_type(self, question: str) -> str:
        problem_types = self.get_problem_types()
        type_list = "\n".join([f"- {pt['id']}: {pt['name']} - {pt.get('description', '')}" for pt in problem_types])
        
        prompt = f"""请分析下面这道数学题属于哪种类型，从以下选项中选择最合适的一个：

{type_list}
- other: 其他类型

题目：{question}

请只返回类型ID，不要返回其他内容。如果无法判断属于哪种类型，返回 "other"。"""

        try:
            messages = [
                {"role": "system", "content": "你是一位专业的小学数学老师，擅长分析题目类型。"},
                {"role": "user", "content": prompt}
            ]
            response = await self.client.post(
                f"{self.api_base}/chat/completions",
                json={
                    "model": settings.MODEL_NAME,
                    "messages": messages,
                    "temperature": 0.3
                }
            )
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"].strip().lower()
            
            valid_types = [pt['id'] for pt in problem_types]
            if content in valid_types:
                return content
            return "other"
            
        except Exception as e:
            print(f"LLM Error: {e}")
            return "other"
    
    async def generate_answer_from_question(self, question: str) -> str:
        prompt = f"""请仔细阅读下面的数学题，给出正确答案。

题目：{question}

要求：
1. 只返回答案，不要解题过程
2. 答案要简洁明了
3. 如果有单位，请带上单位（如：25个、10米、3小时）
4. 如果是选择题，直接返回选项（如：A）

请直接返回答案："""

        try:
            messages = [
                {"role": "system", "content": "你是一位小学数学老师，负责给出题目的标准答案。"},
                {"role": "user", "content": prompt}
            ]
            response = await self.client.post(
                f"{self.api_base}/chat/completions",
                json={
                    "model": settings.MODEL_NAME,
                    "messages": messages,
                    "temperature": 0.3
                }
            )
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"].strip()
            return content if content else "无法生成答案"
            
        except Exception as e:
            print(f"LLM Error: {e}")
            return "无法生成答案"

llm_service = LLMService()
