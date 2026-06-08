/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        // ── 琥珀配色体系 ──
        surface: {
          base:    "#111110",  // 主背景
          raised:  "#181714",  // 侧栏
          card:    "#1e1c18",  // 卡片/气泡
          input:   "#161512",  // 输入区
          overlay: "#1a1815",  // 悬浮层
        },
        border: {
          subtle:  "#2a2722",  // 默认边框
          hover:   "#3d3830",  // 悬停边框
          active:  "#544a3a",  // 激活边框
        },
        text: {
          primary:   "#f0ece4",  // 主文字
          secondary: "#989186",  // 次文字
          muted:     "#6b655c",  // 更弱文字
        },
        accent: {
          gold:     "#e6b450",  // 琥珀金
          "gold-hover": "#f0cc6e",
          copper:   "#c9863e",  // 深琥珀
          "copper-hover": "#d99a4f",
        },
        mint: {
          DEFAULT:  "#7ec8a0",  // 引用绿
          soft:     "#5a9e7a",
        },
        code: {
          bg:       "#0d0c0a",  // 代码块背景
          text:     "#e0d8c8",
        },
        semantic: {
          success:  "#7ec8a0",
          warning:  "#e6b450",
          error:    "#e0554a",
        },
      },
      fontFamily: {
        sans: ['"Inter"', '"Noto Sans SC"', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', '"Fira Code"', 'monospace'],
      },
      borderRadius: {
        sm: "6px",
        md: "10px",
        lg: "14px",
        xl: "18px",
      },
    },
  },
  plugins: [require("@tailwindcss/typography")],
};
