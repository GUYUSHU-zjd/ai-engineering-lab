📄 app/static/html/index.html
<!-- app/static/html/index.html -->
<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>智能对话 - AI助手</title>
    
    <!-- CSS 文件 -->
    <link rel="stylesheet" href="/static/css/main.css">
    <link rel="stylesheet" href="/static/css/components/header.css">
    <link rel="stylesheet" href="/static/css/components/theme.css">
    <link rel="stylesheet" href="/static/css/chat.css">
</head>
<body>
    <!-- 头部导航 -->
    <header class="header">
        <div class="container">
            <div class="header-content">
                <div class="logo">
                    <span>🤖</span>
                    <span>AI智能助手</span>
                </div>
                <nav class="nav">
                    <a href="/" class="nav-link active">💬 智能对话</a>
                    <a href="/settings" class="nav-link">⚙️ 个性设置</a>
                </nav>
            </div>
        </div>
    </header>

    <!-- 主内容区域 -->
    <main class="container">
        <div class="chat-layout">
            <!-- 侧边栏 -->
            <aside class="sidebar">
                <div class="sidebar-section">
                    <h3>💡 快速示例</h3>
                    <div class="example-category">
                        <h4>🌤️ 天气查询</h4>
                        <button class="example-btn" data-query="北京天气怎么样？">北京天气</button>
                        <button class="example-btn" data-query="上海今天的温度">上海温度</button>
                        <button class="example-btn" data-query="广州湿度大吗？">广州湿度</button>
                    </div>
                    <div class="example-category">
                        <h4>🔍 网络搜索</h4>
                        <button class="example-btn" data-query="今天的热点新闻">今日热点</button>
                        <button class="example-btn" data-query="人工智能最新发展">AI发展</button>
                        <button class="example-btn" data-query="Python编程教程">Python教程</button>
                    </div>
                </div>
            </aside>

            <!-- 聊天区域 -->
            <section class="chat-main">
                <div class="chat-container">
                    <div class="chat-messages" id="chat-messages">
                        <!-- 欢迎消息 -->
                        <div class="message bot-message welcome-message">
                            <div class="message-avatar">🤖</div>
                            <div class="message-content">
                                <h3>欢迎使用AI智能助手！</h3>
                                <p>我可以帮您查询天气、搜索最新信息，或者回答各种问题。</p>
                                <div class="welcome-features">
                                    <div class="feature-item">
                                        <span class="feature-icon">🌤️</span>
                                        <span>实时天气查询</span>
                                    </div>
                                    <div class="feature-item">
                                        <span class="feature-icon">🔍</span>
                                        <span>最新网络搜索</span>
                                    </div>
                                    <div class="feature-item">
                                        <span class="feature-icon">💬</span>
                                        <span>智能对话交流</span>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- 输入区域 -->
                    <div class="input-container">
                        <div class="input-wrapper">
                            <input type="text" 
                                   id="message-input" 
                                   placeholder="输入您的问题..." 
                                   autocomplete="off"
                                   maxlength="500">
                            <button id="send-button" class="send-btn" disabled>
                                <span class="send-icon">📤</span>
                                发送
                            </button>
                        </div>
                        <div class="input-hint">
                            按 Enter 发送，Shift + Enter 换行
                        </div>
                    </div>
                </div>
            </section>
        </div>
    </main>

    <!-- 主题切换按钮 -->
    <div class="theme-switcher">
        <button class="theme-btn" id="theme-toggle">
            <span class="theme-icon">🌙</span>
        </button>
    </div>

    <!-- 加载指示器 -->
    <div class="typing-indicator" id="typing-indicator">
        <div class="typing-dots">
            <span></span>
            <span></span>
            <span></span>
        </div>
        <span>AI正在思考...</span>
    </div>

    <!-- JavaScript 文件 -->
    <script src="/static/js/utils/storage.js"></script>
    <script src="/static/js/utils/theme.js"></script>
    <script src="/static/js/utils/api.js"></script>
    <script src="/static/js/chat.js"></script>
</body>
</html>
📄 app/static/html/settings.html
<!-- app/static/html/settings.html -->
<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>个性设置 - AI助手</title>
    
    <!-- CSS 文件 -->
    <link rel="stylesheet" href="/static/css/main.css">
    <link rel="stylesheet" href="/static/css/components/header.css">
    <link rel="stylesheet" href="/static/css/components/theme.css">
    <link rel="stylesheet" href="/static/css/settings.css">
