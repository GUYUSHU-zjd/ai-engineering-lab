// app/static/js/utils/settingsManager.js
// 全局设置管理器，确保设置在所有页面间共享

class SettingsManager {
    constructor() {
        this.settings = this.loadSettings();
        this.applySettings();
        this.setupStorageListener();
    }

    // 获取默认设置
    getDefaultSettings() {
        return {
            theme: 'auto',
            primaryColor: '#3b82f6',
            background: 'default',
            messageSound: 'none',
            autoScroll: true,
            enterBehavior: 'send',
            fontSize: 'medium',
            saveHistory: true,
            dataCollection: false,
            apiKey: '',
            historyLimit: 50
        };
    }

    // 加载设置
    loadSettings() {
        try {
            const storedSettings = storage.get('app_settings');
            if (storedSettings) {
                return { ...this.getDefaultSettings(), ...storedSettings };
            }
        } catch (error) {
            console.error('Error loading settings:', error);
        }
        return this.getDefaultSettings();
    }

    // 保存设置
    saveSettings(newSettings) {
        try {
            this.settings = { ...this.settings, ...newSettings };
            storage.set('app_settings', this.settings);
            this.applySettings();
            return true;
        } catch (error) {
            console.error('Error saving settings:', error);
            return false;
        }
    }

    // 应用设置到页面
    applySettings() {
        // 应用主题
        this.applyTheme();
        
        // 应用字体大小
        this.applyFontSize();
        
        // 应用背景样式
        this.applyBackground();
        
        // 应用主题颜色
        this.applyPrimaryColor();
    }

    // 应用主题
    applyTheme() {
        const theme = this.settings.theme;
        if (!theme) return;

        if (theme === 'auto') {
            const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
            document.documentElement.setAttribute('data-theme', isDark ? 'dark' : 'light');
        } else {
            document.documentElement.setAttribute('data-theme', theme);
        }
    }

    // 应用字体大小
    applyFontSize() {
        const fontSize = this.settings.fontSize;
        if (fontSize) {
            document.documentElement.setAttribute('data-font-size', fontSize);
        }
    }

    // 应用背景样式
    applyBackground() {
        const background = this.settings.background;
        if (background) {
            document.documentElement.setAttribute('data-background', background);
        }
    }

    // 应用主题颜色
    applyPrimaryColor() {
        const color = this.settings.primaryColor;
        if (color) {
            document.documentElement.style.setProperty('--primary-color', color);
            // 计算深色版本
            document.documentElement.style.setProperty('--primary-color-dark', this.shadeColor(color, -20));
        }
    }

    // 辅助函数：调整颜色亮度
    shadeColor(color, percent) {
        let R = parseInt(color.substring(1, 3), 16);
        let G = parseInt(color.substring(3, 5), 16);
        let B = parseInt(color.substring(5, 7), 16);

        R = Math.floor(R * (100 + percent) / 100);
        G = Math.floor(G * (100 + percent) / 100);
        B = Math.floor(B * (100 + percent) / 100);

        R = (R < 255) ? R : 255;
        G = (G < 255) ? G : 255;
        B = (B < 255) ? B : 255;

        R = Math.round(R);
        G = Math.round(G);
        B = Math.round(B);

        const RR = ((R.toString(16).length === 1) ? "0" + R.toString(16) : R.toString(16));
        const GG = ((G.toString(16).length === 1) ? "0" + G.toString(16) : G.toString(16));
        const BB = ((B.toString(16).length === 1) ? "0" + B.toString(16) : B.toString(16));

        return "#" + RR + GG + BB;
    }

    // 获取设置值
    get(key) {
        return this.settings[key];
    }

    // 获取所有设置
    getAll() {
        return this.settings;
    }

    // 监听存储变化事件
    setupStorageListener() {
        window.addEventListener('storage', (e) => {
            if (e.key === 'ai_assistant_app_settings') {
                this.settings = this.loadSettings();
                this.applySettings();
            }
        });
    }
}

// 在DOM加载完成后创建全局设置管理器实例
document.addEventListener('DOMContentLoaded', () => {
    // 创建全局设置管理器实例
    window.settingsManager = new SettingsManager();
});