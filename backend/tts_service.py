import asyncio
import edge_tts
import os
import hashlib
import threading
from typing import Optional

class TTSService:
    def __init__(self):
        self.output_dir = "static/audio"
        self.pre_recorded_dir = "static/audio/pre_recorded"
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.pre_recorded_dir, exist_ok=True)
        self._loop = None
        self._loop_lock = threading.Lock()
    
    def _get_voice(self, language: str = "zh-CN") -> str:
        """根据语言选择语音"""
        voices = {
            "zh-CN": "zh-CN-XiaoxiaoNeural",
            "en-US": "en-US-GuyNeural",
            "en-GB": "en-GB-SoniaNeural",
        }
        return voices.get(language, voices["zh-CN"])
    
    def _get_event_loop(self):
        """获取或创建事件循环"""
        with self._loop_lock:
            try:
                loop = asyncio.get_event_loop()
                if loop.is_closed():
                    raise RuntimeError("Event loop is closed")
                return loop
            except RuntimeError:
                new_loop = asyncio.new_event_loop()
                asyncio.set_event_loop(new_loop)
                return new_loop
    
    def get_pre_recorded_audio(self, text: str, language: str = "en-US") -> Optional[str]:
        """获取预录制音频（用于英语单词）"""
        if language != "en-US":
            return None
        
        text_lower = text.strip().lower()
        
        pre_recorded_file = os.path.join(self.pre_recorded_dir, f"{text_lower}.mp3")
        if os.path.exists(pre_recorded_file):
            return f"/static/audio/pre_recorded/{text_lower}.mp3"
        
        text_hash = hashlib.md5(text_lower.encode()).hexdigest()[:8]
        pre_recorded_hash = os.path.join(self.pre_recorded_dir, f"{text_hash}.mp3")
        if os.path.exists(pre_recorded_hash):
            return f"/static/audio/pre_recorded/{text_hash}.mp3"
        
        return None
    
    async def text_to_speech_async(self, text: str, output_filename: str, language: str = "zh-CN") -> Optional[str]:
        try:
            output_path = os.path.join(self.output_dir, output_filename)
            
            if os.path.exists(output_path):
                return f"/static/audio/{output_filename}"
            
            voice = self._get_voice(language)
            communicate = edge_tts.Communicate(text, voice)
            
            await communicate.save(output_path)
            
            return f"/static/audio/{output_filename}"
            
        except Exception as e:
            print(f"TTS Error: {e}")
            return None
    
    def generate_audio_sync(self, text: str, language: str = "zh-CN") -> Optional[str]:
        """同步生成音频，优先使用预录制音频"""
        if not text:
            return None
        
        pre_recorded = self.get_pre_recorded_audio(text, language)
        if pre_recorded:
            return pre_recorded
        
        text_hash = hashlib.md5(f"{language}_{text}".encode()).hexdigest()[:16]
        filename = f"tts_{text_hash}.mp3"
        output_path = os.path.join(self.output_dir, filename)
        
        if os.path.exists(output_path):
            return f"/static/audio/{filename}"
        
        loop = self._get_event_loop()
        try:
            result = loop.run_until_complete(
                self.text_to_speech_async(text, filename, language)
            )
            return result
        except Exception as e:
            print(f"TTS sync error: {e}")
            return None

tts_service = TTSService()