</head>
<body>
    <!-- 头部导航 -->
    <header class="header">
        <div class="container">
            <div class="header-content">
                <div class="logo">
                    <span>🤖</span>
                    <span>AI智能助手</span>
                </div>
                <nav class="nav">
                    <a href="/" class="nav-link">💬 智能对话</a>
                    <a href="/settings" class="nav-link active">⚙️ 个性设置</a>
                </nav>
            </div>
        </div>
    </header>

    <!-- 主内容区域 -->
    <main class="container">
        <div class="settings-layout">
            <div class="settings-sidebar">
                <div class="sidebar-nav">
                    <button class="nav-item active" data-section="theme">🎨 主题设置</button>
                    <button class="nav-item" data-section="chat">💬 聊天设置</button>
                    <button class="nav-item" data-section="privacy">🔒 隐私设置</button>
                    <button class="nav-item" data-section="about">ℹ️ 关于</button>
                </div>
            </div>

            <div class="settings-content">
                <!-- 主题设置部分 -->
                <section id="theme" class="settings-section active">
                    <h2>🎨 主题设置</h2>
                    <div class="settings-grid">
                        <div class="setting-item">
                            <label for="theme-select">主题模式</label>
                            <select id="theme-select" class="setting-control">
                                <option value="auto">跟随系统</option>
                                <option value="light">浅色模式</option>
                                <option value="dark">深色模式</option>
                            </select>
                        </div>

                        <div class="setting-item">
                            <label for="primary-color">主色调</label>
                            <div class="color-picker-group">
                                <input type="color" id="primary-color" class="color-picker" value="#3b82f6">
                                <div class="color-presets">
                                    <button class="color-preset" data-color="#3b82f6" style="background: #3b82f6;"></button>
                                    <button class="color-preset" data-color="#6366f1" style="background: #6366f1;"></button>
                                    <button class="color-preset" data-color="#8b5cf6" style="background: #8b5cf6;"></button>
                                    <button class="color-preset" data-color="#ec4899" style="background: #ec4899;"></button>
                                    <button class="color-preset" data-color="#f59e0b" style="background: #f59e0b;"></button>
                                    <button class="color-preset" data-color="#10b981" style="background: #10b981;"></button>
                                </div>
                            </div>
                        </div>

                        <div class="setting-item">
                            <label for="background-select">背景样式</label>
                            <select id="background-select" class="setting-control">
                                <option value="default">默认背景</option>
                                <option value="gradient">渐变背景</option>
                                <option value="image">图片背景</option>
                            </select>
                        </div>

                        <div class="setting-item full-width">
                            <label>预览</label>
                            <div class="theme-preview">
                                <div class="preview-header">预览头部</div>
                                <div class="preview-content">
                                    <div class="preview-message user-message">用户消息</div>
                                    <div class="preview-message bot-message">AI回复消息</div>
                                </div>
                            </div>
                        </div>
                    </div>
                </section>

                <!-- 聊天设置部分 -->
                <section id="chat" class="settings-section">
                    <h2>💬 聊天设置</h2>
                    <div class="settings-grid">
                        <div class="setting-item">
                            <label for="message-sound">消息提示音</label>
                            <select id="message-sound" class="setting-control">
                                <option value="none">无</option>
                                <option value="sound1">提示音 1</option>
                                <option value="sound2">提示音 2</option>
                            </select>
                        </div>

                        <div class="setting-item">
                            <label for="auto-scroll">自动滚动</label>
                            <input type="checkbox" id="auto-scroll" class="setting-control" checked>
                        </div>

                        <div class="setting-item">
                            <label for="enter-behavior">Enter键行为</label>
                            <select id="enter-behavior" class="setting-control">
                                <option value="send">发送消息</option>
                                <option value="newline">换行</option>
                            </select>
                        </div>

                        <div class="setting-item">
                            <label for="font-size">字体大小</label>
                            <select id="font-size" class="setting-control">
                                <option value="small">小</option>
                                <option value="medium" selected>中</option>
                                <option value="large">大</option>
                            </select>
                        </div>
                    </div>
                </section>

                <!-- 隐私设置部分 -->
                <section id="privacy" class="settings-section">
                    <h2>🔒 隐私设置</h2>
                    <div class="settings-grid">
                        <div class="setting-item">
                            <label for="save-history">保存聊天记录</label>
                            <input type="checkbox" id="save-history" class="setting-control" checked>
                        </div>

                        <div class="setting-item">
                            <label for="clear-data">清除所有数据</label>
                            <button id="clear-data" class="btn btn-danger">立即清除</button>
                        </div>

                        <div class="setting-item full-width">
                            <label>数据存储信息</label>
                            <div class="storage-info">
                                <p>已使用存储: <span id="storage-used">0 KB</span></p>
                                <div class="storage-bar">
                                    <div class="storage-progress"></div>
                                </div>
                            </div>
                        </div>
                    </div>
                </section>

                <!-- 关于部分 -->
                <section id="about" class="settings-section">
                    <h2>ℹ️ 关于</h2>
                    <div class="about-content">
                        <div class="app-info">
                            <h3>AI智能助手</h3>
                            <p>版本: 2.0.0</p>
                            <p>基于 LangChain + 智谱AI + 和风天气 + 博查AI搜索</p>
                        </div>
                        <div class="feature-list">
                            <h4>功能特性</h4>
                            <ul>
                                <li>🌤️ 实时天气查询</li>
                                <li>🔍 最新网络搜索</li>
                                <li>💬 智能对话交流</li>
                                <li>🎨 个性化主题设置</li>
                            </ul>
                        </div>
                        <div class="actions">
                            <button class="btn btn-secondary" id="export-data">导出数据</button>
                            <button class="btn btn-secondary" id="reset-settings">恢复默认设置</button>
                        </div>
                    </div>
                </section>
            </div>
        </div>
    </main>

    <!-- 主题切换按钮 -->
    <div class="theme-switcher">
        <button class="theme-btn" id="theme-toggle">
            <span class="theme-icon">🌙</span>
        </button>
    </div>

    <!-- JavaScript 文件 -->
    <script src="/static/js/utils/storage.js"></script>
    <script src="/static/js/utils/theme.js"></script>
    <script src="/static/js/settings.js"></script>
