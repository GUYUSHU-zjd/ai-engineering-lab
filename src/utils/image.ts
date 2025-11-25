// src/utils/image.ts
export const getImageUrl = (imagePath: string | undefined, baseUrl: string): string => {
  if (!imagePath) {
    return `${baseUrl}images/projects/default-project.jpg`;
  }
  
  if (imagePath.startsWith('http')) {
    return imagePath;
  }
  
  // 处理相对路径
  return `${baseUrl}${imagePath.replace(/^\//, '')}`;
};

export const handleImageError = (event: Event) => {
  const target = event.target as HTMLImageElement;
  target.src = '/images/projects/default-project.jpg';
  target.onerror = null; // 防止循环错误
};