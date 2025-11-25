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