</body>
</html>
📄 app/static/js/main.js
无
📄 app/static/js/chat.js
// app/static/js/chat.js
class ChatApp {
    constructor() {
        this.messagesContainer = document.getElementById('chat-messages');
        this.messageInput = document.getElementById('message-input');
        this.sendButton = document.getElementById('send-button');
        this.typingIndicator = document.getElementById('typing-indicator');
        
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.loadChatHistory();
        this.setupExampleButtons();
    }

    setupEventListeners() {
        // 发送按钮点击事件
        this.sendButton.addEventListener('click', () => this.sendMessage());
        
        // 输入框事件
        this.messageInput.addEventListener('input', () => this.updateSendButton());
        this.messageInput.addEventListener('keydown', (e) => this.handleKeydown(e));
        
        // 自动调整输入框高度
        this.messageInput.addEventListener('input', () => this.autoResizeTextarea());
    }

    setupExampleButtons() {
        // 为所有示例按钮添加点击事件
        document.querySelectorAll('.example-btn').forEach(button => {
            button.addEventListener('click', (e) => {
                const query = e.target.getAttribute('data-query');
                this.messageInput.value = query;
                this.sendMessage();
            });
        });
    }

    autoResizeTextarea() {
        this.messageInput.style.height = 'auto';
        this.messageInput.style.height = Math.min(this.messageInput.scrollHeight, 120) + 'px';
    }

