// src/utils/theme.ts
export class ThemeManager {
  private currentTheme: string;

  constructor() {
    this.currentTheme = this.getStoredTheme() || 'light';
    this.applyTheme(this.currentTheme);
    this.setupEventListeners();
  }

  /**
   * 获取存储的主题设置
   */
  private getStoredTheme(): string | null {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('theme');
    }
    return null;
  }

  /**
   * 存储主题设置
   */
  private storeTheme(theme: string): void {
    if (typeof window !== 'undefined') {
      localStorage.setItem('theme', theme);
    }
  }

  /**
   * 应用指定的主题
   */
  public applyTheme(theme: string): void {
    if (typeof window === 'undefined') return;

    this.currentTheme = theme;
    
    if (theme === 'dark') {
      document.documentElement.classList.add('dark');
    } else if (theme === 'light') {
      document.documentElement.classList.remove('dark');
    } else {
      // Auto mode - detect system preference
      const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
      if (isDark) {
        document.documentElement.classList.add('dark');
      } else {
        document.documentElement.classList.remove('dark');
      }
    }
    
    this.storeTheme(theme);
  }

  /**
   * 切换主题
   */
  public toggleTheme(): void {
    if (this.currentTheme === 'light') {
      this.applyTheme('dark');
    } else if (this.currentTheme === 'dark') {
      this.applyTheme('light');
    } else {
      // In auto mode, we switch to the opposite of the current system preference
      const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
      this.applyTheme(isDark ? 'light' : 'dark');
    }
  }

  /**
   * 获取当前主题
   */
  public getCurrentTheme(): string {
    return this.currentTheme;
  }

  /**
   * 设置事件监听器
   */
  private setupEventListeners(): void {
    if (typeof window === 'undefined') return;

    // Listen for system theme changes
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => {
      // Only apply changes if we're in auto mode
      if (this.currentTheme === 'auto') {
        this.applyTheme('auto');
      }
    });
  }
}

// Initialize theme manager
export const themeManager = new ThemeManager();