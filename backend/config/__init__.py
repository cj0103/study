# 配置文件加载器
import json
import os
from typing import Dict, List, Any, Optional

CONFIG_DIR = os.path.dirname(__file__)

def load_json_config(filename: str) -> Dict[str, Any]:
    """加载 JSON 配置文件"""
    filepath = os.path.join(CONFIG_DIR, filename)
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f) or {}
        except Exception as e:
            print(f"加载配置文件 {filename} 失败: {e}")
    return {}

def get_config(filename: str, key: str = None) -> Any:
    """获取配置，可选指定 key"""
    config = load_json_config(filename)
    if key:
        return config.get(key, {})
    return config

def get_math_config() -> Dict[str, Any]:
    """获取数学配置"""
    config = load_json_config('math.json')
    return config if isinstance(config, dict) else {}

def get_common_config() -> Dict[str, Any]:
    """获取通用配置"""
    config = load_json_config('common.json')
    return config if isinstance(config, dict) else {}

def get_english_config() -> Dict[str, Any]:
    """获取英语配置"""
    config = load_json_config('english.json')
    return config if isinstance(config, dict) else {}

def get_english_vocabulary() -> Dict[str, Any]:
    """获取英语单词表"""
    config = load_json_config('english_vocabulary.json')
    return config if isinstance(config, dict) else {}

def get_problem_types(subject: str = 'math', grade: str = None) -> List[Dict[str, Any]]:
    """获取问题类型列表"""
    if subject == 'math':
        config = get_math_config()
        types = config.get('problem_types', [])
        if grade:
            types = [t for t in types if t.get('grade', '') == grade]
        return types
    elif subject == 'english':
        config = get_english_config()
        types = config.get('problem_types', [])
        if grade:
            types = [t for t in types if t.get('grade', '') == grade]
        return types
    return []

def get_difficulties() -> Dict[str, Any]:
    """获取难度配置"""
    config = get_common_config()
    return config.get('difficulties', {}) if isinstance(config, dict) else {}

def get_problem_type_by_id(subject: str, type_id: str) -> Optional[Dict[str, Any]]:
    """根据 ID 获取问题类型"""
    types = get_problem_types(subject)
    for t in types:
        if t.get('id') == type_id:
            return t
    return None

def get_english_modules() -> List[Dict[str, Any]]:
    """获取英语模块列表"""
    config = get_english_config()
    return config.get('modules', [])

def get_english_words_by_unit(grade: str, module: str) -> List[Dict[str, Any]]:
    """根据年级和模块获取单词列表"""
    vocabulary = get_english_vocabulary()
    grade_data = vocabulary.get(grade, [])
    
    if isinstance(grade_data, list):
        return [w for w in grade_data if module in (w.get('unit', '') or '')]
    
    if isinstance(grade_data, dict):
        return grade_data.get(module, [])
    
    return []

def get_english_words_for_review(grade: str, module: str = None, count: int = 10) -> List[Dict[str, Any]]:
    """获取需要复习的单词（按模块或全部）"""
    vocabulary = get_english_vocabulary()
    grade_data = vocabulary.get(grade, [])
    
    if isinstance(grade_data, list):
        words = grade_data
    elif isinstance(grade_data, dict):
        if module:
            words = grade_data.get(module, [])
        else:
            all_words = []
            for module_words in grade_data.values():
                if isinstance(module_words, list):
                    all_words.extend(module_words)
            words = all_words
    else:
        return []
    
    import random
    return random.sample(words, min(count, len(words))) if count > 0 else words