    handleKeydown(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            this.sendMessage();
        }
    }

    updateSendButton() {
        const hasText = this.messageInput.value.trim().length > 0;
        this.sendButton.disabled = !hasText;
    }

    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message) return;

        // 添加用户消息
        this.addMessage('user', message);
        this.messageInput.value = '';
        this.updateSendButton();
        this.autoResizeTextarea();

        // 显示加载指示器
        this.showTypingIndicator();

        try {
            // 发送到API
            const response = await api.chat(message);
            
            // 隐藏加载指示器
            this.hideTypingIndicator();
            
            // 添加AI回复
            this.addMessage('bot', response.response);
            
            // 保存到历史记录
            this.saveChatHistory();
            
        } catch (error) {
            this.hideTypingIndicator();
            console.error('Chat error:', error);
        }
    }

    addMessage(sender, content) {
        const messageElement = this.createMessageElement(sender, content);
        this.messagesContainer.appendChild(messageElement);
        this.scrollToBottom();
    }

    createMessageElement(sender, content) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        
        const avatar = sender === 'user' ? '👤' : '🤖';
        const timestamp = new Date().toLocaleTimeString('zh-CN', {
            hour: '2-digit',
            minute: '2-digit'
        });

        messageDiv.innerHTML = `
            <div class="message-avatar">${avatar}</div>
            <div class="message-content">
                <div class="message-text">${this.formatMessage(content)}</div>
                <div class="message-time">${timestamp}</div>
            </div>
        `;

        return messageDiv;
    }

    formatMessage(content) {
        // 简单的消息格式化
        let formatted = content
            .replace(/\n/g, '<br>')
            .replace(/(https?:\/\/[^\s]+)/g, '<a href="$1" target="_blank" class="message-link">🔗 链接</a>');
        
        return formatted;
    }

    showTypingIndicator() {
        this.typingIndicator.style.display = 'flex';
        this.scrollToBottom();
    }

    hideTypingIndicator() {
        this.typingIndicator.style.display = 'none';
    }

    scrollToBottom() {
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
    }

    saveChatHistory() {
        // 简化版：只保存最近的消息
        const messages = Array.from(this.messagesContainer.querySelectorAll('.message'))
            .slice(-20) // 只保存最近20条消息
            .map(msg => ({
                sender: msg.classList.contains('user-message') ? 'user' : 'bot',
                content: msg.querySelector('.message-text').textContent,
                time: msg.querySelector('.message-time').textContent
            }));
        
        storage.set('chat_history', messages);
    }

    loadChatHistory() {
        const history = storage.get('chat_history', []);
        
        // 清除欢迎消息以外的内容
        const welcomeMessage = this.messagesContainer.querySelector('.welcome-message');
        this.messagesContainer.innerHTML = '';
        if (welcomeMessage) {
            this.messagesContainer.appendChild(welcomeMessage);
        }
        
        // 加载历史消息
        history.forEach(msg => {
            this.addMessage(msg.sender, msg.content);
        });
    }
}

// 当DOM加载完成后初始化聊天应用
document.addEventListener('DOMContentLoaded', () => {
    new ChatApp();
});
📄 app/static/js/settings.js
// app/static/js/settings.js
class SettingsApp {
    constructor() {
        this.currentSection = 'theme';
        this.settings = storage.get('app_settings', this.getDefaultSettings());
        this.init();
    }

    getDefaultSettings() {
        return {
            theme: 'auto',
            primaryColor: '#3b82f6',
            background: 'default',
            messageSound: 'none',
            autoScroll: true,
            enterBehavior: 'send',
            fontSize: 'medium',
            saveHistory: true
        };
    }

    init() {
        this.setupNavigation();
        this.loadSettings();
        this.setupEventListeners();
        this.updateStorageInfo();
    }

    setupNavigation() {
        // 导航项点击事件
        document.querySelectorAll('.nav-item').forEach(item => {
            item.addEventListener('click', (e) => {
                const section = e.target.getAttribute('data-section');
                this.showSection(section);
            });
        });
    }

    showSection(sectionName) {
        // 隐藏所有部分
        document.querySelectorAll('.settings-section').forEach(section => {
            section.classList.remove('active');
        });
        
        // 移除所有导航项的激活状态
        document.querySelectorAll('.nav-item').forEach(item => {
            item.classList.remove('active');
        });
        
        // 显示选中部分
        document.getElementById(sectionName).classList.add('active');
        document.querySelector(`[data-section="${sectionName}"]`).classList.add('active');
        
        this.currentSection = sectionName;
    }

