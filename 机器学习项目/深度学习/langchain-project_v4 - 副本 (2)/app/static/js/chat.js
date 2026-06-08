// app/static/js/chat.js
class ChatApp {
    constructor() {
        this.messagesContainer = document.getElementById('chat-messages');
        this.messageInput = document.getElementById('message-input');
        this.sendButton = document.getElementById('send-button');
        this.typingIndicator = document.getElementById('typing-indicator');
        
        // 从全局设置管理器获取设置
        this.settings = settingsManager.getAll();
        this.enterBehavior = this.settings.enterBehavior || 'send';
        
        this.init();
    }

    init() {
        // 应用全局设置
        this.applyGlobalSettings();
        
        this.setupEventListeners();
        this.loadChatHistory();
        this.setupExampleButtons();
    }

    // 应用全局设置
    applyGlobalSettings() {
        // 应用主题设置
        settingsManager.applySettings();
    }

    setupEventListeners() {
        // 发送按钮点击事件
        if (this.sendButton) {
            this.sendButton.addEventListener('click', () => this.sendMessage());
        }
        
        // 输入框事件
        if (this.messageInput) {
            this.messageInput.addEventListener('input', () => this.updateSendButton());
            this.messageInput.addEventListener('keydown', (e) => this.handleKeydown(e));
            
            // 自动调整输入框高度
            this.messageInput.addEventListener('input', () => this.autoResizeTextarea());
        }
        
        // 清除对话按钮
        const clearChatBtn = document.getElementById('clear-chat-btn');
        if (clearChatBtn) {
            clearChatBtn.addEventListener('click', (e) => {
                e.preventDefault();
                this.clearChat();
            });
        }

        // 监听设置变化（同标签页 + 跨标签页）
        window.addEventListener('settings-changed', (e) => {
            this.settings = e.detail;
            this.enterBehavior = this.settings.enterBehavior || 'send';
        });
        window.addEventListener('storage', (e) => {
            if (e.key === 'ai_assistant_app_settings') {
                this.settings = settingsManager.getAll();
                this.enterBehavior = this.settings.enterBehavior || 'send';
            }
        });
    }

    setupExampleButtons() {
        // 侧边栏折叠分类
        document.querySelectorAll('.category-toggle').forEach(toggle => {
            toggle.addEventListener('click', () => {
                const category = toggle.closest('.example-category');
                if (category) {
                    category.classList.toggle('open');
                }
            });
        });

        // 示例按钮 + 能力卡片：点击发送对应查询
        document.querySelectorAll('.example-btn, .capability-card').forEach(el => {
            el.addEventListener('click', (e) => {
                const query = e.currentTarget?.getAttribute('data-query');
                if (query) {
                    this.sendMessage(query);
                }
            });
        });
    }

    autoResizeTextarea() {
        if (this.messageInput) {
            this.messageInput.style.height = 'auto';
            this.messageInput.style.height = (this.messageInput.scrollHeight) + 'px';
        }
    }

    handleKeydown(e) {
        if (e.key === 'Enter') {
            // 根据设置决定回车键行为
            if (this.enterBehavior === 'newline' && !e.shiftKey) {
                // 如果设置为换行，直接插入换行
                return;
            } else if (this.enterBehavior === 'send' && e.shiftKey) {
                // 如果设置为发送，但按了Shift，则换行
                return;
            } else if (this.enterBehavior === 'send' && !e.shiftKey) {
                // 如果设置为发送且未按Shift，则发送消息
                e.preventDefault();
                this.sendMessage();
            } else if (this.enterBehavior === 'newline' && e.shiftKey) {
                // 如果设置为换行且按了Shift，则发送消息
                e.preventDefault();
                this.sendMessage();
            }
        }
    }

    updateSendButton() {
        if (this.sendButton && this.messageInput) {
            this.sendButton.disabled = !this.messageInput.value.trim();
        }
    }

