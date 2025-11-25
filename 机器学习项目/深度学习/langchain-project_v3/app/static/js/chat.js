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
        
        // 监听设置变化
        window.addEventListener('storage', (e) => {
            if (e.key === 'ai_assistant_app_settings') {
                this.settings = settingsManager.getAll();
                this.enterBehavior = this.settings.enterBehavior || 'send';
            }
        });
    }

    setupExampleButtons() {
        // 为所有示例按钮添加点击事件
        document.querySelectorAll('.example-btn').forEach(button => {
            if (button) {
                button.addEventListener('click', (e) => {
                    const query = e.target?.getAttribute('data-query');
                    if (query) {
                        this.sendMessage(query);
                    }
                });
            }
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
        
        // 显示加载指示器
        this.showTypingIndicator();
        
        try {
            // 发送到API
            const response = await api.chat(text);
            
            // 隐藏加载指示器
            this.hideTypingIndicator();
            
            // 添加AI回复
            this.addMessage('bot', response.response);
            
            // 保存到历史记录
            this.saveChatHistory();
            
        } catch (error) {
            this.hideTypingIndicator();
            console.error('Chat error:', error);
            this.addMessage('bot', '抱歉，我在处理您的请求时遇到了问题。请稍后再试。');
        } finally {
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

    addMessage(sender, content) {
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
        // 简单的文本格式化
        return content
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/\n/g, '<br>');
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