    loadSettings() {
        // 主题设置
        document.getElementById('theme-select').value = this.settings.theme;
        document.getElementById('primary-color').value = this.settings.primaryColor;
        document.getElementById('background-select').value = this.settings.background;
        
        // 聊天设置
        document.getElementById('message-sound').value = this.settings.messageSound;
        document.getElementById('auto-scroll').checked = this.settings.autoScroll;
        document.getElementById('enter-behavior').value = this.settings.enterBehavior;
        document.getElementById('font-size').value = this.settings.fontSize;
        
        // 隐私设置
        document.getElementById('save-history').checked = this.settings.saveHistory;
        
        this.applySettings();
    }

    setupEventListeners() {
        // 主题设置
        document.getElementById('theme-select').addEventListener('change', (e) => {
            this.settings.theme = e.target.value;
            this.applyTheme();
            this.saveSettings();
        });
        
        document.getElementById('primary-color').addEventListener('change', (e) => {
            this.settings.primaryColor = e.target.value;
            this.applyPrimaryColor();
            this.saveSettings();
        });
        
        document.getElementById('background-select').addEventListener('change', (e) => {
            this.settings.background = e.target.value;
            this.applyBackground();
            this.saveSettings();
        });
        
        // 颜色预设
        document.querySelectorAll('.color-preset').forEach(preset => {
            preset.addEventListener('click', (e) => {
                const color = e.target.getAttribute('data-color');
                this.settings.primaryColor = color;
                document.getElementById('primary-color').value = color;
                this.applyPrimaryColor();
                this.saveSettings();
            });
        });
        
        // 聊天设置
        document.getElementById('message-sound').addEventListener('change', (e) => {
            this.settings.messageSound = e.target.value;
            this.saveSettings();
        });
        
        document.getElementById('auto-scroll').addEventListener('change', (e) => {
            this.settings.autoScroll = e.target.checked;
            this.saveSettings();
        });
        
        document.getElementById('enter-behavior').addEventListener('change', (e) => {
            this.settings.enterBehavior = e.target.value;
            this.saveSettings();
        });
        
        document.getElementById('font-size').addEventListener('change', (e) => {
            this.settings.fontSize = e.target.value;
            this.applyFontSize();
            this.saveSettings();
        });
        
        // 隐私设置
        document.getElementById('save-history').addEventListener('change', (e) => {
            this.settings.saveHistory = e.target.checked;
            this.saveSettings();
        });
        
        document.getElementById('clear-data').addEventListener('click', () => {
            this.clearData();
        });
        
        // 关于页面
        document.getElementById('export-data').addEventListener('click', () => {
            this.exportData();
        });
        
        document.getElementById('reset-settings').addEventListener('click', () => {
            this.resetSettings();
        });
    }

    applySettings() {
        this.applyTheme();
        this.applyPrimaryColor();
        this.applyBackground();
        this.applyFontSize();
    }

    applyTheme() {
        let theme = this.settings.theme;
        
        if (theme === 'auto') {
            // 检测系统主题
            theme = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
        }
        
        themeManager.applyTheme(theme);
    }

    applyPrimaryColor() {
        document.documentElement.style.setProperty('--primary-color', this.settings.primaryColor);
        // 更新其他相关颜色变量
        this.updateColorDerivatives();
    }

    updateColorDerivatives() {
        // 这里可以根据主色调计算其他颜色
        // 例如：--secondary-color, --accent-color 等
        // 简化处理，直接使用主色调
        document.documentElement.style.setProperty('--secondary-color', this.settings.primaryColor);
    }

    applyBackground() {
        const body = document.body;
        
        // 移除之前的背景类
        body.classList.remove('bg-default', 'bg-gradient', 'bg-image');
        
        // 添加新的背景类
        body.classList.add(`bg-${this.settings.background}`);
        
        // 这里可以进一步根据背景设置调整样式
    }

    applyFontSize() {
        const sizes = {
            small: '14px',
            medium: '16px',
            large: '18px'
        };
        
        document.documentElement.style.setProperty('--base-font-size', sizes[this.settings.fontSize]);
    }

    saveSettings() {
        storage.set('app_settings', this.settings);
    }

    updateStorageInfo() {
        // 计算存储使用情况
        let totalSize = 0;
        for (let key in localStorage) {
            if (localStorage.hasOwnProperty(key)) {
                totalSize += localStorage[key].length * 2; // 近似计算，每个字符2字节
            }
        }
        
        const usedKB = Math.round(totalSize / 1024);
        document.getElementById('storage-used').textContent = `${usedKB} KB`;
        
        // 更新进度条
        const progress = document.querySelector('.storage-progress');
        const percentage = Math.min((usedKB / 5000) * 100, 100); // 假设5MB为上限
        progress.style.width = `${percentage}%`;
    }

