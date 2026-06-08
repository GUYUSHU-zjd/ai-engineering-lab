/**
 * 组件加载工具类
 * 用于动态加载共享的HTML组件（如导航栏、页脚等）
 */

class ComponentLoader {
    /**
     * 加载HTML组件
     * @param {string} componentPath - 组件路径
     * @param {string} containerId - 容器ID
     * @param {function} callback - 加载完成后的回调函数
     */
    static async loadComponent(componentPath, containerId, callback) {
        try {
            const response = await fetch(componentPath);
            if (!response.ok) {
                throw new Error(`Failed to load component: ${componentPath}`);
            }
            
            const componentHTML = await response.text();
            const container = document.getElementById(containerId);
            
            if (container) {
                container.innerHTML = componentHTML;
                
                // 如果有回调函数，则执行
                if (callback && typeof callback === 'function') {
                    callback();
                }
                
                // 根据当前页面路径设置活动导航项
                this.setActiveNavLink();
            }
        } catch (error) {
            console.error('Error loading component:', error);
        }
    }
    
    /**
     * 根据当前页面路径设置活动导航项
     */
    static setActiveNavLink() {
        // 获取当前页面路径
        const path = window.location.pathname;
        const navLinks = document.querySelectorAll('.nav-link');
        
        // 移除所有活动状态
        navLinks.forEach(link => link.classList.remove('active'));
        
        // 根据路径设置活动状态
        if (path === '/' || path === '/index.html') {
            // 智能对话页面
            const chatLink = document.querySelector('.nav-link[href="/"]');
            if (chatLink) {
                chatLink.classList.add('active');
            }
        } else if (path === '/settings' || path === '/settings.html') {
            // 个性设置页面
            const settingsLink = document.querySelector('.nav-link[href="/settings"]');
            if (settingsLink) {
                settingsLink.classList.add('active');
            }
        } else if (path === '/models' || path === '/models.html') {
            // 模型可视化页面
            const modelsLink = document.querySelector('.nav-link[href="/models"]');
            if (modelsLink) {
                modelsLink.classList.add('active');
            }
        }
    }
}

// 页面加载完成后自动加载头部组件
document.addEventListener('DOMContentLoaded', function() {
    // 检查是否存在头部容器
    const headerContainer = document.getElementById('header-container');
    if (headerContainer) {
        ComponentLoader.loadComponent('/static/html/components/header.html', 'header-container');
    }
});