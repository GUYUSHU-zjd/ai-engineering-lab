// src/config/site.ts
import type { SiteConfig } from '@/types';

const siteConfig: SiteConfig = {
  name: '数据分析作品集',
  description: '展示数据分析和机器学习项目的个人作品集',
  url: 'https://guyushu-zjd.github.io/data-analysis-projects/', // 替换为你的实际网址
  links: {
    github: 'https://github.com/GUYUSHU-zjd/data-analysis-projects', // 替换为你的GitHub链接
  },
  author: {
    name: '朱捷登',
    email: 'zjd3255768319@163.com', // 替换为你的邮箱
  },
};

export default siteConfig;

import { getBaseUrl } from '../utils/paths';

export const SITE = {
  // 基础信息
  title: "朱捷登的数据分析作品集",
  description: "以数据清洗构建可信分析基础，驱动可视化决策的数据分析师",
  author: "朱捷登",
  
  // GitHub 仓库配置
  github: {
    username: "GUYUSHU-zjd",
    repo: "data-analysis-projects",
    branch: "main",
    baseUrl: "https://github.com/GUYUSHU-zjd/data-analysis-projects/tree/main"
  },
  
  // 社交链接
  social: {
    email: "zjd3255768319@163.com",
    github: "https://github.com/GUYUSHU-zjd"
  }
};

// 辅助函数：生成仓库文件链接
export const getRepoFileUrl = (filePath: string): string => {
  return `${SITE.github.baseUrl}/${filePath.replace(/^\//, '')}`;
};

// 获取动态基础URL
export const getSiteBaseUrl = (): string => {
  return getBaseUrl();
};