    clearData() {
        if (confirm('确定要清除所有数据吗？此操作不可撤销。')) {
            storage.clear();
            this.settings = this.getDefaultSettings();
            this.loadSettings();
            this.updateStorageInfo();
            alert('数据已清除！');
        }
    }

    exportData() {
        const data = {
            settings: this.settings,
            chatHistory: storage.get('chat_history', []),
            exportDate: new Date().toISOString()
        };
        
        const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `ai-assistant-backup-${new Date().toISOString().split('T')[0]}.json`;
        a.click();
        URL.revokeObjectURL(url);
    }

    resetSettings() {
        if (confirm('确定要恢复默认设置吗？当前设置将会丢失。')) {
            this.settings = this.getDefaultSettings();
            this.loadSettings();
            this.saveSettings();
            alert('设置已恢复默认！');
        }
    }
}

// 当DOM加载完成后初始化设置应用
document.addEventListener('DOMContentLoaded', () => {
    new SettingsApp();
});
📄 app/static/js/utils/api.js
// app/static/js/utils/api.js
class ApiClient {
    constructor() {
        this.baseURL = '/api';
    }

    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers,
            },
            ...options,
        };

        if (config.body && typeof config.body === 'object') {
            config.body = JSON.stringify(config.body);
        }

        try {
            const response = await fetch(url, config);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('API request failed:', error);
            throw error;
        }
    }

    async chat(message) {
        return this.request('/chat', {
            method: 'POST',
            body: { message }
        });
    }

    async getWeather(city) {
        return this.request('/weather', {
            method: 'POST',
            body: { city }
        });
    }

    async healthCheck() {
        return this.request('/health');
    }
}

// 创建全局API客户端实例
const api = new ApiClient();

📄 app/api/endpoints.py
# app/api/endpoints.py
from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest, ChatResponse, WeatherRequest, WeatherResponse, HealthResponse
from app.agents.weather_agent import main_agent  # 更新导入为 main_agent
from app.services.weather_service import weather_service

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """智能体对话端点（现在支持天气和搜索）"""
    try:
        response = await main_agent.run(request.message)
        return ChatResponse(response=response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理请求时出错: {str(e)}")

@router.post("/weather", response_model=WeatherResponse)
async def weather_endpoint(request: WeatherRequest):
    """直接天气查询端点"""
    try:
        # 获取城市信息
        city_info = weather_service.get_city_info(request.city)
        if "error" in city_info:
            return WeatherResponse(city=request.city, error=city_info["error"])
        
        # 获取天气信息
        weather_data = weather_service.get_current_weather(city_info["id"])
        if "error" in weather_data:
            return WeatherResponse(city=request.city, error=weather_data["error"])
        
        return WeatherResponse(
            city=city_info["name"],
            temperature=weather_data["temperature"],
            description=weather_data["description"],
            humidity=weather_data["humidity"],
            wind=weather_data["wind"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询天气时出错: {str(e)}")

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """健康检查端点"""
    return HealthResponse(status="healthy", service="Weather & Search Agent API")
📄 main.py
# app/main.py
import sys
import os

# 将项目根目录添加到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.insert(0, project_root)

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.api.endpoints import router
from app.core.config import settings



# 创建FastAPI应用
app = FastAPI(
    title="智能天气助手API",
    description="基于LangChain和智谱AI的智能天气查询系统",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 挂载API路由
app.include_router(router, prefix="/api")

# 挂载静态文件
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/")
async def read_index():
    """返回聊天页面"""
    return FileResponse('app/static/html/index.html')

@app.get("/settings")
async def read_settings():
    """返回设置页面"""
    return FileResponse('app/static/html/settings.html')

@app.get("/info")
async def api_info():
    """API信息端点"""
    return {
        "name": "智能天气助手API",
        "version": "1.0.0",
        "description": "基于LangChain和智谱AI的天气查询系统",
        "endpoints": {
            "chat": "/api/chat",
            "weather": "/api/weather", 
            "health": "/api/health",
            "docs": "/docs"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)