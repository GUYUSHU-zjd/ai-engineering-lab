// app/static/js/utils/settingsManager.js
// 全局设置管理器，确保设置在所有页面间共享

class SettingsManager {
    constructor() {
        this.settings = this.loadSettings();
        this.applySettings();
        this.setupStorageListener();
        this.setupSystemThemeListener();
    }

    // 获取默认设置
    getDefaultSettings() {
        return {
            theme: 'auto',
            primaryColor: '#3b82f6',
            background: 'default',
            autoScroll: true,
            enterBehavior: 'send',
            fontSize: 16,
            componentOpacity: 100,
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

    // 应用设置
    applySettings() {
        // 应用主题
        const theme = this.settings.theme || 'auto';
        if (theme === 'auto') {
            const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
            document.documentElement.setAttribute('data-theme', isDark ? 'dark' : 'light');
        } else {
            document.documentElement.setAttribute('data-theme', theme);
        }

        // 应用主题颜色 — 同步更新 tokens.css 变量体系
        const color = this.settings.primaryColor || '#6366f1';
        document.documentElement.style.setProperty('--color-primary', color);
        document.documentElement.style.setProperty('--color-primary-light', this.shadeColor(color, 20));
        document.documentElement.style.setProperty('--color-primary-dark', this.shadeColor(color, -20));
        // 更新所有使用主色的渐变
        document.documentElement.style.setProperty('--gradient-brand', `linear-gradient(135deg, ${color} 0%, var(--color-accent) 100%)`);
        document.documentElement.style.setProperty('--gradient-brand-hover', `linear-gradient(135deg, ${this.shadeColor(color, -15)} 0%, var(--color-accent) 100%)`);
        document.documentElement.style.setProperty('--gradient-message-user', `linear-gradient(135deg, ${color} 0%, var(--color-accent) 100%)`);

        // 应用背景样式
        const background = this.settings.background;
        if (background !== undefined) {
            document.documentElement.setAttribute('data-background', background);
        } else {
            document.documentElement.removeAttribute('data-background');
        }

        // 应用字体大小
        const fontSize = this.settings.fontSize;
        if (fontSize !== undefined) {
            if (typeof fontSize === 'number') {
                // 使用CSS变量而不是直接设置font-size，确保影响整个文档
                document.documentElement.style.setProperty('--default-font-size', fontSize + 'px');
                
                // 根据字体大小设置相应的字体大小变量
                this.updateFontSizeVariables(fontSize);
                
                // 更新设置页面的预览区域（如果存在）
                const fontSizePreview = document.getElementById('font-size-preview');
                if (fontSizePreview) {
                    fontSizePreview.style.fontSize = fontSize + 'px';
                }
            } else {
                // 兼容旧的设置值
                let fontSizeValue;
                switch (fontSize) {
                    case 'small': fontSizeValue = 14; break;
                    case 'large': fontSizeValue = 18; break;
                    case 'medium':
                    default: fontSizeValue = 16; break;
                }
                document.documentElement.style.setProperty('--default-font-size', fontSizeValue + 'px');
                
                // 根据字体大小设置相应的字体大小变量
                this.updateFontSizeVariables(fontSizeValue);
                
                // 更新设置页面的预览区域（如果存在）
                const fontSizePreview = document.getElementById('font-size-preview');
                if (fontSizePreview) {
                    fontSizePreview.style.fontSize = fontSizeValue + 'px';
                }
            }
        } else {
            // 如果字体大小设置无效，则使用默认值
            document.documentElement.style.setProperty('--default-font-size', '16px');
            
            // 根据字体大小设置相应的字体大小变量
            this.updateFontSizeVariables(16);
            
            // 更新设置页面的预览区域（如果存在）
            const fontSizePreview = document.getElementById('font-size-preview');
            if (fontSizePreview) {
                fontSizePreview.style.fontSize = '16px';
            }
        }
        
        // 应用组件背景透明度
        const componentOpacity = this.settings.componentOpacity;
        const opacityValue = (componentOpacity !== undefined) ? componentOpacity / 100 : 1;
        document.documentElement.style.setProperty('--component-bg-opacity', opacityValue);
        // 对主容器应用整体透明度
        document.querySelectorAll('.sidebar, .chat-area, .settings-content, .settings-sidebar, .models-content, .models-sidebar').forEach(el => {
            el.style.opacity = opacityValue;
        });
    }

    // 根据基础字体大小更新所有字体大小变量
    updateFontSizeVariables(baseFontSize) {
        // 计算相对字体大小
        const smSize = baseFontSize * 0.875;  // 0.875rem 相对于 1rem
        const baseSize = baseFontSize;        // 1rem
        const mdSize = baseFontSize * 1.125;  // 1.125rem 相对于 1rem
        const lgSize = baseFontSize * 1.25;   // 1.25rem 相对于 1rem
        const xlSize = baseFontSize * 1.5;    // 1.5rem 相对于 1rem
        
        // 更新所有字体大小变量
        document.documentElement.style.setProperty('--font-size-sm', smSize + 'px');
        document.documentElement.style.setProperty('--font-size-base', baseSize + 'px');
        document.documentElement.style.setProperty('--font-size-md', mdSize + 'px');
        document.documentElement.style.setProperty('--font-size-lg', lgSize + 'px');
        document.documentElement.style.setProperty('--font-size-xl', xlSize + 'px');
    }

    // 颜色变暗/变亮函数
    shadeColor(color, percent) {
        let R = parseInt(color.substring(1, 3), 16);
        let G = parseInt(color.substring(3, 5), 16);
        let B = parseInt(color.substring(5, 7), 16);

        R = Math.min(255, Math.max(0, R + R * percent / 100));
        G = Math.min(255, Math.max(0, G + G * percent / 100));
        B = Math.min(255, Math.max(0, B + B * percent / 100));

        const RR = Math.round(R).toString(16).padStart(2, '0');
        const GG = Math.round(G).toString(16).padStart(2, '0');
        const BB = Math.round(B).toString(16).padStart(2, '0');

        return `#${RR}${GG}${BB}`;
    }

    // 获取设置值
    get(key) {
        return this.settings[key];
    }

    // 获取所有设置
    getAll() {
        return this.settings;
    }

    // 监听存储变化（跨标签页同步）
    setupStorageListener() {
        window.addEventListener('storage', (e) => {
            if (e.key === 'ai_assistant_app_settings') {
                this.settings = this.loadSettings();
                this.applySettings();
            }
        });
    }

    // 监听系统主题变化（"auto" 模式下跟随系统自动切换）
    setupSystemThemeListener() {
        const darkModeQuery = window.matchMedia('(prefers-color-scheme: dark)');
        darkModeQuery.addEventListener('change', () => {
            if (this.settings.theme === 'auto') {
                document.documentElement.setAttribute('data-theme',
                    darkModeQuery.matches ? 'dark' : 'light');
                this._notifySettingsChanged();
            }
        });
    }

    // 保存设置时派发自定义事件（同标签页同步）
    saveSettings(newSettings) {
        try {
            this.settings = { ...this.settings, ...newSettings };
            storage.set('app_settings', this.settings);
            this.applySettings();
            this._notifySettingsChanged();
            return true;
        } catch (error) {
            console.error('Error saving settings:', error);
            return false;
        }
    }

    // 通知同页面其他组件设置已变更
    _notifySettingsChanged() {
        window.dispatchEvent(new CustomEvent('settings-changed', {
            detail: this.settings
        }));
    }
}

// 创建全局实例
const settingsManager = new SettingsManager();