    async sendMessage(message = null) {
        const text = message || (this.messageInput ? this.messageInput.value.trim() : '');

        if (!text) return;

        // 清空输入框
        if (this.messageInput) {
            this.messageInput.value = '';
            this.messageInput.style.height = 'auto';
        }

        // 禁用发送按钮
        if (this.sendButton) {
            this.sendButton.disabled = true;
        }

        // 添加用户消息
        this.addMessage('user', text);

        // 创建空的 AI 消息气泡（用于流式追加）
        const botMsgEl = this.createStreamingMessage();
        if (this.messagesContainer) {
            this.messagesContainer.appendChild(botMsgEl);
        }

        // 隐藏欢迎消息
        const welcomeMsg = document.querySelector('.welcome-message');
        if (welcomeMsg) {
            welcomeMsg.style.display = 'none';
        }

        let fullContent = '';
        let hasError = false;

        try {
            for await (const event of api.chatStream(text)) {
                switch (event.type) {
                    case 'token':
                        fullContent += event.content;
                        this.updateStreamingMessage(botMsgEl, fullContent);
                        break;

                    case 'tool_start':
                        this.showToolStatus(botMsgEl, `🔧 正在调用 ${event.tool}...`);
                        break;

                    case 'tool_end':
                        this.hideToolStatus(botMsgEl);
                        break;

                    case 'error':
                        hasError = true;
                        this.updateStreamingMessage(botMsgEl,
                            event.content || '抱歉，处理请求时出现了问题。');
                        break;

                    case 'done':
                        // 流结束
                        break;
                }
                this.scrollToBottom();
            }
        } catch (error) {
            console.error('Chat stream error:', error);
            if (!fullContent) {
                this.updateStreamingMessage(botMsgEl,
                    '抱歉，我在处理您的请求时遇到了问题。请稍后再试。');
            }
        } finally {
            // 移除流式光标
            botMsgEl.classList.remove('streaming');
            this.hideToolStatus(botMsgEl);

            // 保存到历史记录
            if (fullContent && !hasError) {
                this.saveChatHistory();
            }

            // 重新启用发送按钮
            if (this.sendButton) {
                this.sendButton.disabled = false;
            }

            // 重新聚焦输入框
            if (this.messageInput) {
                this.messageInput.focus();
            }
        }
    }

    /**
     * 创建用于流式追加的空 AI 消息元素
     */
    createStreamingMessage() {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message bot-message streaming';

        const timestamp = new Date().toLocaleTimeString('zh-CN', {
            hour: '2-digit', minute: '2-digit'
        });

        messageDiv.innerHTML = `
            <div class="message-avatar">🤖</div>
            <div class="message-content">
                <div class="message-text"><span class="stream-cursor">▌</span></div>
                <div class="message-time">${timestamp}</div>
                <div class="tool-status" style="display:none;"></div>
            </div>
        `;

        return messageDiv;
    }

    /**
     * 更新流式消息内容（格式化 Markdown + 追加光标）
     */
    updateStreamingMessage(msgEl, rawContent) {
        const textEl = msgEl.querySelector('.message-text');
        if (textEl) {
            textEl.innerHTML = this.formatMessage(rawContent)
                + '<span class="stream-cursor">▌</span>';
        }
    }

    /**
     * 在消息气泡中显示工具调用状态
     */
    showToolStatus(msgEl, statusText) {
        const statusEl = msgEl.querySelector('.tool-status');
        if (statusEl) {
            statusEl.textContent = statusText;
            statusEl.style.display = 'block';
        }
    }

    /**
     * 隐藏工具调用状态
     */
    hideToolStatus(msgEl) {
        const statusEl = msgEl.querySelector('.tool-status');
        if (statusEl) {
            statusEl.style.display = 'none';
        }
    }

