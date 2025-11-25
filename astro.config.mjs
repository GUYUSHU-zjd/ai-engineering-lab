// astro.config.mjs
import { defineConfig } from 'astro/config';
import tailwind from '@astrojs/tailwind';

// 更可靠的环境检测
const isGitHubPages = process.env.GITHUB_PAGES === 'true' || 
                     process.env.NODE_ENV === 'production';

// 动态设置基础路径
const getBaseConfig = () => {
  if (isGitHubPages) {
    return {
      base: '/data-analysis-projects/',
      site: 'https://guyushu-zjd.github.io/data-analysis-projects/'
    };
  }
  return {
    base: '/',
    site: 'http://localhost:4321'
  };
};

const { base, site } = getBaseConfig();

export default defineConfig({
  integrations: [tailwind()],
  base: base,
  site: site,
  output: 'static',
  trailingSlash: 'always',
  build: {
    assets: 'assets',
  },
  vite: {
    build: {
      assetsDir: 'assets',
    },
  },
  server: {
    host: true,
    port: 4321,
  }
});