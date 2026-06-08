/**
 * API 集成示例代码 (JavaScript)
 * 
 * 本文件提供了JavaScript的API集成示例，展示如何在前端或其他Node.js项目中调用本系统的API服务。
 */

class WeatherAgentClient {
    /**
     * 智能天气助手 API 客户端
     * 
     * 该客户端提供了对智能天气助手 API 的完整封装，支持所有核心功能：
     * 1. 智能对话（聊天）
     * 2. 直接天气查询
     * 3. 健康检查
     */
    
    /**
     * 初始化客户端
     * @param {string} baseUrl - API服务的基础URL
     */
    constructor(baseUrl = "http://localhost:8000") {
        this.baseUrl = baseUrl.replace(/\/$/, ''); // 移除末尾的斜杠
        this.apiVersion = "v1";
        this.apiPrefix = `/api/${this.apiVersion}`;
    }
    
    /**
     * 与智能代理对话
     * @param {string} message - 用户发送的消息
     * @param {number} timeout - 请求超时时间（毫秒）
     * @returns {Promise<string>} 智能代理的回复
     */
    async chat(message, timeout = 30000) {
        const url = `${this.baseUrl}${this.apiPrefix}/chat`;
        const payload = { message };
        
        try {
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), timeout);
            
            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(payload),
                signal: controller.signal
            });
            
            clearTimeout(timeoutId);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            
            if (!data.response) {
                throw new Error("Invalid response format");
            }
            
            return data.response;
            
        } catch (error) {
            if (error.name === 'AbortError') {
                throw new Error('Request timeout');
            }
            throw new Error(`Failed to send chat request: ${error.message}`);
        }
    }
    
    /**
     * 获取指定城市的天气信息
     * @param {string} city - 城市名称
     * @param {number} timeout - 请求超时时间（毫秒）
     * @returns {Promise<Object>} 天气信息对象
     */
    async getWeather(city, timeout = 30000) {
        const url = `${this.baseUrl}${this.apiPrefix}/weather`;
        const payload = { city };
        
        try {
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), timeout);
            
            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(payload),
                signal: controller.signal
            });
            
            clearTimeout(timeoutId);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            return await response.json();
            
        } catch (error) {
            if (error.name === 'AbortError') {
                throw new Error('Request timeout');
            }
            throw new Error(`Failed to get weather data: ${error.message}`);
        }
    }
    
    /**
     * 检查API服务健康状态
     * @returns {Promise<Object>} 健康状态信息
     */
    async healthCheck() {
        const url = `${this.baseUrl}${this.apiPrefix}/health`;
        
        try {
            const response = await fetch(url, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            return await response.json();
            
        } catch (error) {
            throw new Error(`Failed to check health status: ${error.message}`);
        }
    }
    
    /**
     * 获取API基本信息
     * @returns {Promise<Object>} API信息
     */
    async getApiInfo() {
        const url = `${this.baseUrl}/info`;
        
        try {
            const response = await fetch(url, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            return await response.json();
            
        } catch (error) {
            throw new Error(`Failed to get API info: ${error.message}`);
        }
    }
}

// 使用示例
async function runExamples() {
    // 创建客户端实例
    const client = new WeatherAgentClient("http://localhost:8000");
    
    // 示例1: 智能对话
    console.log("=== 智能对话示例 ===");
    try {
        const response = await client.chat("北京天气怎么样？");
        console.log(`智能代理回复: ${response}`);
    } catch (error) {
        console.error(`对话失败: ${error.message}`);
    }
    
    // 示例2: 直接天气查询
    console.log("\n=== 天气查询示例 ===");
    try {
        const weather = await client.getWeather("上海");
        if (weather.error) {
            console.log(`查询失败: ${weather.error}`);
        } else {
            console.log(`城市: ${weather.city}`);
            console.log(`温度: ${weather.temperature}°C`);
            console.log(`天气: ${weather.description}`);
            console.log(`湿度: ${weather.humidity}%`);
            console.log(`风力: ${weather.wind}`);
        }
    } catch (error) {
        console.error(`天气查询失败: ${error.message}`);
    }
    
    // 示例3: 健康检查
    console.log("\n=== 健康检查示例 ===");
    try {
        const health = await client.healthCheck();
        console.log(`服务状态: ${health.status}`);
        console.log(`服务名称: ${health.service}`);
    } catch (error) {
        console.error(`健康检查失败: ${error.message}`);
    }
    
    // 示例4: API信息查询
    console.log("\n=== API信息示例 ===");
    try {
        const info = await client.getApiInfo();
        console.log(`API名称: ${info.name}`);
        console.log(`API版本: ${info.version}`);
        console.log(`支持的版本: ${Object.keys(info.api_versions)}`);
    } catch (error) {
        console.error(`获取API信息失败: ${error.message}`);
    }
}

// 如果在Node.js环境中运行，执行示例
if (typeof window === 'undefined') {
    runExamples();
}

// 导出客户端类供其他模块使用
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { WeatherAgentClient };
}