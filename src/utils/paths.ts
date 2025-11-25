// src/utils/paths.ts

/**
 * 获取正确的基础URL（处理GitHub Pages子路径）
 */
export const getBaseUrl = (): string => {
  return import.meta.env.BASE_URL;
};

/**
 * 生成完整的URL路径
 */
export const makeUrl = (path: string): string => {
  const baseUrl = getBaseUrl();
  // 移除path开头可能的多余斜杠，确保路径格式正确
  const cleanPath = path.replace(/^\/*/, '');
  // 确保baseUrl以斜杠结尾，path不以斜杠开头
  return `${baseUrl}${cleanPath}`;
};

/**
 * 处理图片URL
 */
export const getImageUrl = (imagePath: string | undefined): string => {
  const baseUrl = getBaseUrl();
  
  if (!imagePath) {
    return `${baseUrl}images/projects/default-project.jpg`;
  }
  
  if (imagePath.startsWith('http') || imagePath.startsWith('//')) {
    return imagePath;
  }
  
  // 处理相对路径，移除开头的斜杠
  const cleanPath = imagePath.replace(/^\/*/, '');
  return `${baseUrl}${cleanPath}`;
};

/**
 * 处理内容页面的URL
 */
export const getContentUrl = (collection: string, slug: string): string => {
  return makeUrl(`${collection}/${slug}/`);
};