// app/static/js/utils/api.js
// Version: 1.0
// Updated: 2024-01-01
class ApiClient {
    constructor() {
        // API基础URL - 使用v1版本API
        this.baseURL = '/api/v1';
    }

    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        
        // 获取存储的API密钥
        const settings = storage.get('app_settings', {});
        const apiKey = settings.apiKey;

        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...(apiKey && { 'Authorization': `Bearer ${apiKey}` }),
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

    /**
     * 流式聊天 — 使用 SSE (Server-Sent Events) 逐 token 返回
     * 返回一个异步可迭代对象，每次 yield 一个事件对象
     */
    async *chatStream(message) {
        const url = `${this.baseURL}/chat`;
        const settings = storage.get('app_settings', {});
        const apiKey = settings.apiKey;

        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                ...(apiKey && { 'Authorization': `Bearer ${apiKey}` }),
            },
            body: JSON.stringify({ message }),
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';

        try {
            while (true) {
                const { done, value } = await reader.read();
                if (done) break;

                buffer += decoder.decode(value, { stream: true });
                // SSE 事件以 \n\n 分隔
                const lines = buffer.split('\n\n');
                buffer = lines.pop() || ''; // 最后一个可能不完整

                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        try {
                            const event = JSON.parse(line.slice(6));
                            yield event;
                            if (event.type === 'done' || event.type === 'error') {
                                return;
                            }
                        } catch (e) {
                            // 跳过解析失败的行
                        }
                    }
                }
            }
        } finally {
            reader.releaseLock();
        }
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

// 创建API客户端实例
const api = new ApiClient();