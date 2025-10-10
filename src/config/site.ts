// src/config/site.ts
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
  },
  
  // 站点配置 - 使用动态基础路径
  baseUrl: import.meta.env.BASE_URL || "/",
  siteUrl: "https://guyushu-zjd.github.io/data-analysis-projects/"
};

// 辅助函数：生成仓库文件链接
export const getRepoFileUrl = (filePath: string): string => {
  return `${SITE.github.baseUrl}/${filePath.replace(/^\//, '')}`;
};