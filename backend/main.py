from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from pydantic import BaseModel
from typing import List, Optional
import uuid
import json
import socket
import random
import os

from models import GenerateResponse, Question, AnswerSubmit, AnswerResult
from llm_service import llm_service
from tts_service import tts_service
from wrong_book_service import wrong_book_service, classify_question
from services.wrong_book_db_service import DatabaseService as WrongBookDBService
from config.settings import settings
from config import get_math_config, load_json_config
import re

CONFIG_DIR = "config"
MATH_CONFIG_FILE = os.path.join(CONFIG_DIR, "math.json")
COMMON_CONFIG_FILE = os.path.join(CONFIG_DIR, "common.json")

def save_config_to_file(config):
    """保存配置到 math.json"""
    try:
        # 移除 difficulties，因为它们在 common.json 中
        save_config = {k: v for k, v in config.items() if k != 'difficulties'}
        with open(MATH_CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(save_config, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"保存配置失败: {e}")
        return False

def get_default_config():
    """返回默认配置"""
    return {
        "problem_types": [],
        "difficulties": {
            "easy": {"name": "简单", "prompt_suffix": "直接套用公式，一步计算即可得出答案。"},
            "medium": {"name": "中等", "prompt_suffix": "需要两步或以上的计算才能得出答案。"},
            "hard": {"name": "困难", "prompt_suffix": "需要逆向思考或较复杂的推理才能解答。"}
        }
    }

questions_db = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app = FastAPI(title="小学学习助手", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def root():
    return {"message": "小学学习助手 API"}

@app.get("/api/server-ip")
async def get_server_ip():
    try:
        hostname = socket.gethostname()
        ip = socket.gethostbyname(hostname)
        return {"ip": ip}
    except Exception:
        return {"ip": "localhost"}

@app.get("/api/problem-types")
async def get_problem_types(grade: Optional[str] = None):
    """获取问题类型列表，支持按年级筛选"""
    return {
        "problem_types": llm_service.get_problem_types(grade) if grade else llm_service.get_problem_types(),
        "difficulties": llm_service.get_difficulties()
    }

class ProblemTypeCreate(BaseModel):
    id: str
    name: str
    description: str = ""
    tip: str = ""
    grade: str = "三年级上"

@app.post("/api/problem-types")
async def create_problem_type(data: ProblemTypeCreate):
    """添加问题类型"""
    from config import load_json_config
    config = load_json_config('math.json')
    if not config or not isinstance(config, dict):
        config = {"problem_types": []}
    
    # 检查是否已存在
    for pt in config.get("problem_types", []):
        if pt["id"] == data.id:
            raise HTTPException(status_code=400, detail="问题类型ID已存在")
    
    new_type = {
        "id": data.id,
        "name": data.name,
        "description": data.description,
        "tip": data.tip,
        "grade": data.grade
    }
    
    if "problem_types" not in config:
        config["problem_types"] = []
    config["problem_types"].append(new_type)
    
    if save_config_to_file(config):
        llm_service.reload_config()
        return {"success": True, "problem_type": new_type}
    raise HTTPException(status_code=500, detail="保存配置失败")

@app.put("/api/problem-types/{type_id}")
async def update_problem_type(type_id: str, data: ProblemTypeCreate):
    """更新问题类型"""
    from config import load_json_config
    config = load_json_config('math.json')
    if not config or not isinstance(config, dict):
        raise HTTPException(status_code=404, detail="配置文件不存在")
    
    found = False
    for i, pt in enumerate(config.get("problem_types", [])):
        if pt["id"] == type_id:
            config["problem_types"][i] = {
                "id": data.id,
                "name": data.name,
                "description": data.description,
                "tip": data.tip,
                "grade": data.grade
            }
            found = True
            break
    
    if not found:
        raise HTTPException(status_code=404, detail="问题类型不存在")
    
    if save_config_to_file(config):
        llm_service.reload_config()
        return {"success": True, "message": "更新成功"}
    raise HTTPException(status_code=500, detail="保存配置失败")

@app.delete("/api/problem-types/{type_id}")
async def delete_problem_type(type_id: str):
    """删除问题类型"""
    from config import load_json_config
    config = load_json_config('math.json')
    if not config or not isinstance(config, dict):
        raise HTTPException(status_code=404, detail="配置文件不存在")
    
    original_len = len(config.get("problem_types", []))
    config["problem_types"] = [pt for pt in config.get("problem_types", []) if pt["id"] != type_id]
    
    if len(config["problem_types"]) == original_len:
        raise HTTPException(status_code=404, detail="问题类型不存在")
    
    if save_config_to_file(config):
        llm_service.reload_config()
        return {"success": True, "message": "删除成功"}
    raise HTTPException(status_code=500, detail="保存配置失败")

@app.get("/api/config")
async def get_config():
    """获取完整配置"""
    from config import load_json_config
    config = load_json_config('math.json')
    if not config or not isinstance(config, dict):
        config = {"problem_types": []}
    # 合并难度配置
    common = load_json_config('common.json')
    if common and isinstance(common, dict):
        config['difficulties'] = common.get('difficulties', {})
    return config

@app.post("/api/config")
async def save_config_api(config: dict):
    """保存配置"""
    if save_config_to_file(config):
        llm_service.reload_config()
        return {"success": True, "message": "配置已保存"}
    raise HTTPException(status_code=500, detail="保存配置失败")

@app.post("/api/config/reset")
async def reset_config():
    """重置为默认配置"""
    default_config = get_default_config()
    if save_config_to_file(default_config):
        llm_service.reload_config()
        return {"success": True, "message": "已重置为默认配置"}
    raise HTTPException(status_code=500, detail="重置配置失败")

# ==================== 英语学习 API ====================

@app.get("/api/english/modules")
async def get_english_modules(grade: str):
    """获取英语模块列表"""
    from config import get_english_modules
    modules = get_english_modules()
    return {"modules": modules}

@app.get("/api/english/vocabulary")
async def get_english_vocabulary(grade: str, module: str = None):
    """获取英语单词列表"""
    from config import get_english_words_by_unit
    if module:
        words = get_english_words_by_unit(grade, module)
        return {"words": words, "count": len(words)}
    return {"words": [], "count": 0}

@app.post("/api/english/dictation")
async def generate_dictation(data: dict):
    """生成听写题目"""
    from services.english_service import english_service
    import uuid
    
    grade = data.get('grade', '三年级上')
    module = data.get('module', 'M1U1')
    count = data.get('count', 5)
    
    words = english_service.generate_dictation(grade, module, count)
    
    if not words:
        return {
            "questions": [],
            "count": 0,
            "module": module,
            "message": "该单元没有找到单词"
        }
    
    questions = []
    for word in words:
        question = {
            "id": str(uuid.uuid4()),
            "word": word.get('word', ''),
            "phonetic": word.get('phonetic', ''),
            "meaning": word.get('meaning', ''),
            "example": word.get('example', ''),
            "unit": word.get('unit', ''),
            "audio_url": None
        }
        questions.append(question)
    
    return {
        "questions": questions,
        "count": len(questions),
        "module": module
    }

@app.post("/api/english/audio")
async def generate_audio(data: dict):
    """生成单词音频"""
    from tts_service import tts_service
    
    word = data.get('word', '')
    if not word:
        return {"audio_url": None}
    
    try:
        audio_url = tts_service.generate_audio_sync(word, "en-US")
        return {"audio_url": audio_url}
    except Exception as e:
        print(f"Audio generation error: {e}")
        return {"audio_url": None}

@app.post("/api/english/check-dictation")
async def check_dictation(data: dict):
    """检查听写答案"""
    from services.english_service import english_service
    
    user_answer = data.get('user_answer', '')
    correct_answer = data.get('correct_answer', '')
    
    result = english_service.check_dictation_answer(user_answer, correct_answer)
    return result

@app.post("/api/english/listening")
async def get_listening_questions(data: dict):
    """获取听力理解题目"""
    from services.english_service import english_service
    
    grade = data.get('grade', '三年级上册')
    count = data.get('count', 5)
    
    items = english_service.get_listening_items(grade, count)
    
    return {
        "questions": items,
        "count": len(items),
        "grade": grade
    }

@app.post("/api/english/check-listening")
async def check_listening_answer(data: dict):
    """检查听力理解答案"""
    from services.english_service import english_service
    
    item_id = data.get('item_id', '')
    question_index = data.get('question_index', 0)
    user_answer = data.get('user_answer', '')
    
    result = english_service.check_listening_answer(item_id, question_index, user_answer)
    return result

@app.post("/api/english/choice")
async def get_choice_questions(data: dict):
    """获取选择题题目"""
    from services.english_service import english_service
    
    grade = data.get('grade', '三年级上册')
    count = data.get('count', 10)
    question_type = data.get('type', None)
    
    questions = english_service.get_choice_questions(grade, count, question_type)
    
    return {
        "questions": questions,
        "count": len(questions),
        "grade": grade
    }

@app.post("/api/english/check-choice")
async def check_choice_answer(data: dict):
    """检查选择题答案"""
    from services.english_service import english_service
    
    question_id = data.get('question_id', '')
    user_answer = data.get('user_answer', '')
    
    result = english_service.check_choice_answer(question_id, user_answer)
    return result

@app.post("/api/english/record-result")
async def record_dictation_result(data: dict):
    """记录听写结果"""
    from services.english_learning_db_service import english_learning_db_service
    
    word = data.get('word', '')
    module = data.get('module', '')
    grade = data.get('grade', '三年级上')
    is_correct = data.get('is_correct', False)
    
    if not word or not module:
        raise HTTPException(status_code=400, detail="缺少必要参数")
    
    record_id = english_learning_db_service.record_dictation_result(
        word=word,
        module=module,
        grade=grade,
        is_correct=is_correct
    )
    
    return {"success": True, "record_id": record_id}

@app.get("/api/english/progress")
async def get_module_progress(grade: str, module: str):
    """获取指定模块的学习进度"""
    from services.english_learning_db_service import english_learning_db_service
    
    progress = english_learning_db_service.get_module_progress(grade, module)
    return progress

@app.get("/api/english/progress/all")
async def get_all_modules_progress(grade: str):
    """获取所有模块的学习进度"""
    from services.english_learning_db_service import english_learning_db_service
    
    progress = english_learning_db_service.get_all_modules_progress(grade)
    return {"modules": progress}

@app.get("/api/english/stats")
async def get_overall_stats(grade: str):
    """获取整体学习统计"""
    from services.english_learning_db_service import english_learning_db_service
    
    stats = english_learning_db_service.get_overall_stats(grade)
    return stats

@app.get("/api/english/weak-words")
async def get_weak_words(grade: str, module: str = None, threshold: float = 60.0):
    """获取薄弱单词（正确率低于阈值）"""
    from services.english_learning_db_service import english_learning_db_service
    
    words = english_learning_db_service.get_weak_words(grade, module, threshold)
    return {"weak_words": words}

@app.post("/api/english/progress/reset")
async def reset_module_progress(data: dict):
    """重置模块学习进度"""
    from services.english_learning_db_service import english_learning_db_service
    
    grade = data.get('grade', '三年级上')
    module = data.get('module', '')
    
    if not module:
        raise HTTPException(status_code=400, detail="缺少模块参数")
    
    success = english_learning_db_service.reset_module_progress(grade, module)
    if success:
        return {"success": True, "message": f"已重置 {module} 模块的学习进度"}
    return {"success": False, "message": "重置失败"}

# ==================== 错题本 API ====================

class WrongQuestionAdd(BaseModel):
    question: str
    answer: Optional[str] = ""
    grade: str = ""
    type: str = ""
    use_ai_analyze: bool = False

@app.get("/api/wrong-questions")
async def get_wrong_questions(type_id: Optional[str] = None, grade: Optional[str] = None):
    """获取错题本，支持按类型和年级筛选"""
    if type_id and grade:
        return {
            "questions": wrong_book_service.get_by_type_and_grade(type_id, grade),
            "types": wrong_book_service.get_types()
        }
    elif type_id:
        return {
            "questions": wrong_book_service.get_by_type(type_id),
            "types": wrong_book_service.get_types()
        }
    elif grade:
        return {
            "questions": wrong_book_service.get_by_grade(grade),
            "types": wrong_book_service.get_types(grade)
        }
    return {
        "questions": wrong_book_service.get_all(),
        "types": wrong_book_service.get_types()
    }

@app.post("/api/wrong-questions")
async def add_wrong_question(data: WrongQuestionAdd):
    """添加错题（支持手动分类或AI分析，自动生成答案，同时预生成相似题目）"""
    try:
        if data.use_ai_analyze:
            q_type = await llm_service.analyze_question_type(data.question)
        elif data.type:
            q_type = data.type
        else:
            q_type = classify_question(data.question, data.answer or "")
        
        final_answer = data.answer
        if not final_answer:
            final_answer = await llm_service.generate_answer_from_question(data.question)
        
        new_q = wrong_book_service.add(
            question=data.question,
            answer=final_answer,
            grade=data.grade,
            type=q_type
        )
        
        pre_generate_count = 3
        pre_generated = await llm_service.pre_generate_similar_questions(
            grade=data.grade,
            wrong_question=data.question,
            wrong_answer=final_answer,
            problem_type=q_type,
            count=pre_generate_count
        )
        
        if pre_generated:
            wrong_book_service.save_pre_generated_questions(new_q["id"], pre_generated)
        
        return {
            "success": True, 
            "question": new_q,
            "pre_generated_count": len(pre_generated)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/wrong-questions/{question_id}")
async def delete_wrong_question(question_id: str):
    """删除错题"""
    if wrong_book_service.delete(question_id):
        return {"success": True, "message": "删除成功"}
    raise HTTPException(status_code=404, detail="错题不存在")

class WrongQuestionUpdate(BaseModel):
    question: Optional[str] = None
    answer: Optional[str] = None
    active: Optional[bool] = None

@app.put("/api/wrong-questions/{question_id}")
async def update_wrong_question(question_id: str, data: WrongQuestionUpdate):
    """更新错题"""
    updated = wrong_book_service.update(
        question_id,
        question=data.question,
        answer=data.answer,
        active=data.active
    )
    if updated:
        return {"success": True, "question": updated}
    raise HTTPException(status_code=404, detail="错题不存在")

@app.get("/api/wrong-questions/types")
async def get_wrong_question_types():
    """获取错题分类统计"""
    return {"types": wrong_book_service.get_types()}

@app.post("/api/generate-from-wrong")
async def generate_from_wrong(grade: str = "三年级上", count: int = 5, type_id: Optional[str] = None):
    """根据错题生成相似题目，可按类型筛选（优先使用预生成题目）"""
    try:
        db_service = WrongBookDBService()
        
        pre_generated = db_service.get_all_pre_generated_questions(
            count=count,
            type_id=type_id,
            grade=grade
        )
        
        if pre_generated:
            questions = []
            for q_data in pre_generated:
                q_id = str(uuid.uuid4())
                question = Question(
                    id=q_id,
                    question_type="应用题",
                    question=q_data["question"],
                    options=None,
                    answer=q_data["answer"],
                    explanation=q_data.get("explanation", ""),
                    difficulty="wrong_review",
                    source_wrong_id=q_data.get("source_wrong_id"),
                    source_wrong_type=q_data.get("source_wrong_type")
                )
                questions.append(question)
                questions_db[q_id] = question
            
            return GenerateResponse(
                questions=questions,
                source="pre_generated",
                message=f"已使用预生成题库（{len(questions)}道）"
            )
        
        wrong_questions = wrong_book_service.get_for_review(count=count, type_id=type_id, grade=grade)
        
        if not wrong_questions:
            return GenerateResponse(questions=[])
        
        all_questions = []
        
        for wq in wrong_questions:
            similar_questions = await llm_service.generate_similar_question(
                grade=grade,
                wrong_question=wq["question"],
                wrong_answer=wq["answer"],
                problem_type=wq.get("type", "other")
            )
            
            for q_data in similar_questions:
                q_id = str(uuid.uuid4())
                
                question = Question(
                    id=q_id,
                    question_type="应用题",
                    question=q_data["question"],
                    options=None,
                    answer=q_data["answer"],
                    explanation=q_data["explanation"],
                    difficulty="wrong_review",
                    source_wrong_id=wq.get("id")
                )
                all_questions.append(question)
                questions_db[q_id] = question
        
        import random
        random.shuffle(all_questions)
        
        return GenerateResponse(questions=all_questions)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class GenerateByTypeRequest(BaseModel):
    grade: str
    problem_type: str
    difficulty: str = "medium"
    count: int = 1

@app.post("/api/generate-by-type", response_model=GenerateResponse)
async def generate_by_type(req: GenerateByTypeRequest):
    try:
        questions_data = await llm_service.generate_by_problem_type(
            grade=req.grade,
            problem_type=req.problem_type,
            difficulty=req.difficulty,
            count=req.count
        )
        
        questions = []
        for q_data in questions_data:
            q_id = str(uuid.uuid4())
            
            question = Question(
                id=q_id,
                question_type="应用题",
                question=q_data["question"],
                options=None,
                answer=q_data["answer"],
                explanation=q_data["explanation"],
                difficulty=req.difficulty
            )
            questions.append(question)
            questions_db[q_id] = question
        
        return GenerateResponse(questions=questions)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/generate-mixed")
async def generate_mixed(
    grade: str, 
    problem_type: str = Query(default=None, description="问题类型，可不传"),
    count: int = 3
):
    try:
        difficulties = ["easy", "medium", "hard"]
        all_questions = []
        
        if not problem_type:
            all_types = llm_service.get_problem_types(grade)
            if all_types:
                problem_type = all_types[0]["id"]
            else:
                return GenerateResponse(questions=[])
        
        for diff in difficulties[:count]:
            questions_data = await llm_service.generate_by_problem_type(
                grade=grade,
                problem_type=problem_type or "other",
                difficulty=diff,
                count=1
            )
            
            for q_data in questions_data:
                q_id = str(uuid.uuid4())
                
                question = Question(
                    id=q_id,
                    question_type="应用题",
                    question=q_data["question"],
                    options=None,
                    answer=q_data["answer"],
                    explanation=q_data["explanation"],
                    difficulty=diff
                )
                all_questions.append(question)
                questions_db[q_id] = question
        
        random.shuffle(all_questions)
        
        return GenerateResponse(questions=all_questions)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def extract_numeric_with_unit(text):
    patterns = [
        r'^(\d+(?:\.\d+)?)\s*([个件条块厘米分米米千克克元角分])?$',
        r'^(\d+(?:\.\d+)?)\s*([^\d\s].*)?$',
    ]
    for pattern in patterns:
        match = re.match(pattern, text.strip())
        if match:
            return match.group(1), match.group(2) or ''
    return None, None

@app.post("/api/submit-answer", response_model=AnswerResult)
async def submit_answer(req: AnswerSubmit):
    question = questions_db.get(req.question_id)
    if not question:
        raise HTTPException(status_code=404, detail="题目不存在")
    
    user_answer = req.user_answer.strip()
    correct_answer = question.answer.strip()
    
    user_num, user_unit = extract_numeric_with_unit(user_answer)
    correct_num, correct_unit = extract_numeric_with_unit(correct_answer)
    
    is_correct = False
    unit_warning = None
    
    if user_num and correct_num:
        try:
            is_correct = abs(float(user_num) - float(correct_num)) < 0.01
            if is_correct:
                if user_unit and correct_unit:
                    if user_unit != correct_unit:
                        is_correct = False
                elif not user_unit and correct_unit:
                    is_correct = True
                    unit_warning = "考试时候不要忘记填写单位哦！"
        except:
            is_correct = user_answer.lower() == correct_answer.lower()
    else:
        is_correct = user_answer.lower() == correct_answer.lower()
    
    if is_correct:
        if unit_warning:
            explanation = f"回答正确！{unit_warning}"
        else:
            explanation = "回答正确！"
        audio_url = None
    else:
        explanation = question.explanation
        source_wrong_id = getattr(question, 'source_wrong_id', None)
        if source_wrong_id:
            wrong_book_service.record_result(source_wrong_id, is_correct)
        
        audio_filename = f"{req.question_id}.mp3"
        audio_url = await tts_service.text_to_speech(explanation, audio_filename)
    
    return AnswerResult(
        is_correct=is_correct,
        correct_answer=correct_answer,
        explanation=explanation,
        audio_url=audio_url,
        unit_warning=unit_warning
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
