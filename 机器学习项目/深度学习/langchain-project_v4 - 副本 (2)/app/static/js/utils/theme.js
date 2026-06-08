// app/static/js/utils/theme.js
class ThemeManager {
    constructor() {
        // 从全局设置管理器获取主题设置
        this.settings = settingsManager.getAll();
        this.currentTheme = this.settings.theme || 'light';
        this.init();
    }

    init() {
        this.applyTheme(this.currentTheme);
        this.setupEventListeners();
        
        // 监听设置变化（同标签页 + 跨标签页）
        window.addEventListener('settings-changed', (e) => {
            this.settings = e.detail;
            this.currentTheme = this.settings.theme || 'light';
            this.applyTheme(this.currentTheme);
        });
        window.addEventListener('storage', (e) => {
            if (e.key === 'ai_assistant_app_settings') {
                this.settings = settingsManager.getAll();
                this.currentTheme = this.settings.theme || 'light';
                this.applyTheme(this.currentTheme);
            }
        });
    }

    applyTheme(theme) {
        if (!theme) return;
        
        if (theme === 'auto') {
            const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
            document.documentElement.setAttribute('data-theme', isDark ? 'dark' : 'light');
        } else {
            document.documentElement.setAttribute('data-theme', theme);
        }
        
        this.updateThemeIcon(theme);
        this.currentTheme = theme;
    }

    updateThemeIcon(theme) {
        const themeIcon = document.querySelector('.theme-icon');
        if (themeIcon) {
            themeIcon.textContent = theme === 'light' ? '🌙' : '☀️';
        }
    }

    toggleTheme() {
        // 获取当前设置
        const settings = settingsManager.getAll();
        let newTheme;
        
        if (settings.theme === 'auto') {
            // 如果当前是自动模式，切换为固定模式（根据系统当前主题）
            const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
            newTheme = isDark ? 'light' : 'dark';
        } else {
            // 在亮色和暗色之间切换
            newTheme = settings.theme === 'light' ? 'dark' : 'light';
        }
        
        // 保存新主题设置
        settingsManager.saveSettings({ theme: newTheme });
        this.applyTheme(newTheme);
    }

    setupEventListeners() {
        const themeToggle = document.getElementById('theme-toggle');
        if (themeToggle) {
            themeToggle.addEventListener('click', () => this.toggleTheme());
        }
    }

    getCurrentTheme() {
        return this.currentTheme;
    }
}

// 在DOM加载完成后初始化主题管理器
document.addEventListener('DOMContentLoaded', () => {
    // 创建全局主题管理器实例
    window.themeManager = new ThemeManager();
});