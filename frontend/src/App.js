import React, { useState, useEffect, useCallback, useRef } from 'react';
import './App.css';

function App() {
  const [step, setStep] = useState('subject');
  const [subject, setSubject] = useState('数学');
  const [grade, setGrade] = useState('三年级上');
  const [backendUrl] = useState(() => {
    const hostname = window.location.hostname;
    // 检测是否是局域网IP访问
    const isLocalhost = hostname === 'localhost' || hostname === '127.0.0.1';
    const isLanIp = hostname.startsWith('192.168.') || 
                   hostname.startsWith('10.') || 
                   hostname.startsWith('172.') ||
                   hostname.startsWith('169.254.');
    
    if (isLocalhost) {
      return 'http://localhost:8000';
    } else if (isLanIp) {
      // 局域网访问时，假设后端在同一台机器的不同端口
      return `http://${hostname}:8000`;
    } else {
      return '';
    }
  });
  const [serverIP, setServerIP] = useState('');
  const [configData, setConfigData] = useState({ problem_types: [], difficulties: {} });
  const [savingConfig, setSavingConfig] = useState(false);
  const [wrongBook, setWrongBook] = useState([]);
  const [wrongBookTypes, setWrongBookTypes] = useState([]);
  const [wrongBookLoading, setWrongBookLoading] = useState(false);
  const [newWrongQuestion, setNewWrongQuestion] = useState({ question: '', answer: '', grade: '', type: '', use_ai_analyze: false });
  const [selectedWrongType, setSelectedWrongType] = useState(null);
  const [editingWrongQuestion, setEditingWrongQuestion] = useState(null);
  const [newProblemType, setNewProblemType] = useState({ id: '', name: '', description: '', tip: '', grade: '' });
  const [message, setMessage] = useState('');
  const [problemTypes, setProblemTypes] = useState([]);
  const [selectedProblemType, setSelectedProblemType] = useState('');
  const [difficultyMode, setDifficultyMode] = useState('mixed');
  const [apiReady, setApiReady] = useState(false);
  const [editingType, setEditingType] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [userAnswer, setUserAnswer] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [englishModules, setEnglishModules] = useState([]);
  const [selectedModule, setSelectedModule] = useState('');
  const [vocabulary, setVocabulary] = useState([]);
  const [dictationQuestions, setDictationQuestions] = useState([]);
  const [dictationIndex, setDictationIndex] = useState(0);
  const [dictationAnswer, setDictationAnswer] = useState('');
  const [dictationResult, setDictationResult] = useState(null);
  const [dictationLoading, setDictationLoading] = useState(false);
  const [flashcardIndex, setFlashcardIndex] = useState(0);
  const [flashcardShowAnswer, setFlashcardShowAnswer] = useState(false);
  const [englishProgress, setEnglishProgress] = useState([]);
  const [overallStats, setOverallStats] = useState(null);
  const [learningProgressLoading, setLearningProgressLoading] = useState(false);
  const [showProgress, setShowProgress] = useState(false);
  
  // 听力理解状态
  const [listeningQuestions, setListeningQuestions] = useState([]);
  const [listeningIndex, setListeningIndex] = useState(0);
  const [listeningCurrentQuestion, setListeningCurrentQuestion] = useState(0);
  const [listeningAnswer, setListeningAnswer] = useState('');
  const [listeningResult, setListeningResult] = useState(null);
  const [listeningLoading, setListeningLoading] = useState(false);
  
  // 选择题状态
  const [choiceQuestions, setChoiceQuestions] = useState([]);
  const [choiceIndex, setChoiceIndex] = useState(0);
  const [choiceAnswer, setChoiceAnswer] = useState('');
  const [choiceResult, setChoiceResult] = useState(null);
  const [choiceLoading, setChoiceLoading] = useState(false);
  const [choiceType, setChoiceType] = useState('');
  
  // 口语练习状态
  const [speakingQuestions, setSpeakingQuestions] = useState([]);
  const [speakingIndex, setSpeakingIndex] = useState(0);
  const [speakingLoading, setSpeakingLoading] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [recordedText, setRecordedText] = useState('');
  const [speechResult, setSpeechResult] = useState(null);
  const [recognition, setRecognition] = useState(null);
  const [speechSupported, setSpeechSupported] = useState(false);
  const [debugInfo, setDebugInfo] = useState('');
  
  // 使用ref来跟踪录音状态（更可靠）
  const isRecordingRef = useRef(false);
  const recognitionStartedRef = useRef(false);

  const apiUrl = useCallback((path) => {
    if (!path.startsWith('/')) path = '/' + path;
    if (backendUrl) {
      return backendUrl + path;
    }
    return path.startsWith('/api') ? path : '/api' + path;
  }, [backendUrl]);

  const showMessage = useCallback((msg) => {
    setMessage(msg);
    setTimeout(() => setMessage(''), 3000);
  }, []);

  const checkApiAndLoadData = useCallback(async () => {
    try {
      const url = backendUrl 
        ? `${backendUrl}/api/problem-types?grade=${encodeURIComponent(grade)}`
        : `/api/problem-types?grade=${encodeURIComponent(grade)}`;
      const response = await fetch(url);
      if (response.ok) {
        const data = await response.json();
        setProblemTypes(data.problem_types || []);
        setApiReady(true);
      } else {
        showMessage('连接后端失败，请检查服务是否启动');
      }
    } catch (error) {
      console.error('API错误:', error);
      showMessage('连接后端失败，请检查服务是否启动');
    }
  }, [backendUrl, grade, showMessage]);

  const fetchServerIP = useCallback(async () => {
    if (!backendUrl) return;
    try {
      const response = await fetch(apiUrl('/api/server-ip'));
      if (response.ok) {
        const data = await response.json();
        setServerIP(data.ip || '');
      }
    } catch (e) {
      console.log('获取服务器IP失败');
    }
  }, [backendUrl, apiUrl]);

  const loadConfig = useCallback(async () => {
    try {
      const response = await fetch(apiUrl('/api/config'));
      if (response.ok) {
        const data = await response.json();
        setConfigData(data);
      }
    } catch (e) {
      console.log('加载配置失败');
    }
  }, [apiUrl]);

  const loadWrongBook = useCallback(async () => {
    try {
      const url = selectedWrongType 
        ? apiUrl(`/api/wrong-questions?type_id=${selectedWrongType}&grade=${encodeURIComponent(grade)}`)
        : apiUrl(`/api/wrong-questions?grade=${encodeURIComponent(grade)}`);
      const response = await fetch(url);
      if (response.ok) {
        const data = await response.json();
        setWrongBook(data.questions || []);
        setWrongBookTypes(data.types || []);
      }
    } catch (e) {
      console.log('加载错题本失败');
    }
  }, [backendUrl, apiUrl, selectedWrongType, grade]);

  useEffect(() => {
    if (step === 'math' || step === 'home') {
      checkApiAndLoadData();
      fetchServerIP();
    }
    if (step === 'config') {
      loadConfig();
    }
    if (step === 'wrongbook') {
      loadWrongBook();
    }
    if (step === 'english_home') {
      loadEnglishModules();
    }
  }, [step, grade, backendUrl, checkApiAndLoadData, fetchServerIP, loadConfig, loadWrongBook]);

  const handleSubjectSelect = (selectedSubject) => {
    setSubject(selectedSubject);
    if (selectedSubject === '数学') {
      setStep('home');
    } else if (selectedSubject === '英语') {
      setStep('english_home');
    } else {
      showMessage(`${selectedSubject}功能开发中，敬请期待！`);
    }
  };

  const handleGenerateByType = async () => {
    if (!selectedProblemType) {
      showMessage('请选择问题类型');
      return;
    }
    setLoading(true);
    try {
      let url;
      
      if (difficultyMode === 'mixed') {
        url = `${backendUrl}/api/generate-mixed?grade=${grade}&problem_type=${selectedProblemType}&count=3`;
      } else {
        url = `${backendUrl}/api/generate-by-type`;
      }
      
      const response = difficultyMode === 'mixed' 
        ? await fetch(url)
        : await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              grade: grade,
              problem_type: selectedProblemType,
              difficulty: difficultyMode,
              count: 3
            })
          });
      
      if (!response.ok) {
        throw new Error('请求失败');
      }
      
      const data = await response.json();
      
      if (data.questions && data.questions.length > 0) {
        setQuestions(data.questions);
        setCurrentQuestionIndex(0);
        setUserAnswer('');
        setResult(null);
        setStep('quiz');
      } else {
        showMessage('出题失败，未返回题目');
      }
    } catch (error) {
      console.error('出题错误:', error);
      showMessage('出题失败: ' + error.message);
    }
    setLoading(false);
  };

  const handleGenerateMixed = async () => {
    setLoading(true);
    try {
      const response = await fetch(apiUrl(`/api/generate-mixed?grade=${grade}&count=3`));
      
      if (!response.ok) {
        throw new Error('请求失败');
      }
      
      const data = await response.json();
      
      if (data.questions && data.questions.length > 0) {
        setQuestions(data.questions);
        setCurrentQuestionIndex(0);
        setUserAnswer('');
        setResult(null);
        setStep('quiz');
      } else {
        showMessage('出题失败，未返回题目');
      }
    } catch (error) {
      console.error('出题错误:', error);
      showMessage('出题失败: ' + error.message);
    }
    setLoading(false);
  };

  const addWrongQuestion = async () => {
    if (!newWrongQuestion.question.trim()) {
      showMessage('请填写题目内容');
      return;
    }
    
    if (!newWrongQuestion.type && !newWrongQuestion.use_ai_analyze) {
      showMessage('请选择题目类型或启用AI自动分析');
      return;
    }
    
    setWrongBookLoading(true);
    try {
      const response = await fetch(apiUrl('/api/wrong-questions'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newWrongQuestion)
      });
      
      if (response.ok) {
        const answerMsg = newWrongQuestion.answer.trim() ? '错题添加成功' : '错题添加成功，答案已自动生成';
        showMessage(answerMsg);
        setNewWrongQuestion({ question: '', answer: '', grade: '', type: '', use_ai_analyze: false });
        loadWrongBook();
      } else {
        showMessage('添加失败');
      }
    } catch (error) {
      showMessage('添加失败: ' + error.message);
    }
    setWrongBookLoading(false);
  };

  const deleteWrongQuestion = async (id) => {
    if (!window.confirm('确定要删除这道错题吗？')) {
      return;
    }
    
    try {
      const response = await fetch(apiUrl(`/api/wrong-questions/${id}`), {
        method: 'DELETE'
      });
      
      if (response.ok) {
        showMessage('删除成功');
        loadWrongBook();
      } else {
        showMessage('删除失败');
      }
    } catch (error) {
      showMessage('删除失败: ' + error.message);
    }
  };

  const updateWrongQuestion = async () => {
    if (!editingWrongQuestion) return;
    
    if (!editingWrongQuestion.question.trim()) {
      showMessage('请填写题目内容');
      return;
    }
    
    try {
      const response = await fetch(apiUrl(`/api/wrong-questions/${editingWrongQuestion.id}`), {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(editingWrongQuestion)
      });
      
      if (response.ok) {
        showMessage('修改成功');
        setEditingWrongQuestion(null);
        loadWrongBook();
      } else {
        showMessage('修改失败');
      }
    } catch (error) {
      showMessage('修改失败: ' + error.message);
    }
  };

  const handleGenerateFromWrong = async () => {
    if (wrongBook.length === 0) {
      showMessage('错题本中没有题目，请先添加错题');
      return;
    }
    
    setLoading(true);
    try {
      const url = selectedWrongType 
        ? apiUrl(`/api/generate-from-wrong?grade=${grade}&count=5&type_id=${selectedWrongType}`)
        : apiUrl(`/api/generate-from-wrong?grade=${grade}&count=5`);
      
      const response = await fetch(url, { method: 'POST' });
      
      if (!response.ok) {
        const errorText = await response.text();
        console.error('API Error:', errorText);
        throw new Error('请求失败');
      }
      
      const data = await response.json();
      
      if (data.questions && data.questions.length > 0) {
        setQuestions(data.questions);
        setCurrentQuestionIndex(0);
        setUserAnswer('');
        setResult(null);
        setStep('quiz');
      } else {
        showMessage('出题失败，未返回题目');
      }
    } catch (error) {
      console.error('出题错误:', error);
      showMessage('出题失败: ' + error.message);
    }
    setLoading(false);
  };

  const updateProblemType = (id, field, value) => {
    setConfigData(prev => ({
      ...prev,
      problem_types: prev.problem_types.map(pt => 
        pt.id === id ? { ...pt, [field]: value } : pt
      )
    }));
  };

  const saveConfig = async () => {
    setSavingConfig(true);
    try {
      const response = await fetch(apiUrl('/api/config'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(configData)
      });
      
      if (response.ok) {
        showMessage('配置已保存');
        checkApiAndLoadData();
      } else {
        showMessage('保存失败');
      }
    } catch (error) {
      showMessage('保存失败: ' + error.message);
    }
    setSavingConfig(false);
  };

  const resetConfig = async () => {
    if (!window.confirm('确定要重置为默认配置吗？')) {
      return;
    }
    
    setSavingConfig(true);
    try {
      const response = await fetch(apiUrl('/api/config/reset'), {
        method: 'POST'
      });
      
      if (response.ok) {
        showMessage('已重置为默认配置');
        loadConfig();
        checkApiAndLoadData();
      } else {
        showMessage('重置失败');
      }
    } catch (error) {
      showMessage('重置失败: ' + error.message);
    }
    setSavingConfig(false);
  };

  const deleteProblemType = async (id) => {
    if (!window.confirm('确定要删除这个题目类型吗？')) {
      return;
    }
    
    try {
      const response = await fetch(apiUrl(`/api/problem-types/${id}`), {
        method: 'DELETE'
      });
      
      if (response.ok) {
        showMessage('删除成功');
        loadConfig();
      } else {
        showMessage('删除失败');
      }
    } catch (error) {
      showMessage('删除失败: ' + error.message);
    }
  };

  const loadEnglishModules = async () => {
    try {
      const response = await fetch(apiUrl(`/api/english/modules?grade=${encodeURIComponent(grade)}`));
      if (response.ok) {
        const data = await response.json();
        setEnglishModules(data.modules || []);
      }
    } catch (error) {
      console.log('加载英语模块失败');
    }
  };

  const loadVocabulary = async () => {
    if (!selectedModule) return;
    try {
      const response = await fetch(apiUrl(`/api/english/vocabulary?grade=${encodeURIComponent(grade)}&module=${selectedModule}`));
      if (response.ok) {
        const data = await response.json();
        setVocabulary(data.words || []);
      }
    } catch (error) {
      console.log('加载词汇失败');
    }
  };
  
  const loadListeningQuestions = async (count = 5) => {
    setListeningLoading(true);
    try {
      const response = await fetch(apiUrl('/api/english/listening'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ grade: '三年级上册', count: count })
      });
      
      if (response.ok) {
        const data = await response.json();
        setListeningQuestions(data.questions || []);
        setListeningIndex(0);
        setListeningCurrentQuestion(0);
        setListeningAnswer('');
        setListeningResult(null);
        if (data.questions && data.questions.length > 0) {
          setStep('listening');
        } else {
          showMessage('未找到听力题目');
        }
      } else {
        showMessage('加载听力题目失败');
      }
    } catch (error) {
      console.log('加载听力题目失败');
      showMessage('加载失败，请重试');
    }
    setListeningLoading(false);
  };
  
  const checkListeningAnswer = async () => {
    if (!listeningAnswer.trim()) {
      showMessage('请选择答案');
      return;
    }
    
    const currentItem = listeningQuestions[listeningIndex];
    if (!currentItem) return;
    
    try {
      const response = await fetch(apiUrl('/api/english/check-listening'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          item_id: currentItem.id,
          question_index: listeningCurrentQuestion,
          user_answer: listeningAnswer
        })
      });
      
      if (response.ok) {
        const result = await response.json();
        setListeningResult(result);
      } else {
        showMessage('检查答案失败');
      }
    } catch (error) {
      showMessage('检查答案失败，请重试');
    }
  };
  
  const nextListeningQuestion = () => {
    const currentItem = listeningQuestions[listeningIndex];
    if (!currentItem) return;
    
    if (listeningCurrentQuestion < currentItem.questions.length - 1) {
      // 同一听力材料的下一题
      setListeningCurrentQuestion(listeningCurrentQuestion + 1);
      setListeningAnswer('');
      setListeningResult(null);
    } else if (listeningIndex < listeningQuestions.length - 1) {
      // 下一段听力材料
      setListeningIndex(listeningIndex + 1);
      setListeningCurrentQuestion(0);
      setListeningAnswer('');
      setListeningResult(null);
    } else {
      showMessage('听力练习完成！');
      setStep('english_home');
    }
  };
  
  const loadChoiceQuestions = async (type = null, count = 10) => {
    setChoiceLoading(true);
    setChoiceType(type || '全部');
    try {
      const response = await fetch(apiUrl('/api/english/choice'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ grade: '三年级上册', count: count, type: type })
      });
      
      if (response.ok) {
        const data = await response.json();
        setChoiceQuestions(data.questions || []);
        setChoiceIndex(0);
        setChoiceAnswer('');
        setChoiceResult(null);
        if (data.questions && data.questions.length > 0) {
          setStep('choice');
        } else {
          showMessage('未找到选择题');
        }
      } else {
        showMessage('加载选择题失败');
      }
    } catch (error) {
      console.log('加载选择题失败');
      showMessage('加载失败，请重试');
    }
    setChoiceLoading(false);
  };
  
  const checkChoiceAnswer = async () => {
    if (!choiceAnswer.trim()) {
      showMessage('请选择答案');
      return;
    }
    
    const currentQuestion = choiceQuestions[choiceIndex];
    if (!currentQuestion) return;
    
    try {
      const response = await fetch(apiUrl('/api/english/check-choice'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          question_id: currentQuestion.id,
          user_answer: choiceAnswer
        })
      });
      
      if (response.ok) {
        const result = await response.json();
        setChoiceResult(result);
      } else {
        showMessage('检查答案失败');
      }
    } catch (error) {
      showMessage('检查答案失败，请重试');
    }
  };
  
  const nextChoiceQuestion = () => {
    if (choiceIndex < choiceQuestions.length - 1) {
      setChoiceIndex(choiceIndex + 1);
      setChoiceAnswer('');
      setChoiceResult(null);
    } else {
      showMessage('选择题练习完成！');
      setStep('english_home');
    }
  };
  
  // 初始化语音识别
  useEffect(() => {
    const isSupported = 'webkitSpeechRecognition' in window || 'SpeechRecognition' in window;
    const isMobile = /Mobile|Android|iPhone|iPad|iPod/i.test(navigator.userAgent);
    const info = `检测结果:
- 语音识别API: ${isSupported ? '✅ 支持' : '❌ 不支持'}
- 设备类型: ${isMobile ? '📱 手机' : '💻 电脑'}
- 浏览器: ${navigator.userAgent.match(/\(.*?\)/)?.[0] || '未知'}`;
    
    setDebugInfo(info);
    console.log(info);
    setSpeechSupported(isSupported);
    
    if (!isSupported) {
      console.log('当前浏览器不支持语音识别API');
      return;
    }
    
    try {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      const recognizer = new SpeechRecognition();
      recognizer.continuous = false;
      recognizer.interimResults = true;
      recognizer.lang = 'en-US';
      
      recognizer.onstart = () => {
        setIsRecording(true);
        isRecordingRef.current = true;
        recognitionStartedRef.current = true;
      };
      
      recognizer.onend = () => {
        setIsRecording(false);
        isRecordingRef.current = false;
        recognitionStartedRef.current = false;
      };
      
      recognizer.onresult = (event) => {
        let finalTranscript = '';
        let interimTranscript = '';
        
        for (let i = event.resultIndex; i < event.results.length; i++) {
          if (event.results[i].isFinal) {
            finalTranscript += event.results[i][0].transcript;
          } else {
            interimTranscript += event.results[i][0].transcript;
          }
        }
        
        if (finalTranscript) {
          setRecordedText(finalTranscript);
          compareSpeech(finalTranscript);
        } else {
          setRecordedText(interimTranscript);
        }
      };
      
      recognizer.onerror = (event) => {
        console.error('语音识别错误:', event.error);
        setIsRecording(false);
        isRecordingRef.current = false;
        recognitionStartedRef.current = false;
        if (event.error === 'not-allowed') {
          showMessage('请允许麦克风权限');
        } else if (event.error === 'aborted') {
          // 用户主动停止录音，不提示错误
        } else {
          showMessage('语音识别失败: ' + event.error);
        }
      };
      
      setRecognition(recognizer);
    } catch (e) {
      console.error('初始化语音识别失败:', e);
      setSpeechSupported(false);
    }
  }, []);
  
  // 比较语音识别结果和目标句子
  const compareSpeech = (recognizedText) => {
    const currentQuestion = speakingQuestions[speakingIndex];
    if (!currentQuestion) return;
    
    const targetSentence = currentQuestion.example;
    const similarity = calculateSimilarity(recognizedText.toLowerCase(), targetSentence.toLowerCase());
    
    setSpeechResult({
      recognized: recognizedText,
      target: targetSentence,
      similarity: similarity,
      isGood: similarity >= 70
    });
  };
  
  // 计算文本相似度（简单算法）
  const calculateSimilarity = (str1, str2) => {
    const words1 = str1.split(/\s+/).filter(w => w);
    const words2 = str2.split(/\s+/).filter(w => w);
    
    if (words1.length === 0 || words2.length === 0) return 0;
    
    let matches = 0;
    for (const word1 of words1) {
      for (const word2 of words2) {
        if (word1 === word2 || word1.includes(word2) || word2.includes(word1)) {
          matches++;
          break;
        }
      }
    }
    
    return Math.round((matches / words2.length) * 100);
  };
  
  // 加载口语练习题目（使用例句）
  const loadSpeakingQuestions = async (count = 5) => {
    setSpeakingLoading(true);
    try {
      const response = await fetch(apiUrl(`/api/english/vocabulary?grade=${encodeURIComponent(grade)}&module=${selectedModule}`));
      if (response.ok) {
        const data = await response.json();
        const words = data.words || [];
        
        // 筛选有例句的单词
        const wordsWithExamples = words.filter(w => w.example && w.example.trim());
        
        if (wordsWithExamples.length > 0) {
          // 随机选择
          const shuffled = wordsWithExamples.sort(() => 0.5 - Math.random());
          const selected = shuffled.slice(0, Math.min(count, wordsWithExamples.length));
          
          setSpeakingQuestions(selected);
          setSpeakingIndex(0);
          setRecordedText('');
          setSpeechResult(null);
          setStep('speaking');
        } else {
          showMessage('该单元没有找到例句');
        }
      } else {
        showMessage('加载失败');
      }
    } catch (error) {
      console.log('加载口语题目失败');
      showMessage('加载失败，请重试');
    }
    setSpeakingLoading(false);
  };
  
  // 开始录音
  const startRecording = () => {
    if (!recognition) {
      showMessage('语音识别未初始化，请刷新页面重试');
      return;
    }
    
    // 多重保护，防止重复启动
    if (isRecordingRef.current) {
      return;
    }
    
    if (recognitionStartedRef.current) {
      try {
        recognition.abort();
      } catch (e) {
        console.log('停止之前的录音失败:', e);
      }
      recognitionStartedRef.current = false;
    }
    
    setRecordedText('');
    setSpeechResult(null);
    
    try {
      recognitionStartedRef.current = true;
      recognition.start();
    } catch (e) {
      console.error('启动录音失败:', e);
      recognitionStartedRef.current = false;
      isRecordingRef.current = false;
      showMessage('启动录音失败，请重试');
    }
  };
  
  // 下一题
  const nextSpeakingQuestion = () => {
    if (speakingIndex < speakingQuestions.length - 1) {
      setSpeakingIndex(speakingIndex + 1);
      setRecordedText('');
      setSpeechResult(null);
    } else {
      showMessage('口语练习完成！');
      setStep('english_home');
    }
  };

  const loadEnglishProgress = async () => {
    setLearningProgressLoading(true);
    try {
      const [progressRes, statsRes] = await Promise.all([
        fetch(apiUrl(`/api/english/progress/all?grade=${encodeURIComponent(grade)}`)),
        fetch(apiUrl(`/api/english/stats?grade=${encodeURIComponent(grade)}`))
      ]);
      
      if (progressRes.ok) {
        const progressData = await progressRes.json();
        setEnglishProgress(progressData.modules || []);
      }
      
      if (statsRes.ok) {
        const statsData = await statsRes.json();
        setOverallStats(statsData);
      }
    } catch (error) {
      console.log('加载学习进度失败');
    }
    setLearningProgressLoading(false);
  };

  const recordDictationResult = async (word, is_correct) => {
    try {
      await fetch(apiUrl('/api/english/record-result'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          word: word,
          module: selectedModule,
          grade: grade,
          is_correct: is_correct
        })
      });
    } catch (error) {
      console.log('记录结果失败');
    }
  };

  useEffect(() => {
    if ((step === 'dictation' || step === 'flashcard') && selectedModule) {
      loadVocabulary();
    }
  }, [step, grade, selectedModule, loadVocabulary]);

  const generateDictation = async () => {
    if (!selectedModule) {
      showMessage('请选择单元');
      return;
    }
    setDictationLoading(true);
    try {
      const response = await fetch(apiUrl('/api/english/dictation'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          grade: grade,
          module: selectedModule,
          count: 5
        })
      });
      
      if (response.ok) {
        const data = await response.json();
        if (data.questions && data.questions.length > 0) {
          setDictationQuestions(data.questions || []);
          setDictationIndex(0);
          setDictationAnswer('');
          setDictationResult(null);
          setStep('dictation');
        } else {
          showMessage('该单元没有单词，请选择其他单元');
        }
      } else {
        const errorText = await response.text();
        console.error('生成听写失败:', errorText);
        showMessage('生成听写失败，请重试');
      }
    } catch (error) {
      console.error('生成听写错误:', error);
      showMessage('生成听写失败: ' + error.message);
    }
    setDictationLoading(false);
  };

  const checkDictation = async () => {
    if (!dictationAnswer.trim()) {
      showMessage('请输入答案');
      return;
    }
    try {
      const response = await fetch(apiUrl('/api/english/check-dictation'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_answer: dictationAnswer,
          correct_answer: dictationQuestions[dictationIndex].word
        })
      });
      if (response.ok) {
        const data = await response.json();
        setDictationResult(data);
      }
    } catch (error) {
      showMessage('检查答案失败');
    }
  };

  const nextDictation = () => {
    if (dictationIndex < dictationQuestions.length - 1) {
      setDictationIndex(dictationIndex + 1);
      setDictationAnswer('');
      setDictationResult(null);
    } else {
      showMessage('听写完成！');
      setStep('english_home');
      setDictationQuestions([]);
      setDictationIndex(0);
    }
  };

  const startFlashcard = () => {
    if (!selectedModule) {
      showMessage('请先选择单元');
      return;
    }
    loadVocabulary();
    setFlashcardIndex(0);
    setFlashcardShowAnswer(false);
    setStep('flashcard');
  };

  const renderSubjectSelect = () => (
    <div className="container">
      <h1>小学学习助手</h1>
      
      {message && <div className="message">{message}</div>}

      <div className="card">
        <h2>选择年级</h2>
        <select 
          value={grade}
          onChange={(e) => setGrade(e.target.value)}
          className="grade-select"
        >
          <option value="一年级上">一年级上</option>
          <option value="一年级下">一年级下</option>
          <option value="二年级上">二年级上</option>
          <option value="二年级下">二年级下</option>
          <option value="三年级上">三年级上</option>
          <option value="三年级下">三年级下</option>
          <option value="四年级上">四年级上</option>
          <option value="四年级下">四年级下</option>
          <option value="五年级上">五年级上</option>
          <option value="五年级下">五年级下</option>
        </select>
      </div>

      <div className="card">
        <h2>选择学科</h2>
        <div className="subject-grid">
          <button 
            className="subject-btn"
            onClick={() => handleSubjectSelect('数学')}
          >
            <span className="subject-icon">🔢</span>
            <span>数学</span>
          </button>
          <button 
            className="subject-btn"
            onClick={() => handleSubjectSelect('语文')}
          >
            <span className="subject-icon">📚</span>
            <span>语文</span>
          </button>
          <button 
            className="subject-btn"
            onClick={() => handleSubjectSelect('英语')}
          >
            <span className="subject-icon">🔤</span>
            <span>英语</span>
          </button>
        </div>
      </div>

      <div className="server-info">
        <span>后端服务: {serverIP ? `http://${serverIP}:8000` : '加载中...'}</span>
      </div>
    </div>
  );

  const renderHome = () => (
    <div className="container">
      <h1>小学学习助手 - {subject} - {grade}</h1>
      
      {message && <div className="message">{message}</div>}

      <div className="card">
        <h2>核心问题出题</h2>
        <p className="help-text">选择问题类型，系统自动生成同类型新题目</p>
        
        <div className="form-group">
          <label>问题类型</label>
          <select 
            value={selectedProblemType} 
            onChange={(e) => setSelectedProblemType(e.target.value)}
            disabled={!apiReady}
          >
            <option value="">
              {!apiReady ? '连接后端中...' : '请选择问题类型...'}
            </option>
            {apiReady && problemTypes.map(type => (
              <option key={type.id} value={type.id}>{type.name}</option>
            ))}
          </select>
        </div>

        <div className="form-group">
          <label>难度模式</label>
          <select 
            value={difficultyMode} 
            onChange={(e) => setDifficultyMode(e.target.value)}
          >
            <option value="mixed">混合（简单+中等+困难各1题）</option>
            <option value="easy">简单</option>
            <option value="medium">中等</option>
            <option value="hard">困难</option>
          </select>
        </div>

        <button 
          className="btn btn-primary" 
          onClick={handleGenerateByType}
          disabled={loading || !apiReady || !selectedProblemType}
        >
          {loading ? '生成中...' : '开始答题'}
        </button>
      </div>

      <div className="card">
        <h2>AI智能出题</h2>
        <p className="help-text">随机从核心问题类型中抽取，自动生成3道题目</p>
        
        <button 
          className="btn btn-secondary" 
          onClick={handleGenerateMixed}
          disabled={loading || !apiReady}
        >
          {loading ? '生成中...' : '随机出题'}
        </button>
      </div>

      <div className="server-info">
        <button className="back-subject-btn" onClick={() => setStep('wrongbook')}>
          错题本
        </button>
        <button className="back-subject-btn" onClick={() => setStep('config')}>
          问题配置
        </button>
        <button className="back-subject-btn" onClick={() => setStep('subject')}>
          返回年级选择
        </button>
      </div>
    </div>
  );

  const renderWrongBook = () => (
    <div className="container">
      <h1>错题本 - {grade}</h1>
      
      {message && <div className="message">{message}</div>}

      {editingWrongQuestion && (
        <div className="card">
          <h2>编辑错题</h2>
          <div className="form-group">
            <label>题目内容</label>
            <textarea
              value={editingWrongQuestion.question}
              onChange={(e) => setEditingWrongQuestion({...editingWrongQuestion, question: e.target.value})}
              placeholder="请输入错题的题目内容..."
              rows={3}
            />
          </div>
          <div className="form-group">
            <label>正确答案</label>
            <input
              type="text"
              value={editingWrongQuestion.answer}
              onChange={(e) => setEditingWrongQuestion({...editingWrongQuestion, answer: e.target.value})}
              placeholder="请输入正确答案（如：25个）"
            />
          </div>
          <div className="form-group">
            <label>
              <input
                type="checkbox"
                checked={editingWrongQuestion.active}
                onChange={(e) => setEditingWrongQuestion({...editingWrongQuestion, active: e.target.checked})}
              />
              <span style={{ marginLeft: '8px' }}>激活（勾选后会列入复习范围）</span>
            </label>
          </div>
          <div style={{ display: 'flex', gap: '10px' }}>
            <button className="btn btn-primary" onClick={updateWrongQuestion}>
              保存修改
            </button>
            <button className="btn btn-secondary" onClick={() => setEditingWrongQuestion(null)}>
              取消
            </button>
          </div>
        </div>
      )}

      <div className="card">
        <h2>错题巩固</h2>
        <p className="help-text">根据激活的错题生成相似的新题目进行练习（5题）</p>
        
        <div className="form-group">
          <label>年级</label>
          <select 
            value={grade} 
            disabled
          >
            <option value="一年级上">一年级上</option>
            <option value="一年级下">一年级下</option>
            <option value="二年级上">二年级上</option>
            <option value="二年级下">二年级下</option>
            <option value="三年级上">三年级上</option>
            <option value="三年级下">三年级下</option>
            <option value="四年级上">四年级上</option>
            <option value="四年级下">四年级下</option>
            <option value="五年级上">五年级上</option>
            <option value="五年级下">五年级下</option>
          </select>
        </div>
        
        <button 
          className="btn btn-primary" 
          onClick={handleGenerateFromWrong}
          disabled={loading || wrongBook.filter(q => q.active !== false).length === 0}
          style={wrongBook.filter(q => q.active !== false).length === 0 ? { opacity: 0.6, cursor: 'not-allowed' } : {}}
        >
          {wrongBook.filter(q => q.active !== false).length === 0 ? '请先激活错题' : (loading ? '生成中...' : '生成相似题目')}
        </button>
        
        {wrongBook.filter(q => q.active !== false).length > 0 && (
          <p className="help-text" style={{ marginTop: '10px', fontSize: '0.85rem' }}>
            已有 {wrongBook.filter(q => q.active !== false).length} 道激活错题，将从{selectedWrongType ? '该类型' : '全部'}错题中生成相似题目
          </p>
        )}
      </div>

      <div className="card">
        <h2>添加错题</h2>
        <p className="help-text">录入错题后选择类型或让AI自动分析分类</p>
        
        <div className="form-group">
          <label>年级（可选）</label>
          <select 
            value={newWrongQuestion.grade}
            onChange={(e) => setNewWrongQuestion({...newWrongQuestion, grade: e.target.value})}
          >
            <option value="">请选择年级</option>
            <option value="一年级上">一年级上</option>
            <option value="一年级下">一年级下</option>
            <option value="二年级上">二年级上</option>
            <option value="二年级下">二年级下</option>
            <option value="三年级上">三年级上</option>
            <option value="三年级下">三年级下</option>
            <option value="四年级上">四年级上</option>
            <option value="四年级下">四年级下</option>
            <option value="五年级上">五年级上</option>
            <option value="五年级下">五年级下</option>
          </select>
        </div>
        
        <div className="form-group">
          <label>题目内容</label>
          <textarea
            value={newWrongQuestion.question}
            onChange={(e) => setNewWrongQuestion({...newWrongQuestion, question: e.target.value})}
            placeholder="请输入错题的题目内容..."
            rows={3}
          />
        </div>
        
        <div className="form-group">
          <label>正确答案 <span style={{ color: '#999', fontWeight: 'normal' }}>（可选，不填将自动生成）</span></label>
          <input
            type="text"
            value={newWrongQuestion.answer}
            onChange={(e) => setNewWrongQuestion({...newWrongQuestion, answer: e.target.value})}
            placeholder="请输入正确答案（如：25个），留空将自动生成"
          />
        </div>
        
        <div className="form-group">
          <label>题目类型</label>
          <div style={{ display: 'flex', gap: '10px', alignItems: 'center', flexWrap: 'wrap' }}>
            <select 
              value={newWrongQuestion.type}
              onChange={(e) => setNewWrongQuestion({...newWrongQuestion, type: e.target.value, use_ai_analyze: false })}
              style={{ flex: 1, minWidth: '200px' }}
            >
              <option value="">手动选择类型</option>
              {problemTypes.map(type => (
                <option key={type.id} value={type.id}>{type.name}</option>
              ))}
              <option value="other">其他</option>
            </select>
            <label style={{ display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer' }}>
              <input
                type="checkbox"
                checked={newWrongQuestion.use_ai_analyze}
                onChange={(e) => setNewWrongQuestion({...newWrongQuestion, use_ai_analyze: e.target.checked, type: ''})}
              />
              <span>AI自动分析</span>
            </label>
          </div>
          <p className="help-text" style={{ marginTop: '8px', fontSize: '0.85rem' }}>
            {newWrongQuestion.use_ai_analyze 
              ? 'AI将自动分析题目类型' 
              : newWrongQuestion.type 
                ? `已选择类型：${problemTypes.find(t => t.id === newWrongQuestion.type)?.name || '其他'}` 
                : '请选择题目类型或启用AI自动分析'}
          </p>
        </div>
        
        <button 
          className="btn btn-primary" 
          onClick={addWrongQuestion}
          disabled={wrongBookLoading || !newWrongQuestion.question.trim() || (!newWrongQuestion.type && !newWrongQuestion.use_ai_analyze)}
        >
          {wrongBookLoading ? '添加中...' : '添加错题'}
        </button>
      </div>

      <div className="card">
        <h2>我的错题</h2>
        <p className="help-text">共 {wrongBook.length} 道错题（{wrongBook.filter(q => q.active !== false).length} 道激活）</p>
        
        <div className="form-group">
          <label>按类型筛选</label>
          <select 
            value={selectedWrongType || ''}
            onChange={(e) => setSelectedWrongType(e.target.value || null)}
          >
            <option value="">全部（当前年级）</option>
            {(() => {
              const gradeTypes = new Set(wrongBook.map(q => q.type));
              return wrongBookTypes
                .filter(type => gradeTypes.has(type.id))
                .map(type => (
                  <option key={type.id} value={type.id}>
                    {type.name} ({type.active_count || 0}题激活)
                  </option>
                ));
            })()}
          </select>
        </div>
        
        {wrongBook.length === 0 ? (
          <p className="empty-text">暂无错题，快去添加吧！</p>
        ) : (
          <div className="wrong-list">
            {wrongBook.map(q => (
              <div key={q.id} className={`wrong-item ${q.active === false ? 'inactive' : ''}`}>
                <div className="wrong-header">
                  <span className={`wrong-type ${q.active === false ? 'inactive' : ''}`}>
                    {wrongBookTypes.find(t => t.id === q.type)?.name || '其他'}
                    {q.active === false && '（已学会）'}
                  </span>
                  <div style={{ display: 'flex', gap: '8px' }}>
                    <button 
                      className="btn-small"
                      onClick={() => setEditingWrongQuestion({...q})}
                    >
                      编辑
                    </button>
                    <button 
                      className="btn-delete"
                      onClick={() => deleteWrongQuestion(q.id)}
                    >
                      删除
                    </button>
                  </div>
                </div>
                <div className="wrong-question">{q.question}</div>
                <div className="wrong-answer">正确答案：{q.answer}</div>
                <div className="wrong-meta">
                  录入时间：{new Date(q.created_at).toLocaleDateString()}
                  {q.correct_count >= 0 && ` · 正确{q.correct_count}次`}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="server-info">
        <button className="back-subject-btn" onClick={() => setStep('home')}>
          返回首页
        </button>
      </div>
    </div>
  );

  const renderConfig = () => (
    <div className="container">
      <h1>问题配置</h1>
      
      {message && <div className="message">{message}</div>}

      <div className="config-actions">
        <button 
          className="btn btn-primary" 
          onClick={saveConfig}
          disabled={savingConfig}
        >
          {savingConfig ? '保存中...' : '保存配置'}
        </button>
        <button 
          className="btn btn-secondary" 
          onClick={resetConfig}
          disabled={savingConfig}
        >
          重置默认
        </button>
      </div>

      <div className="card">
        <h2>添加新问题类型</h2>
        <div className="form-group">
          <label>类型ID（英文，如：new_type）</label>
          <input
            type="text"
            value={newProblemType.id}
            onChange={(e) => setNewProblemType({...newProblemType, id: e.target.value})}
            placeholder="输入类型ID"
          />
        </div>
        <div className="form-group">
          <label>类型名称</label>
          <input
            type="text"
            value={newProblemType.name}
            onChange={(e) => setNewProblemType({...newProblemType, name: e.target.value})}
            placeholder="输入类型名称"
          />
        </div>
        <div className="form-group">
          <label>描述</label>
          <textarea
            value={newProblemType.description}
            onChange={(e) => setNewProblemType({...newProblemType, description: e.target.value})}
            placeholder="输入类型描述"
            rows={2}
          />
        </div>
        <div className="form-group">
          <label>出题提示</label>
          <textarea
            value={newProblemType.tip}
            onChange={(e) => setNewProblemType({...newProblemType, tip: e.target.value})}
            placeholder="输入出题提示"
            rows={2}
          />
        </div>
        <div className="form-group">
          <label>适用年级</label>
          <select 
            value={newProblemType.grade || grade}
            onChange={(e) => setNewProblemType({...newProblemType, grade: e.target.value})}
          >
            <option value="">请选择年级</option>
            <option value="一年级上">一年级上</option>
            <option value="一年级下">一年级下</option>
            <option value="二年级上">二年级上</option>
            <option value="二年级下">二年级下</option>
            <option value="三年级上">三年级上</option>
            <option value="三年级下">三年级下</option>
            <option value="四年级上">四年级上</option>
            <option value="四年级下">四年级下</option>
            <option value="五年级上">五年级上</option>
            <option value="五年级下">五年级下</option>
          </select>
        </div>
        <p className="help-text">以下显示当前年级「{grade}」的问题类型配置</p>
        <div className="config-section">
          {configData.problem_types.filter(type => !type.grade || type.grade === grade).map(type => (
            <div key={type.id} className="config-item">
              <div className="config-header">
                <span className="config-id">{type.id}</span>
                <button 
                  className="btn-delete"
                  onClick={() => deleteProblemType(type.id)}
                >
                  删除
                </button>
                <button 
                  className="btn-small"
                  onClick={() => setEditingType(editingType === type.id ? null : type.id)}
                >
                  {editingType === type.id ? '收起' : '编辑'}
                </button>
              </div>
              
              {editingType === type.id ? (
                <div className="config-form">
                  <div className="form-group">
                    <label>名称</label>
                    <input
                      type="text"
                      value={type.name}
                      onChange={(e) => updateProblemType(type.id, 'name', e.target.value)}
                    />
                  </div>
                  <div className="form-group">
                    <label>描述</label>
                    <textarea
                      value={type.description}
                      onChange={(e) => updateProblemType(type.id, 'description', e.target.value)}
                      rows={2}
                    />
                  </div>
                  <div className="form-group">
                    <label>出题提示</label>
                    <textarea
                      value={type.tip}
                      onChange={(e) => updateProblemType(type.id, 'tip', e.target.value)}
                      rows={2}
                    />
                  </div>
                </div>
              ) : (
                <div className="config-preview">
                  <strong>{type.name}</strong>
                  <p>{type.description}</p>
                  <p className="config-tip">提示: {type.tip}</p>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      <div className="server-info">
        <button className="back-subject-btn" onClick={() => setStep('home')}>
          返回首页
        </button>
      </div>
    </div>
  );

  const renderEnglishHome = () => (
    <div className="container">
      <h1>小学学习助手 - 英语 - {grade}</h1>
      
      {message && <div className="message">{message}</div>}

      <div className="card">
        <h2>选择学习单元</h2>
        <div className="form-group">
          <select 
            value={selectedModule}
            onChange={(e) => setSelectedModule(e.target.value)}
            className="grade-select"
          >
            <option value="">请选择单元</option>
            {englishModules.map(module => (
              <option key={module.id} value={module.id}>
                {module.name} - {module.description}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="card">
        <h2>单词听写</h2>
        <p className="help-text">选择单元后进行单词听写练习</p>
        <button 
          className="btn btn-primary"
          onClick={generateDictation}
          disabled={dictationLoading || !selectedModule}
        >
          {dictationLoading ? '生成中...' : '开始听写'}
        </button>
      </div>

      <div className="card">
        <h2>单词卡片</h2>
        <p className="help-text">查看单词卡片，学习发音和例句</p>
        <button 
          className="btn btn-secondary"
          onClick={startFlashcard}
          disabled={!selectedModule}
        >
          开始学习
        </button>
      </div>

      <div className="card">
        <h2>学习进度</h2>
        <p className="help-text">查看听写正确率和学习统计</p>
        <button 
          className="btn btn-secondary"
          onClick={() => {
            loadEnglishProgress();
            setShowProgress(true);
            setStep('english_progress');
          }}
        >
          查看进度
        </button>
      </div>

      <div className="card">
        <h2>听力理解</h2>
        <p className="help-text">听对话或短文，回答理解性问题</p>
        <button 
          className="btn btn-primary"
          onClick={() => loadListeningQuestions(5)}
          disabled={listeningLoading}
        >
          {listeningLoading ? '加载中...' : '开始练习 (5篇)'}
        </button>
      </div>

      <div className="card">
        <h2>选择题练习</h2>
        <p className="help-text">词汇、阅读理解选择题</p>
        <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
          <button 
            className="btn btn-secondary"
            onClick={() => loadChoiceQuestions(null, 10)}
            disabled={choiceLoading}
            style={{ flex: '1' }}
          >
            {choiceLoading ? '加载中...' : '随机10题'}
          </button>
          <button 
            className="btn btn-secondary"
            onClick={() => loadChoiceQuestions('词汇', 10)}
            disabled={choiceLoading}
            style={{ flex: '1' }}
          >
            词汇题
          </button>
          <button 
            className="btn btn-secondary"
            onClick={() => loadChoiceQuestions('阅读理解', 10)}
            disabled={choiceLoading}
            style={{ flex: '1' }}
          >
            阅读理解
          </button>
        </div>
      </div>

      <div className="card">
        <h2>口语练习</h2>
        <p className="help-text">朗读例句，练习英语发音（需要麦克风权限）</p>
        <button 
          className="btn btn-primary"
          onClick={() => loadSpeakingQuestions(5)}
          disabled={speakingLoading || !selectedModule}
        >
          {speakingLoading ? '加载中...' : '开始练习 (5句)'}
        </button>
      </div>

      <div className="server-info">
        <button className="back-subject-btn" onClick={() => setStep('subject')}>
          返回年级选择
        </button>
      </div>
    </div>
  );

  const renderDictation = () => {
    const currentWord = dictationQuestions[dictationIndex];
    if (!currentWord) return null;
    
    return (
      <div className="container">
        <h1>单词听写 - {grade}</h1>
        
        {message && <div className="message">{message}</div>}

        <div className="card">
          <div className="progress">
            第 {dictationIndex + 1} / {dictationQuestions.length} 题
            <button 
              className="back-btn" 
              onClick={() => setStep('english_home')}
            >
              返回
            </button>
          </div>

          <div className="dictation-question">
            <button 
              className="btn btn-secondary"
              onClick={() => {
                const wordLower = currentWord.word.toLowerCase().trim();
                const audioUrl = `/static/audio/pre_recorded/${encodeURIComponent(wordLower)}.mp3`;
                const fullUrl = backendUrl ? `${backendUrl}${audioUrl}` : audioUrl;
                const audio = new Audio(fullUrl);
                audio.play().catch((e) => {
                  console.error('播放失败:', e);
                  showMessage('播放失败，请重试');
                });
              }}
              style={{ marginBottom: '20px' }}
            >
              🔊 播放发音
            </button>
            <h2>请拼写这个单词</h2>
            <p className="help-text">提示: {currentWord.meaning}</p>
          </div>

          {!dictationResult ? (
            <>
              <input
                type="text"
                className="input"
                value={dictationAnswer}
                onChange={(e) => setDictationAnswer(e.target.value)}
                placeholder="请输入单词拼写"
                onKeyPress={(e) => e.key === 'Enter' && checkDictation()}
              />
              <button 
                className="btn btn-primary" 
                onClick={checkDictation}
                disabled={!dictationAnswer.trim()}
              >
                提交答案
              </button>
            </>
          ) : (
            <div className="result">
              <div className={`result-status ${dictationResult.is_correct ? 'correct' : 'wrong'}`}>
                {dictationResult.is_correct ? '回答正确！' : '回答错误'}
              </div>
              {!dictationResult.is_correct && (
                <div className="correct-answer">
                  正确答案：{currentWord.word}
                </div>
              )}
              <div className="word-details">
                <p><strong>音标：</strong>{currentWord.phonetic}</p>
                <p><strong>例句：</strong>{currentWord.example}</p>
              </div>
              <button className="btn btn-secondary" onClick={nextDictation}>
                {dictationIndex < dictationQuestions.length - 1 ? '下一题' : '完成'}
              </button>
            </div>
          )}
        </div>
      </div>
    );
  };

  const renderFlashcard = () => {
    const currentWord = vocabulary[flashcardIndex];
    
    if (vocabulary.length === 0) {
      return (
        <div className="container">
          <h1>单词卡片 - {grade}</h1>
          {message && <div className="message">{message}</div>}
          <div className="card">
            <p>正在加载词汇...</p>
            <button 
              className="btn btn-secondary"
              onClick={() => {
                loadVocabulary();
              }}
            >
              重新加载
            </button>
            <button 
              className="btn btn-secondary"
              onClick={() => setStep('english_home')}
              style={{ marginTop: '10px' }}
            >
              返回
            </button>
          </div>
        </div>
      );
    }
    
    if (!currentWord) return null;
    
    return (
      <div className="container">
        <h1>单词卡片 - {grade}</h1>
        
        {message && <div className="message">{message}</div>}

        <div className="card">
          <div className="progress">
            {flashcardIndex + 1} / {vocabulary.length}
            <button 
              className="back-btn" 
              onClick={() => setStep('english_home')}
            >
              返回
            </button>
          </div>

          <div className="flashcard">
            <h2 className="word">{currentWord.word}</h2>
            <p className="phonetic">{currentWord.phonetic}</p>
            
            <button 
              className="btn btn-secondary"
              onClick={() => {
                setFlashcardShowAnswer(!flashcardShowAnswer);
              }}
              style={{ marginRight: '10px' }}
            >
              {flashcardShowAnswer ? '隐藏解释' : '显示解释'}
            </button>
            
            <button 
              className="btn btn-secondary"
              onClick={() => {
                const wordLower = currentWord.word.toLowerCase().trim();
                const audioUrl = `/static/audio/pre_recorded/${encodeURIComponent(wordLower)}.mp3`;
                const fullUrl = backendUrl ? `${backendUrl}${audioUrl}` : audioUrl;
                const audio = new Audio(fullUrl);
                audio.play().catch((e) => {
                  console.error('播放失败:', e);
                  showMessage('播放失败');
                });
              }}
            >
              🔊 播放发音
            </button>

            {flashcardShowAnswer && (
              <div className="word-details">
                <p><strong>意思：</strong>{currentWord.meaning}</p>
                <p><strong>例句：</strong>{currentWord.example}</p>
              </div>
            )}

            <div className="flashcard-nav">
              <button 
                className="btn btn-secondary"
                onClick={() => {
                  setFlashcardIndex(Math.max(0, flashcardIndex - 1));
                  setFlashcardShowAnswer(false);
                }}
                disabled={flashcardIndex === 0}
              >
                上一张
              </button>
              <button 
                className="btn btn-secondary"
                onClick={() => {
                  setFlashcardIndex(Math.min(vocabulary.length - 1, flashcardIndex + 1));
                  setFlashcardShowAnswer(false);
                }}
                disabled={flashcardIndex === vocabulary.length - 1}
              >
                下一张
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  };

  const renderLearningProgress = () => (
    <div className="container">
      <h1>学习进度 - 英语 - {grade}</h1>
      
      {message && <div className="message">{message}</div>}

      {learningProgressLoading ? (
        <div className="card">
          <p>加载中...</p>
        </div>
      ) : (
        <>
          {overallStats && (
            <div className="card">
              <h2>整体统计</h2>
              <div className="stats-grid">
                <div className="stat-item">
                  <span className="stat-value">{overallStats.total_records || 0}</span>
                  <span className="stat-label">总练习次数</span>
                </div>
                <div className="stat-item">
                  <span className="stat-value">{overallStats.words_practiced || 0}</span>
                  <span className="stat-label">练习单词数</span>
                </div>
                <div className="stat-item">
                  <span className="stat-value">{overallStats.modules_learned || 0}</span>
                  <span className="stat-label">学习单元数</span>
                </div>
                <div className="stat-item">
                  <span className="stat-value">{overallStats.accuracy || 0}%</span>
                  <span className="stat-label">总体正确率</span>
                </div>
              </div>
            </div>
          )}

          <div className="card">
            <h2>各单元进度</h2>
            {englishProgress.length === 0 ? (
              <p className="empty-text">暂无学习记录，开始听写吧！</p>
            ) : (
              <div className="progress-list">
                {englishProgress.map((prog) => (
                  <div key={prog.module} className="progress-item">
                    <div className="progress-header">
                      <span className="module-name">{prog.module}</span>
                      <span className={`accuracy ${prog.accuracy >= 80 ? 'good' : prog.accuracy >= 60 ? 'medium' : 'poor'}`}>
                        {prog.accuracy}%
                      </span>
                    </div>
                    <div className="progress-bar">
                      <div 
                        className="progress-fill"
                        style={{ width: `${prog.accuracy}%` }}
                      />
                    </div>
                    <div className="progress-details">
                      正确 {prog.correct_count} / 总计 {prog.total_attempts} 次
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="server-info">
            <button className="back-subject-btn" onClick={() => setStep('english_home')}>
              返回英语首页
            </button>
          </div>
        </>
      )}
    </div>
  );
  
  const renderListening = () => {
    if (listeningQuestions.length === 0) {
      return (
        <div className="container">
          <h1>听力理解 - {grade}</h1>
          {message && <div className="message">{message}</div>}
          <div className="card">
            <p>正在加载题目...</p>
            <button className="btn btn-secondary" onClick={() => setStep('english_home')}>
              返回
            </button>
          </div>
        </div>
      );
    }
    
    const currentItem = listeningQuestions[listeningIndex];
    if (!currentItem) return null;
    
    const currentQuestion = currentItem.questions[listeningCurrentQuestion];
    if (!currentQuestion) return null;
    
    return (
      <div className="container">
        <h1>听力理解 - {grade}</h1>
        
        {message && <div className="message">{message}</div>}
        
        <div className="card">
          <div className="progress">
            听力 {listeningIndex + 1} / {listeningQuestions.length} 
            - 第 {listeningCurrentQuestion + 1} 题 / 共 {currentItem.questions.length} 题
            <button 
              className="back-btn" 
              onClick={() => setStep('english_home')}
            >
              返回
            </button>
          </div>
          
          <div className="listening-item">
            <h2>{currentItem.title}</h2>
            
            <button 
              className="btn btn-secondary"
              onClick={() => {
                const audioUrl = currentItem.audio_file;
                const fullUrl = backendUrl ? `${backendUrl}${audioUrl}` : audioUrl;
                const audio = new Audio(fullUrl);
                audio.play().catch((e) => {
                  console.error('播放失败:', e);
                  showMessage('播放失败，请重试');
                });
              }}
              style={{ marginBottom: '20px' }}
            >
              🔊 播放听力
            </button>
            
            <div className="question-section">
              <h3>问题 {listeningCurrentQuestion + 1}: {currentQuestion.question}</h3>
              
              {!listeningResult ? (
                <div className="options-list">
                  {currentQuestion.options.map((option, idx) => (
                    <label key={idx} className="option-item">
                      <input
                        type="radio"
                        name="listening-answer"
                        value={String.fromCharCode(65 + idx)}
                        checked={listeningAnswer === String.fromCharCode(65 + idx)}
                        onChange={(e) => setListeningAnswer(e.target.value)}
                      />
                      <span className="option-text">{String.fromCharCode(65 + idx)}. {option}</span>
                    </label>
                  ))}
                </div>
              ) : (
                <div className="result">
                  <div className={`result-status ${listeningResult.is_correct ? 'correct' : 'wrong'}`}>
                    {listeningResult.is_correct ? '回答正确！' : '回答错误'}
                  </div>
                  {!listeningResult.is_correct && (
                    <div className="correct-answer">
                      正确答案：{listeningResult.correct_answer} - {listeningResult.correct_option}
                    </div>
                  )}
                  <button className="btn btn-secondary" onClick={nextListeningQuestion}>
                    {listeningCurrentQuestion < currentItem.questions.length - 1 
                      ? '下一题' 
                      : listeningIndex < listeningQuestions.length - 1 
                        ? '下一段听力' 
                        : '完成'}
                  </button>
                </div>
              )}
              
              {!listeningResult && (
                <button 
                  className="btn btn-primary" 
                  onClick={checkListeningAnswer}
                  disabled={!listeningAnswer.trim()}
                >
                  提交答案
                </button>
              )}
            </div>
          </div>
        </div>
      </div>
    );
  };
  
  const renderChoice = () => {
    if (choiceQuestions.length === 0) {
      return (
        <div className="container">
          <h1>选择题练习 - {grade}</h1>
          {message && <div className="message">{message}</div>}
          <div className="card">
            <p>正在加载题目...</p>
            <button className="btn btn-secondary" onClick={() => setStep('english_home')}>
              返回
            </button>
          </div>
        </div>
      );
    }
    
    const currentQuestion = choiceQuestions[choiceIndex];
    if (!currentQuestion) return null;
    
    return (
      <div className="container">
        <h1>选择题练习 - {grade}</h1>
        
        {message && <div className="message">{message}</div>}
        
        <div className="card">
          <div className="progress">
            第 {choiceIndex + 1} / {choiceQuestions.length} 题
            <span className="question-type">{currentQuestion.type || choiceType}</span>
            <button 
              className="back-btn" 
              onClick={() => setStep('english_home')}
            >
              返回
            </button>
          </div>
          
          <div className="choice-item">
            <div className="question-text">
              <span className="question-number">{choiceIndex + 1}. </span>
              {currentQuestion.question}
            </div>
            
            {!choiceResult ? (
              <div className="options-list">
                {currentQuestion.options.map((option, idx) => (
                  <label key={idx} className="option-item">
                    <input
                      type="radio"
                      name="choice-answer"
                      value={String.fromCharCode(65 + idx)}
                      checked={choiceAnswer === String.fromCharCode(65 + idx)}
                      onChange={(e) => setChoiceAnswer(e.target.value)}
                    />
                    <span className="option-text">{String.fromCharCode(65 + idx)}. {option}</span>
                  </label>
                ))}
              </div>
            ) : (
              <div className="result">
                <div className={`result-status ${choiceResult.is_correct ? 'correct' : 'wrong'}`}>
                  {choiceResult.is_correct ? '回答正确！' : '回答错误'}
                </div>
                {!choiceResult.is_correct && (
                  <div className="correct-answer">
                    正确答案：{choiceResult.correct_answer} - {choiceResult.correct_option}
                  </div>
                )}
                {choiceResult.explanation && (
                  <div className="explanation">
                    <strong>解析：</strong>{choiceResult.explanation}
                  </div>
                )}
                <button className="btn btn-secondary" onClick={nextChoiceQuestion}>
                  {choiceIndex < choiceQuestions.length - 1 ? '下一题' : '完成'}
                </button>
              </div>
            )}
            
            {!choiceResult && (
              <button 
                className="btn btn-primary" 
                onClick={checkChoiceAnswer}
                disabled={!choiceAnswer.trim()}
              >
                提交答案
              </button>
            )}
          </div>
        </div>
      </div>
    );
  };
  
  const renderSpeaking = () => {
    if (speakingQuestions.length === 0) {
      return (
        <div className="container">
          <h1>口语练习 - {grade}</h1>
          {message && <div className="message">{message}</div>}
          <div className="card">
            <p>正在加载题目...</p>
            <button className="btn btn-secondary" onClick={() => setStep('english_home')}>
              返回
            </button>
          </div>
        </div>
      );
    }
    
    const currentWord = speakingQuestions[speakingIndex];
    if (!currentWord) return null;
    
    return (
      <div className="container">
        <h1>口语练习 - {grade}</h1>
        
        {message && <div className="message">{message}</div>}
        
        <div className="card">
          <div className="progress">
            第 {speakingIndex + 1} / {speakingQuestions.length} 题
            <button 
              className="back-btn" 
              onClick={() => setStep('english_home')}
            >
              返回
            </button>
          </div>
          
          <div className="speaking-item">
            <div className="word-display">
              <span className="current-word">{currentWord.word}</span>
            </div>
            
            <div className="target-sentence">
              <p className="sentence-label">请朗读以下句子：</p>
              <p className="sentence-text">{currentWord.example}</p>
            </div>
            
            <div className="audio-controls">
              <button 
                className="btn btn-secondary"
                onClick={() => {
                  const wordLower = currentWord.word.toLowerCase().trim();
                  const audioUrl = `/static/audio/examples/${encodeURIComponent(wordLower)}.mp3`;
                  const fullUrl = backendUrl ? `${backendUrl}${audioUrl}` : audioUrl;
                  const audio = new Audio(fullUrl);
                  audio.play().catch((e) => {
                    console.error('播放失败:', e);
                    showMessage('播放失败，请重试');
                  });
                }}
              >
                🔊 播放示例发音
              </button>
            </div>
            
            {!speechSupported ? (
              <div className="browser-warning">
                <p>⚠️ 您的设备不支持语音识别</p>
                <p>{debugInfo}</p>
                <p>请使用 <strong>Chrome 浏览器</strong> 或<strong>手机系统自带浏览器</strong></p>
                <p style={{ fontSize: '0.8rem', color: '#666', marginTop: '10px' }}>
                  如果需要练习发音，可以选择其他功能：听力理解、选择题
                </p>
              </div>
            ) : (
              <>
                <button 
                  className={`btn ${isRecording ? 'btn-danger recording-active' : 'btn-primary'}`}
                  onClick={startRecording}
                  style={{ marginTop: '20px', minWidth: '200px' }}
                >
                  {isRecording ? '🎤 录音中...' : '🎤 点击开始录音'}
                </button>
                
                {isRecording && (
                  <div className="recording-indicator">
                    <span className="pulse"></span>
                    请开始说话...（说完后等待结果）
                  </div>
                )}
                
                {recordedText && (
                  <div className="recognized-text">
                    <p>识别到的内容：</p>
                    <p className="text-content">"{recordedText}"</p>
                  </div>
                )}
                
                {speechResult && (
                  <div className="speech-result">
                    <div className={`similarity-score ${speechResult.isGood ? 'good' : 'needs-work'}`}>
                      <span className="score-value">{speechResult.similarity}%</span>
                      <span className="score-label">匹配度</span>
                    </div>
                    
                    <div className="comparison">
                      <div className="target">
                        <span className="label">目标句子：</span>
                        <span className="text">{speechResult.target}</span>
                      </div>
                      <div className="recognized">
                        <span className="label">你读的：</span>
                        <span className="text">{speechResult.recognized}</span>
                      </div>
                    </div>
                    
                    <div className="feedback">
                      {speechResult.isGood ? (
                        <span className="good">🌟 读得很棒！继续加油！</span>
                      ) : (
                        <span className="try-again">💪 再练习一下，可以多读几遍</span>
                      )}
                    </div>
                    
                    <div style={{ display: 'flex', gap: '10px', justifyContent: 'center', marginTop: '20px' }}>
                      <button className="btn btn-secondary" onClick={startRecording}>
                        🔄 重新录制
                      </button>
                      <button className="btn btn-primary" onClick={nextSpeakingQuestion}>
                        {speakingIndex < speakingQuestions.length - 1 ? '下一题 ➡️' : '完成 ✅'}
                      </button>
                    </div>
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    );
  };

  if (step === 'subject') {
    return renderSubjectSelect();
  }

  if (step === 'wrongbook') {
    return renderWrongBook();
  }

  if (step === 'config') {
    return renderConfig();
  }

  if (step === 'home') {
    return renderHome();
  }

  if (step === 'english_home') {
    return renderEnglishHome();
  }

  if (step === 'dictation') {
    return renderDictation();
  }

  if (step === 'flashcard') {
    return renderFlashcard();
  }

  if (step === 'english_progress') {
    return renderLearningProgress();
  }

  if (step === 'listening') {
    return renderListening();
  }
  
  if (step === 'choice') {
    return renderChoice();
  }
  
  if (step === 'speaking') {
    return renderSpeaking();
  }

  if (!questions || questions.length === 0) {
    return (
      <div className="container">
        <h1>小学学习助手 - {subject}</h1>
        <div className="card">
          <p>暂无题目，请返回首页重新出题</p>
          <button className="btn btn-secondary" onClick={() => setStep('home')}>
            返回首页
          </button>
        </div>
      </div>
    );
  }

  const currentQuestion = questions[currentQuestionIndex];
  if (!currentQuestion) {
    return (
      <div className="container">
        <h1>小学学习助手 - {subject}</h1>
        <div className="card">
          <p>题目加载失败</p>
          <button className="btn btn-secondary" onClick={() => setStep('home')}>
            返回首页
          </button>
        </div>
      </div>
    );
  }

  const handleSubmit = async () => {
    if (!userAnswer.trim()) {
      showMessage('请输入答案');
      return;
    }

    try {
      const response = await fetch(apiUrl('/api/submit-answer'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          question_id: currentQuestion.id,
          user_answer: userAnswer
        })
      });

      if (!response.ok) {
        throw new Error('提交失败');
      }

      const data = await response.json();
      setResult(data);
    } catch (error) {
      console.error('提交答案错误:', error);
      showMessage('提交失败: ' + error.message);
    }
  };

  const handleNext = () => {
    if (currentQuestionIndex < questions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
      setUserAnswer('');
      setResult(null);
    } else {
      setStep('home');
      setQuestions([]);
      setCurrentQuestionIndex(0);
      setUserAnswer('');
      setResult(null);
    }
  };

  const difficultyLabels = { easy: '简单', medium: '中等', hard: '困难' };

  return (
    <div className="container">
      <h1>小学学习助手 - {subject} - {grade}</h1>
      
      {message && <div className="message">{message}</div>}

      <div className="card">
        <div className="progress">
          第 {currentQuestionIndex + 1} / {questions.length} 题
          <span className={`difficulty-tag ${currentQuestion.difficulty}`}>
            {difficultyLabels[currentQuestion.difficulty] || '中等'}
          </span>
          <button 
            className="back-btn" 
            onClick={() => setStep('home')}
          >
            返回首页
          </button>
        </div>

        <h2 className="question-title">{currentQuestion.question}</h2>

        <input
          type="text"
          className="input"
          value={userAnswer}
          onChange={(e) => setUserAnswer(e.target.value)}
          placeholder="请输入答案（如：25个）"
          disabled={result !== null}
        />

        {!result ? (
          <button 
            className="btn btn-primary" 
            onClick={handleSubmit}
            disabled={!userAnswer.trim()}
          >
            提交答案
          </button>
        ) : (
          <div className="result">
            <div className={`result-status ${result.is_correct ? 'correct' : 'wrong'}`}>
              {result.is_correct ? '✓ 回答正确！' : '✗ 回答错误'}
            </div>

            {result.is_correct && result.unit_warning && (
              <div className="unit-warning">
                {result.unit_warning}
              </div>
            )}

            {!result.is_correct && (
              <div className="correct-answer">
                正确答案：{result.correct_answer}
              </div>
            )}

            <div className="explanation">
              <h3>讲解：</h3>
              <p>{result.explanation}</p>
            </div>

            {result.audio_url && (
              <audio controls className="audio">
                <source src={`${backendUrl}${result.audio_url}`} type="audio/mpeg" />
              </audio>
            )}

            <button className="btn btn-secondary" onClick={handleNext}>
              {currentQuestionIndex < questions.length - 1 ? '下一题' : '完成'}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
