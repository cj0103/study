# 小学学习助手

一款面向小学生数学和英语学习的智能辅助系统，支持多种题型、语音交互和个性化学习。

## 功能特性

### 数学学习
- **核心问题出题**：10类核心问题类型（植树问题、周期问题、除法应用等）
- **AI智能出题**：基于大语言模型自动生成应用题
- **难度分级**：简单/中等/困难三个难度
- **混合出题**：支持混合难度一次性出题

### 英语学习
- **听力理解**：听对话回答问题
- **选择题**：词汇题、阅读理解题
- **口语练习**：语音识别评测发音
- **单词学习**：听读音学单词

### 错题本
- **智能分类**：自动识别题目类型
- **相似题生成**：基于错题自动生成相似练习题
- **预生成优化**：预生成题目，毫秒级响应
- **进度追踪**：记录答题正确率

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python + FastAPI |
| 前端 | React |
| AI | DeepSeek/智谱AI (LLM) |
| 语音 | Edge-TTS + Web Speech API |
| 数据库 | SQLite |

## 项目结构

```
study/
├── backend/                  # FastAPI后端
│   ├── main.py              # 主程序、API接口
│   ├── llm_service.py       # 大模型服务
│   ├── tts_service.py       # 语音合成服务
│   ├── models.py            # 数据模型
│   ├── config/              # 配置文件
│   │   ├── math.json        # 数学问题类型配置
│   │   ├── common.json      # 通用配置
│   │   ├── english.json     # 英语配置
│   │   └── listening_comprehension.json  # 听力材料
│   ├── database/            # 数据库模型
│   │   └── __init__.py      # SQLAlchemy模型
│   ├── services/            # 业务逻辑
│   │   ├── wrong_book_db_service.py  # 错题本服务
│   │   └── english_service.py        # 英语学习服务
│   ├── static/              # 静态资源
│   │   └── audio/           # 音频文件
│   ├── data/                # 数据库文件
│   ├── scripts/             # 工具脚本
│   │   ├── pre_generate.py  # 预生成题目脚本
│   │   └── migrate.py       # 数据库迁移脚本
│   ├── .env                 # API密钥配置
│   └── requirements.txt     # Python依赖
├── frontend/                # React前端
│   ├── src/
│   │   ├── App.js          # 主程序
│   │   ├── App.css         # 样式
│   │   └── index.js        # 入口
│   ├── public/
│   └── package.json
├── scripts/                 # 根目录工具脚本
├── .gitignore
├── README.md
└── start.bat               # 一键启动脚本
```

## 快速开始

### 1. 安装依赖

```bash
# 后端
cd backend
pip install -r requirements.txt

# 前端
cd frontend
npm install
```

### 2. 配置API密钥

编辑 `backend/.env` 文件：
```env
# DeepSeek API (数学出题)
API_KEY=your_deepseek_api_key
API_BASE=https://api.deepseek.com/v1
MODEL_NAME=deepseek-chat

# 智谱AI (可选，英语出题)
ZHIXI_API_KEY=your_zhipu_api_key
ZHIXI_MODEL=glm-4
```

### 3. 启动服务

**方式一**：双击运行 `start.bat`

**方式二**：手动启动
```bash
# 终端1 - 后端
cd backend
python main.py

# 终端2 - 前端
cd frontend
npm start
```

### 4. 访问应用

- 本地访问：http://localhost:3000
- 局域网访问：查看电脑IP，浏览器访问 `http://[IP]:3000`

## 核心问题类型

### 数学
| 类型 | 说明 | 示例 |
|------|------|------|
| 植树/路灯问题 | 等距离种植或安装 | 每隔5米种一棵树 |
| 周期问题 | 固定规律重复 | 第27天是星期几 |
| 除法应用问题 | 向上取整场景 | 每组6人，32人分几组 |
| 单价数量总价 | 购物计算 | 3元/本，买5本多少钱 |
| 时间问题 | 年月日计算 | 2024年是平年还是闰年 |
| 几何问题 | 图形与面积 | 正方形周长24cm，边长多少 |
| 连乘连除问题 | 连续乘除计算 | 720÷8÷9=？ |
| 流程图问题 | 计算步骤逻辑 | 按流程计算最终结果 |
| 单位换算问题 | 长度单位换算 | 3km=？m |
| 倍数关系问题 | 几倍关系 | 甲是乙的3倍，甲比乙多10，乙是多少 |

### 英语
| 功能 | 说明 |
|------|------|
| 听力理解 | 听对话，选答案 |
| 词汇练习 | 单词发音与释义 |
| 阅读理解 | 短文阅读与问答 |
| 口语评测 | 语音识别评分 |

## 使用说明

### 出题
1. 选择年级和题型
2. 点击"开始出题"
3. 阅读题目，输入答案
4. 提交后查看解析

### 错题本
1. 在答题页面点击"加入错题本"
2. 进入错题本查看历史错题
3. 点击"生成题目"做相似练习

### 口语练习
1. 选择单词或句子
2. 点击录音按钮
3. 对着麦克风朗读
4. 系统自动评测发音

## 常见问题

**Q: 出题失败？**
A: 检查后端服务是否启动，API密钥是否正确。

**Q: 平板无法访问？**
A: 确保同一局域网，检查防火墙设置。

**Q: 语音无声？**
A: 检查浏览器是否允许音频自动播放。

**Q: 口语评测不工作？**
A: 需要HTTPS或localhost环境，检查麦克风权限。

## License

MIT License
