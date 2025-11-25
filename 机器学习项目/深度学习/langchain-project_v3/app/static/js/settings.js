// app/static/js/settings.js
class SettingsApp {
    constructor() {
        this.currentSection = 'appearance';
        this.settings = settingsManager.getAll();
        this.fontSizeLabels = {
            10: '很小',
            11: '较小',
            12: '小',
            13: '偏小',
            14: '稍小',
            15: '中等偏小',
            16: '中等',
            17: '中等偏大',
            18: '稍大',
            19: '偏大',
            20: '大',
            21: '较大',
            22: '很大',
            23: '非常大',
            24: '极大'
        };
        this.init();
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
            if (item) {
                item.addEventListener('click', (e) => {
                    const section = e.target.getAttribute('data-section');
                    this.showSection(section);
                });
            }
        });
    }

    showSection(sectionName) {
        // 隐藏所有部分
        document.querySelectorAll('.settings-section').forEach(section => {
            if (section) {
                section.classList.remove('active');
            }
        });

        // 显示指定部分
        const targetSection = document.getElementById(sectionName);
        if (targetSection) {
            targetSection.classList.add('active');
        }

        // 更新导航项激活状态
        document.querySelectorAll('.nav-item').forEach(item => {
            if (item) {
                item.classList.remove('active');
            }
        });

        const activeNavItem = document.querySelector(`[data-section="${sectionName}"]`);
        if (activeNavItem) {
            activeNavItem.classList.add('active');
        }

        this.currentSection = sectionName;
    }

    loadSettings() {
        // 字体大小标签扩展（已移至构造函数中统一管理）

        // 主题设置
        const themeSelect = document.getElementById('theme-select');
        if (themeSelect) {
            themeSelect.value = this.settings.theme || 'auto';
        }
        
        const primaryColor = document.getElementById('primary-color');
        if (primaryColor) {
            primaryColor.value = this.settings.primaryColor || '#3b82f6';
        }
        
        const backgroundSelect = document.getElementById('background-select');
        if (backgroundSelect) {
            backgroundSelect.value = this.settings.background || 'default';
        }
        
        // 聊天设置
        const messageSound = document.getElementById('message-sound');
        if (messageSound) {
            messageSound.value = this.settings.messageSound || 'none';
        }
        
        const autoScroll = document.getElementById('auto-scroll');
        if (autoScroll) {
            autoScroll.checked = this.settings.autoScroll !== false; // 默认为true
        }
        
        const enterBehavior = document.getElementById('enter-behavior');
        if (enterBehavior) {
            enterBehavior.value = this.settings.enterBehavior || 'send';
        }
        
        const fontSize = document.getElementById('font-size');
        const fontSizeValue = document.getElementById('font-size-value');
        const fontSizePreview = document.getElementById('font-size-preview');
        if (fontSize) {
            // 限制字体大小在10-24px范围内
            let fontSizeSetting = this.settings.fontSize || 16;
            if (typeof fontSizeSetting === 'string') {
                // 兼容旧的设置值
                switch (fontSizeSetting) {
                    case 'small': fontSizeSetting = 14; break;
                    case 'large': fontSizeSetting = 18; break;
                    case 'medium':
                    default: fontSizeSetting = 16; break;
                }
            }
            
            if (fontSizeSetting < 10) fontSizeSetting = 10;
            if (fontSizeSetting > 24) fontSizeSetting = 24;
            
            fontSize.value = fontSizeSetting;
            if (fontSizeValue) {
                const label = this.fontSizeLabels[Math.round(fontSizeSetting)] || '自定义';
                fontSizeValue.textContent = `${fontSizeSetting}px (${label})`;
            }
            
            if (fontSizePreview) {
                fontSizePreview.style.fontSize = fontSizeSetting + 'px';
            }
        }
        
        // 组件透明度设置
        const componentOpacity = document.getElementById('component-opacity');
        const componentOpacityValue = document.getElementById('component-opacity-value');
        if (componentOpacity && componentOpacityValue) {
            // 限制组件透明度在50-100%范围内
            let componentOpacitySetting = this.settings.componentOpacity || 100;
            if (componentOpacitySetting < 50) componentOpacitySetting = 50;
            if (componentOpacitySetting > 100) componentOpacitySetting = 100;
            
            componentOpacity.value = componentOpacitySetting;
            componentOpacityValue.textContent = `${componentOpacitySetting}%`;
        }
        
        const historyLimit = document.getElementById('history-limit');
        if (historyLimit) {
            historyLimit.value = this.settings.historyLimit || 50;
        }
        
        // 隐私设置
        const saveHistory = document.getElementById('save-history');
        if (saveHistory) {
            saveHistory.checked = this.settings.saveHistory !== false; // 默认为true
        }
        
        const dataCollection = document.getElementById('data-collection');
        if (dataCollection) {
            dataCollection.checked = this.settings.dataCollection === true;
        }
        
        // API配置
        const apiKey = document.getElementById('api-key');
        if (apiKey) {
            apiKey.value = this.settings.apiKey || '';
        }
        
        this.applySettings();
    }

    setupEventListeners() {
        // 主题设置
        const themeSelect = document.getElementById('theme-select');
        if (themeSelect) {
            themeSelect.addEventListener('change', (e) => {
                this.settings.theme = e.target.value;
                settingsManager.saveSettings({ theme: e.target.value });
                this.applyTheme();
            });
        }
        
        const primaryColor = document.getElementById('primary-color');
        if (primaryColor) {
            primaryColor.addEventListener('change', (e) => {
                this.settings.primaryColor = e.target.value;
                settingsManager.saveSettings({ primaryColor: e.target.value });
                this.applyPrimaryColor();
            });
        }
        
        const backgroundSelect = document.getElementById('background-select');
        if (backgroundSelect) {
            backgroundSelect.addEventListener('change', (e) => {
                this.settings.background = e.target.value;
                settingsManager.saveSettings({ background: e.target.value });
                this.applyBackground();
            });
        }
        
        const fontSize = document.getElementById('font-size');
        const fontSizeValue = document.getElementById('font-size-value');
        const fontSizePreview = document.getElementById('font-size-preview');
        if (fontSize) {
            // 检查浏览器是否支持input事件
            const supportsInputEvent = ('oninput' in document.createElement('input'));
            
            // 使用防抖技术优化性能，避免频繁更新
            let updateTimer;
            
            // 添加滑块事件监听器
            const handleFontSizeChange = (e) => {
                const value = parseFloat(e.target.value);
                
                // 清除之前的定时器
                clearTimeout(updateTimer);
                
                if (fontSizeValue) {
                    const label = this.fontSizeLabels[Math.round(value)] || '自定义';
                    fontSizeValue.textContent = `${value.toFixed(1)}px (${label})`;
                }
                
                // 实时更新预览（使用requestAnimationFrame优化性能）
                if (fontSizePreview) {
                    requestAnimationFrame(() => {
                        fontSizePreview.style.fontSize = value + 'px';
                    });
                }
                
                // 延迟应用字体大小以提高性能
                updateTimer = setTimeout(() => {
                    this.settings.fontSize = value;
                    this.applyFontSize();
                }, 100);
            };
            
            // 根据浏览器支持情况选择事件类型
            if (supportsInputEvent) {
                fontSize.addEventListener('input', handleFontSizeChange);
            } else {
                // 对于不支持input事件的旧浏览器，使用change事件
                fontSize.addEventListener('change', handleFontSizeChange);
            }
            
            // 为确保兼容性，同时监听change事件
            fontSize.addEventListener('change', (e) => {
                const value = parseFloat(e.target.value);
                this.settings.fontSize = value;
                settingsManager.saveSettings({ fontSize: value });
                // 立即应用最终值
                this.applyFontSize();
            });
        }
        
        // 聊天设置
        const messageSound = document.getElementById('message-sound');
        if (messageSound) {
            messageSound.addEventListener('change', (e) => {
                this.settings.messageSound = e.target.value;
                settingsManager.saveSettings({ messageSound: e.target.value });
            });
        }
        
        // 组件透明度设置
        const componentOpacity = document.getElementById('component-opacity');
        const componentOpacityValue = document.getElementById('component-opacity-value');
        if (componentOpacity && componentOpacityValue) {
            componentOpacity.addEventListener('input', (e) => {
                const value = parseInt(e.target.value);
                componentOpacityValue.textContent = `${value}%`;
                this.settings.componentOpacity = value;
                this.applyComponentOpacity();
            });
            
            componentOpacity.addEventListener('change', (e) => {
                const value = parseInt(e.target.value);
                componentOpacityValue.textContent = `${value}%`;
                this.settings.componentOpacity = value;
                settingsManager.saveSettings({ componentOpacity: value });
                this.applyComponentOpacity();
            });
        }
        
        const autoScroll = document.getElementById('auto-scroll');
        if (autoScroll) {
            autoScroll.addEventListener('change', (e) => {
                this.settings.autoScroll = e.target.checked;
                settingsManager.saveSettings({ autoScroll: e.target.checked });
            });
        }
        
        const enterBehavior = document.getElementById('enter-behavior');
        if (enterBehavior) {
            enterBehavior.addEventListener('change', (e) => {
                this.settings.enterBehavior = e.target.value;
                settingsManager.saveSettings({ enterBehavior: e.target.value });
            });
        }
        
        const historyLimit = document.getElementById('history-limit');
        if (historyLimit) {
            historyLimit.addEventListener('change', (e) => {
                const limit = parseInt(e.target.value) || 50;
                this.settings.historyLimit = limit;
                settingsManager.saveSettings({ historyLimit: limit });
            });
        }
        
        // 隐私设置
        const saveHistory = document.getElementById('save-history');
        if (saveHistory) {
            saveHistory.addEventListener('change', (e) => {
                this.settings.saveHistory = e.target.checked;
                settingsManager.saveSettings({ saveHistory: e.target.checked });
            });
        }
        
        const dataCollection = document.getElementById('data-collection');
        if (dataCollection) {
            dataCollection.addEventListener('change', (e) => {
                this.settings.dataCollection = e.target.checked;
                settingsManager.saveSettings({ dataCollection: e.target.checked });
            });
        }
        
        const clearData = document.getElementById('clear-data');
        if (clearData) {
            clearData.addEventListener('click', () => {
                this.clearData();
            });
        }
        
        // API配置
        const apiKey = document.getElementById('api-key');
        if (apiKey) {
            apiKey.addEventListener('change', (e) => {
                this.settings.apiKey = e.target.value;
                settingsManager.saveSettings({ apiKey: e.target.value });
            });
        }
        
        // 操作按钮
        const saveBtn = document.getElementById('save-settings');
        if (saveBtn) {
            saveBtn.addEventListener('click', () => {
                settingsManager.saveSettings(this.settings);
                alert('设置已保存');
            });
        }
        
        const resetBtn = document.getElementById('reset-settings');
        if (resetBtn) {
            resetBtn.addEventListener('click', () => {
                this.resetSettings();
            });
        }
        
        const clearBtn = document.getElementById('clear-data');
        if (clearBtn) {
            clearBtn.addEventListener('click', () => {
                this.clearData();
            });
        }
        
        const exportBtn = document.getElementById('export-data');
        if (exportBtn) {
            exportBtn.addEventListener('click', () => {
                this.exportData();
            });
        }
        
        const checkUpdateBtn = document.getElementById('check-update');
        if (checkUpdateBtn) {
            checkUpdateBtn.addEventListener('click', () => {
                this.checkUpdate();
            });
        }
    }

    applySettings() {
        settingsManager.applySettings();
    }

    applyTheme() {
        const theme = this.settings.theme;
        if (theme === undefined) return;
        
        if (theme === 'auto') {
            const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
            document.documentElement.setAttribute('data-theme', isDark ? 'dark' : 'light');
        } else {
            document.documentElement.setAttribute('data-theme', theme);
        }
        
        // 更新主题切换按钮
        this.updateThemeToggle();
    }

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

    applyBackground() {
        const background = this.settings.background;
        if (background !== undefined) {
            document.documentElement.setAttribute('data-background', background);
        } else {
            document.documentElement.removeAttribute('data-background');
        }
    }

    applyFontSize() {
        const fontSize = this.settings.fontSize;
        if (fontSize !== undefined && fontSize !== null) {
            // 验证字体大小值是否在合理范围内
            let validatedFontSize = parseFloat(fontSize);
            
            // 边界检查
            if (isNaN(validatedFontSize)) {
                validatedFontSize = 16; // 默认值
            } else if (validatedFontSize < 10) {
                validatedFontSize = 10;
            } else if (validatedFontSize > 24) {
                validatedFontSize = 24;
            }
            
            // 使用CSS变量而不是直接修改font-size属性，提高性能和可维护性
            document.documentElement.style.setProperty('--default-font-size', validatedFontSize + 'px');
            
            // 更新所有相关的字体大小变量
            this.updateFontSizeVariables(validatedFontSize);
            
            // 更新预览区域的字体大小
            const fontSizePreview = document.getElementById('font-size-preview');
            if (fontSizePreview) {
                fontSizePreview.style.fontSize = validatedFontSize + 'px';
            }
        }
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
    
    // 应用组件透明度设置
    applyComponentOpacity() {
        const opacity = this.settings.componentOpacity || 100;
        const opacityValue = opacity / 100;
        
        // 设置全局组件透明度
        document.documentElement.style.setProperty('--component-opacity', opacityValue);
        
        // 更新所有使用透明度的组件
        this.updateComponentOpacity(opacityValue);
    }
    
    // 更新组件透明度
    updateComponentOpacity(opacity) {
        // 更新侧边栏透明度
        const sidebar = document.querySelector('.sidebar');
        if (sidebar) {
            sidebar.style.opacity = opacity;
        }
        
        // 更新聊天窗口透明度
        const chatContainer = document.querySelector('.chat-container');
        if (chatContainer) {
            chatContainer.style.opacity = opacity;
        }
        
        // 更新输入框透明度
        const inputArea = document.querySelector('.input-area');
        if (inputArea) {
            inputArea.style.opacity = opacity;
        }
        
        // 更新按钮透明度
        const buttons = document.querySelectorAll('.btn');
        buttons.forEach(button => {
            button.style.opacity = opacity;
        });
    }

    updateThemeToggle() {
        const theme = document.documentElement.getAttribute('data-theme');
        const toggleBtn = document.getElementById('theme-toggle');
        if (toggleBtn) {
            const icon = toggleBtn.querySelector('.theme-icon');
            if (icon) {
                icon.textContent = theme === 'dark' ? '☀️' : '🌙';
            }
        }
    }

    resetSettings() {
        if (confirm('确定要重置所有设置吗？这将恢复到默认设置。')) {
            settingsManager.saveSettings(settingsManager.getDefaultSettings());
            this.settings = settingsManager.getAll();
            this.loadSettings();
            // 确保主题设置正确应用
            settingsManager.applySettings();
            alert('设置已重置为默认值');
        }
    }

    clearData() {
        if (confirm('确定要清除所有本地数据吗？这将删除所有聊天记录和设置。')) {
            storage.clear();
            settingsManager.saveSettings(settingsManager.getDefaultSettings());
            this.settings = settingsManager.getAll();
            this.loadSettings();
            // 确保主题设置正确应用
            settingsManager.applySettings();
            alert('所有本地数据已清除');
        }
    }

    exportData() {
        const data = {
            settings: this.settings,
            chatHistory: storage.get('chat_history', []),
            timestamp: new Date().toISOString()
        };
        
        const dataStr = JSON.stringify(data, null, 2);
        const dataBlob = new Blob([dataStr], {type: 'application/json'});
        const url = URL.createObjectURL(dataBlob);
        
        const link = document.createElement('a');
        link.href = url;
        link.download = `ai-assistant-export-${new Date().toISOString().slice(0, 10)}.json`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);
    }

    checkUpdate() {
        // 模拟检查更新过程
        const checkUpdateBtn = document.getElementById('check-update');
        const originalText = checkUpdateBtn.innerHTML;
        checkUpdateBtn.innerHTML = '<span>🔄</span> 检查中...';
        checkUpdateBtn.disabled = true;
        
        // 模拟网络请求
        setTimeout(() => {
            checkUpdateBtn.innerHTML = originalText;
            checkUpdateBtn.disabled = false;
            alert('当前已是最新版本');
        }, 1500);
    }

    updateStorageInfo() {
        const infoElement = document.getElementById('storage-info');
        if (infoElement) {
            try {
                // 估算存储使用量
                let totalBytes = 0;
                for (let key in localStorage) {
                    if (localStorage.hasOwnProperty(key)) {
                        totalBytes += (localStorage[key].length + key.length) * 2;
                    }
                }
                
                // 格式化字节显示
                const formatBytes = (bytes) => {
                    if (bytes === 0) return '0 Bytes';
                    const k = 1024;
                    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
                    const i = Math.floor(Math.log(bytes) / Math.log(k));
                    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
                };
                
                infoElement.textContent = formatBytes(totalBytes);
            } catch (e) {
                infoElement.textContent = '无法获取';
            }
        }
        
        // 更新系统信息中的主题模式显示
        const themeInfoElements = document.querySelectorAll('.info-value');
        if (themeInfoElements.length > 1) {
            const themeInfoElement = themeInfoElements[1]; // 第二个info-value元素
            const settings = this.settings;
            if (settings.theme === 'auto') {
                themeInfoElement.textContent = '自动';
            } else if (settings.theme === 'dark') {
                themeInfoElement.textContent = '暗色';
            } else {
                themeInfoElement.textContent = '亮色';
            }
        }
    }
}

// 初始化设置应用
document.addEventListener('DOMContentLoaded', () => {
    try {
        window.settingsApp = new SettingsApp();
    } catch (error) {
        console.error('Failed to initialize SettingsApp:', error);
    }
});