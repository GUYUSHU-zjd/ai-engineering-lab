// app/static/js/settings.js

// 轻量 Toast 通知
function showToast(message, type = 'info') {
    const existing = document.querySelector('.custom-toast');
    if (existing) existing.remove();

    const toast = document.createElement('div');
    toast.className = `custom-toast toast-${type}`;
    toast.textContent = message;
    toast.style.cssText = `
        position: fixed; bottom: 24px; left: 50%; transform: translateX(-50%);
        padding: 10px 24px; border-radius: 10px; font-size: 14px; font-weight: 500;
        z-index: 9999; pointer-events: none;
        animation: toastIn 0.3s ease-out;
        background: ${type === 'error' ? '#ef4444' : type === 'success' ? '#22c55e' : 'var(--glass-bg-strong)'};
        color: ${type === 'error' || type === 'success' ? '#fff' : 'var(--text-primary)'};
        backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
        border: 1px solid var(--glass-border);
        box-shadow: var(--shadow-lg);
    `;
    document.body.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transition = 'opacity 0.3s';
        setTimeout(() => toast.remove(), 300);
    }, 2000);
}

function showConfirm(message, onConfirm) {
    const overlay = document.createElement('div');
    overlay.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,0.4);z-index:9998;display:flex;align-items:center;justify-content:center;backdrop-filter:blur(4px);';
    const dialog = document.createElement('div');
    dialog.style.cssText = 'background:var(--glass-bg-strong);backdrop-filter:blur(16px);border-radius:16px;padding:24px;max-width:360px;text-align:center;border:1px solid var(--glass-border);box-shadow:var(--shadow-xl);';
    dialog.innerHTML = `
        <p style="margin-bottom:16px;color:var(--text-primary);font-size:15px;">${message}</p>
        <div style="display:flex;gap:10px;justify-content:center;">
            <button class="confirm-cancel" style="padding:8px 20px;border-radius:8px;border:1px solid var(--border-medium);background:var(--glass-bg);color:var(--text-primary);cursor:pointer;font-size:14px;">取消</button>
            <button class="confirm-ok" style="padding:8px 20px;border-radius:8px;border:none;background:var(--gradient-brand);color:#fff;cursor:pointer;font-size:14px;">确定</button>
        </div>`;
    overlay.appendChild(dialog);
    document.body.appendChild(overlay);

    dialog.querySelector('.confirm-cancel').onclick = () => overlay.remove();
    dialog.querySelector('.confirm-ok').onclick = () => { overlay.remove(); onConfirm(); };
}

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
        this.checkServiceStatus();
    }

    async checkServiceStatus() {
        const aiEl = document.getElementById('ai-status');
        const netEl = document.getElementById('network-status');
        try {
            const resp = await fetch('/api/v1/health');
            const data = await resp.json();
            if (aiEl) aiEl.textContent = data.status === 'ok' ? '✅ 正常' : '⚠️ 异常';
            if (netEl) netEl.textContent = '✅ 已连接';
        } catch (e) {
            if (aiEl) aiEl.textContent = '❌ 离线';
            if (netEl) netEl.textContent = '❌ 无法连接';
        }
    }

    setupNavigation() {
        // 导航项点击事件
        document.querySelectorAll('.nav-item').forEach(item => {
            if (item) {
                item.addEventListener('click', (e) => {
                    const section = e.currentTarget.getAttribute('data-section');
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
                // 所有设置已实时自动保存，此处做最终确认
                settingsManager.applySettings();
                const btn = saveBtn;
                const originalHTML = btn.innerHTML;
                btn.innerHTML = '<span>✅</span> 已保存';
                btn.style.background = '#22c55e';
                setTimeout(() => {
                    btn.innerHTML = originalHTML;
                    btn.style.background = '';
                }, 1500);
            });
        }
        
        const resetBtn = document.getElementById('reset-settings');
        if (resetBtn) {
            resetBtn.addEventListener('click', () => {
                this.resetSettings();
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
        // 委托给 settingsManager 统一更新所有相关 CSS 变量
        settingsManager.applySettings();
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
            let validatedFontSize = parseFloat(fontSize);
            if (isNaN(validatedFontSize)) validatedFontSize = 16;
            else if (validatedFontSize < 10) validatedFontSize = 10;
            else if (validatedFontSize > 24) validatedFontSize = 24;

            document.documentElement.style.setProperty('--default-font-size', validatedFontSize + 'px');
            settingsManager.updateFontSizeVariables(validatedFontSize);

            // 更新字体预览
            const preview = document.getElementById('font-size-preview');
            if (preview) preview.style.fontSize = validatedFontSize + 'px';

            // 同步更新消息预览
            this.updateMessagePreview();
        }
    }

    // 让消息预览实时反映当前设置（字体大小 + 主题）
    updateMessagePreview() {
        const userPreview = document.querySelector('.preview-user-message .preview-text');
        const botPreview = document.querySelector('.preview-bot-message .preview-text');
        const fontSize = this.settings.fontSize || 16;
        if (userPreview) userPreview.style.fontSize = fontSize + 'px';
        if (botPreview) botPreview.style.fontSize = fontSize + 'px';
    }

    // 应用组件透明度（委托给 settingsManager 统一处理）
    applyComponentOpacity() {
        settingsManager.applySettings();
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
        showConfirm('确定要重置所有设置吗？这将恢复到默认设置。', () => {
            settingsManager.saveSettings(settingsManager.getDefaultSettings());
            this.settings = settingsManager.getAll();
            this.loadSettings();
            settingsManager.applySettings();
            showToast('设置已重置为默认值', 'success');
        });
    }

    clearData() {
        showConfirm('确定要清除所有本地数据吗？这将删除所有聊天记录和设置。', () => {
            storage.clear();
            settingsManager.saveSettings(settingsManager.getDefaultSettings());
            this.settings = settingsManager.getAll();
            this.loadSettings();
            settingsManager.applySettings();
            showToast('所有本地数据已清除', 'success');
        });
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
        showToast('数据已导出', 'success');
    }

    async checkUpdate() {
        const checkUpdateBtn = document.getElementById('check-update');
        if (!checkUpdateBtn) return;

        const originalText = checkUpdateBtn.innerHTML;
        checkUpdateBtn.innerHTML = '<span>🔄</span> 检查中...';
        checkUpdateBtn.disabled = true;

        try {
            const response = await fetch('/api/v1/health');
            const data = await response.json();
            checkUpdateBtn.innerHTML = originalText;
            checkUpdateBtn.disabled = false;
            showToast(`服务运行正常 · 版本 ${data.version || '未知'}`, 'success');
        } catch (error) {
            checkUpdateBtn.innerHTML = originalText;
            checkUpdateBtn.disabled = false;
            showToast('无法连接到服务器，请检查服务是否启动', 'error');
        }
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