    addMessage(sender, content) {
        // 首次发送消息时隐藏欢迎消息
        const welcomeMsg = document.querySelector('.welcome-message');
        if (welcomeMsg) {
            welcomeMsg.style.display = 'none';
        }

        const messageElement = this.createMessageElement(sender, content);
        if (this.messagesContainer) {
            this.messagesContainer.appendChild(messageElement);
            this.scrollToBottom();
        }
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
        // 先进行 HTML 转义（安全）
        let text = content
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;');

        // === 保护数学公式块，防止被 marked 误处理 ===
        const mathBlocks = [];
        // $$...$$ 块级公式
        text = text.replace(/\$\$([\s\S]*?)\$\$/g, (_, formula) => {
            mathBlocks.push({ type: 'block', formula: formula.trim() });
            return `@@MATH_BLOCK_${mathBlocks.length - 1}@@`;
        });
        // $...$ 行内公式
        text = text.replace(/\$(.+?)\$/g, (_, formula) => {
            mathBlocks.push({ type: 'inline', formula: formula.trim() });
            return `@@MATH_INLINE_${mathBlocks.length - 1}@@`;
        });

        // === 使用 marked.js 渲染标准 Markdown ===
        let html;
        if (typeof marked !== 'undefined') {
            marked.setOptions({ breaks: true, gfm: true });
            html = marked.parse(text);
        } else {
            // fallback: 基本换行处理
            html = text.replace(/\n/g, '<br>');
        }

        // === 恢复数学公式并用 KaTeX 渲染 ===
        html = html.replace(/@@MATH_BLOCK_(\d+)@@/g, (_, idx) => {
            const m = mathBlocks[parseInt(idx)];
            if (typeof katex !== 'undefined') {
                try {
                    return katex.renderToString(m.formula, { displayMode: true, throwOnError: false });
                } catch (e) {
                    return `<pre class="math-block">${m.formula}</pre>`;
                }
            }
            return `<pre class="math-block">${m.formula}</pre>`;
        });

        html = html.replace(/@@MATH_INLINE_(\d+)@@/g, (_, idx) => {
            const m = mathBlocks[parseInt(idx)];
            if (typeof katex !== 'undefined') {
                try {
                    return katex.renderToString(m.formula, { displayMode: false, throwOnError: false });
                } catch (e) {
                    return `<code class="math-inline">${m.formula}</code>`;
                }
            }
            return `<code class="math-inline">${m.formula}</code>`;
        });

        return html;
    }

    showTypingIndicator() {
        if (this.typingIndicator) {
            this.typingIndicator.style.display = 'flex';
            this.scrollToBottom();
        }
    }

    hideTypingIndicator() {
        if (this.typingIndicator) {
            this.typingIndicator.style.display = 'none';
        }
    }

    scrollToBottom() {
        // 检查是否启用自动滚动
        if (this.settings.autoScroll !== false && this.messagesContainer) {
            this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
        }
    }

    saveChatHistory() {
        if (!storage || !settingsManager) return;
        
        // 获取设置中的历史记录限制
        const settings = settingsManager.getAll();
        const saveHistory = settings.saveHistory !== false;
        
        if (!saveHistory) {
            // 如果不保存历史记录，清除现有历史
            storage.remove('chat_history');
            return;
        }
        
        const historyLimit = settings.historyLimit || 50;
        
        // 保存最近的消息
        const messages = Array.from(this.messagesContainer.querySelectorAll('.message'))
            .slice(-historyLimit) // 根据设置限制消息数量
            .map(msg => {
                // 跳过欢迎消息或没有 message-text 元素的消息
                const textElement = msg.querySelector('.message-text');
                if (!textElement) return null; // 返回 null 然后过滤掉
                
                return {
                    sender: msg.classList.contains('user-message') ? 'user' : 'bot',
                    content: textElement.textContent,
                    time: msg.querySelector('.message-time').textContent
                };
            })
            .filter(msg => msg !== null); // 过滤掉 null 值
        
        storage.set('chat_history', messages);
    }
    
    loadChatHistory() {
        if (!storage || !this.messagesContainer) return;

        // 检查是否启用了历史记录保存
        const settings = settingsManager.getAll();
        const saveHistory = settings.saveHistory !== false;

        if (!saveHistory) {
            return;
        }

        const history = storage.get('chat_history', []);
        history.forEach(msg => {
            this.addMessage(msg.sender, msg.content);
        });
    }

    clearChat() {
        if (!this.messagesContainer) return;
        this.messagesContainer.innerHTML = '';
        storage.remove('chat_history');
        // 恢复欢迎消息
        const welcomeMsg = document.querySelector('.welcome-message');
        if (welcomeMsg) {
            welcomeMsg.style.display = '';
        }
    }

    // 更新回车键行为设置
    updateEnterBehavior(behavior) {
        this.enterBehavior = behavior;
    }
}

// 初始化聊天应用
document.addEventListener('DOMContentLoaded', () => {
    try {
        window.chatApp = new ChatApp();
    } catch (error) {
        console.error('Failed to initialize ChatApp:', error);
    }
});