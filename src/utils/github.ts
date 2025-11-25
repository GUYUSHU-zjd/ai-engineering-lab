import fs from 'fs';
import path from 'path';

// 定义项目接口
export interface GitHubRepo {
  id: number;
  name: string;
  full_name: string;
  html_url: string;
  description: string | null;
  language: string | null;
  stargazers_count: number;
  forks_count: number;
  updated_at: string;
  fork: boolean;
  topics?: string[];
}

// GitHub配置接口
interface GitHubConfig {
  username: string;
  token: string;
}

// 另一种GitHub配置接口
interface GitHubListConfig {
  username: string;
  excludeRepos: string[];
  includeOnly: string[];
  showRecentOnly: boolean;
  recentLimit: number;
  sortBy: 'stars' | 'forks' | 'updated';
  cacheDuration: number;
}

// 简单的内存缓存
const cache: Record<string, { data: any; timestamp: number }> = {};

// 读取GitHub配置
const getConfig = (): GitHubConfig => {
  const configPath = path.join(process.cwd(), 'data', 'github-config.json');
  const configContent = fs.readFileSync(configPath, 'utf-8');
  return JSON.parse(configContent);
};

// 获取用户仓库列表
export const fetchGitHubProjects = async (): Promise<GitHubRepo[]> => {
  try {
    const config = getConfig();
    const { username, token } = config;
    
    // GitHub API URL
    const url = `https://api.github.com/users/${username}/repos?sort=updated&per_page=100`;
    
    // 请求头
    const headers: Record<string, string> = {
      'Accept': 'application/vnd.github.v3+json',
      'User-Agent': 'Data-Analysis-Portfolio'
    };
    
    // 如果有token，则添加认证头
    if (token) {
      headers['Authorization'] = `token ${token}`;
    }
    
    console.log('Fetching GitHub projects from:', url);
    
    // 发送请求，带超时控制
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 15000); // 15秒超时
    
    const response = await fetch(url, { 
      headers,
      signal: controller.signal
    });
    
    clearTimeout(timeoutId);
    
    console.log('Response status:', response.status);
    console.log('Response ok:', response.ok);
    
    // 检查响应状态
    if (!response.ok) {
      const errorText = await response.text();
      console.error('GitHub API error response:', errorText);
      throw new Error(`GitHub API request failed with status ${response.status}: ${errorText}`);
    }
    
    // 解析响应数据
    const projects: any[] = await response.json();
    
    console.log('Received projects count:', projects.length);
    
    // 检查是否是数组
    if (!Array.isArray(projects)) {
      console.error('GitHub API did not return an array:', projects);
      return [];
    }
    
    // 转换为GitHubRepo类型并过滤掉fork的仓库
    const filteredProjects: GitHubRepo[] = projects
      .filter(project => project && typeof project === 'object' && !project.fork)
      .map(project => ({
        id: project.id,
        name: project.name,
        full_name: project.full_name,
        html_url: project.html_url,
        description: project.description,
        language: project.language,
        stargazers_count: project.stargazers_count,
        forks_count: project.forks_count,
        updated_at: project.updated_at,
        topics: Array.isArray(project.topics) ? project.topics : [],
        fork: project.fork || false
      }));
    
    console.log('Filtered projects count:', filteredProjects.length);
    
    // 按更新时间排序
    filteredProjects.sort((a, b) => {
      return new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime();
    });
    
    return filteredProjects;
  } catch (error: any) {
    console.error('Error fetching GitHub projects:', error.message);
    // 如果API请求失败，返回空数组
    return [];
  }
};

// 获取单个仓库的详细信息
export const fetchGitHubProjectDetails = async (repoName: string): Promise<GitHubRepo | null> => {
  try {
    const config = getConfig();
    const { username, token } = config;
    
    // GitHub API URL
    const url = `https://api.github.com/repos/${username}/${repoName}`;
    
    // 请求头
    const headers: Record<string, string> = {
      'Accept': 'application/vnd.github.v3+json',
      'User-Agent': 'Data-Analysis-Portfolio'
    };
    
    // 如果有token，则添加认证头
    if (token) {
      headers['Authorization'] = `token ${token}`;
    }
    
    console.log(`Fetching GitHub project details for ${username}/${repoName} from:`, url);
    
    // 发送请求，带超时控制
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 15000); // 15秒超时
    
    const response = await fetch(url, { 
      headers,
      signal: controller.signal
    });
    
    clearTimeout(timeoutId);
    
    console.log('Response status:', response.status);
    console.log('Response ok:', response.ok);
    
    // 检查响应状态
    if (!response.ok) {
      const errorText = await response.text();
      console.error('GitHub API error response:', errorText);
      throw new Error(`GitHub API request failed with status ${response.status}: ${errorText}`);
    }
    
    // 解析响应数据
    const project: any = await response.json();
    
    // 转换为GitHubRepo类型
    const processedProject: GitHubRepo = {
      id: project.id,
      name: project.name,
      full_name: project.full_name,
      html_url: project.html_url,
      description: project.description,
      language: project.language,
      stargazers_count: project.stargazers_count,
      forks_count: project.forks_count,
      updated_at: project.updated_at,
      topics: Array.isArray(project.topics) ? project.topics : [],
      fork: project.fork || false
    };
    
    console.log('Received project details:', processedProject.name);
    
    return processedProject;
  } catch (error: any) {
    console.error(`Error fetching GitHub project details for ${repoName}:`, error.message);
    return null;
  }
};

/**
 * 获取用户的GitHub仓库列表（另一种配置方式）
 * @param config GitHub配置
 * @returns 仓库列表
 */
export async function getGitHubRepos(config: GitHubListConfig): Promise<GitHubRepo[]> {
  try {
    // 检查缓存
    const cacheKey = `github_repos_${config.username}`;
    const cached = cache[cacheKey];
    
    if (cached && Date.now() - cached.timestamp < config.cacheDuration) {
      console.log('Returning cached GitHub repos');
      return cached.data;
    }
    
    // 构建API URL
    const apiUrl = `https://api.github.com/users/${config.username}/repos?sort=updated&per_page=100`;
    
    // 请求头
    const headers: Record<string, string> = {
      'Accept': 'application/vnd.github.v3+json',
      'User-Agent': 'Data-Analysis-Portfolio'
    };
    
    // 发起请求
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 10000); // 10秒超时
    
    const response = await fetch(apiUrl, {
      headers,
      signal: controller.signal
    });
    
    clearTimeout(timeoutId);
    
    if (!response.ok) {
      throw new Error(`GitHub API request failed with status ${response.status}`);
    }
    
    const repos: GitHubRepo[] = await response.json();
    
    // 过滤仓库
    let filteredRepos = repos.filter(repo => !repo.fork); // 排除fork的仓库
    
    // 根据配置排除特定仓库
    if (config.excludeRepos.length > 0) {
      filteredRepos = filteredRepos.filter(repo => 
        !config.excludeRepos.includes(repo.name)
      );
    }
    
    // 如果配置了只包含特定仓库，则进行过滤
    if (config.includeOnly.length > 0) {
      filteredRepos = filteredRepos.filter(repo => 
        config.includeOnly.includes(repo.name)
      );
    }
    
    // 根据配置排序
    switch (config.sortBy) {
      case 'stars':
        filteredRepos.sort((a, b) => b.stargazers_count - a.stargazers_count);
        break;
      case 'forks':
        filteredRepos.sort((a, b) => b.forks_count - a.forks_count);
        break;
      case 'updated':
        filteredRepos.sort((a, b) => 
          new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime()
        );
        break;
    }
    
    // 如果只要最新的几个项目
    if (config.showRecentOnly && config.recentLimit > 0) {
      filteredRepos = filteredRepos.slice(0, config.recentLimit);
    }
    
    // 缓存结果
    cache[cacheKey] = {
      data: filteredRepos,
      timestamp: Date.now()
    };
    
    return filteredRepos;
  } catch (error: any) {
    console.error('Error fetching GitHub repos:', error.message);
    // 返回空数组作为降级处理
    return [];
  }
}

/**
 * 获取单个仓库的详细信息
 * @param owner 仓库所有者
 * @param repo 仓库名称
 * @returns 仓库详细信息
 */
export async function getGitHubRepoDetails(owner: string, repo: string): Promise<any> {
  try {
    // 检查缓存
    const cacheKey = `github_repo_${owner}_${repo}`;
    const cached = cache[cacheKey];
    
    if (cached && Date.now() - cached.timestamp < 3600000) { // 1小时缓存
      console.log('Returning cached GitHub repo details');
      return cached.data;
    }
    
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 10000); // 10秒超时
    
    const response = await fetch(`https://api.github.com/repos/${owner}/${repo}`, {
      headers: {
        'Accept': 'application/vnd.github.v3+json',
        'User-Agent': 'Data-Analysis-Portfolio'
      },
      signal: controller.signal
    });
    
    clearTimeout(timeoutId);
    
    if (!response.ok) {
      throw new Error(`GitHub API request failed with status ${response.status}`);
    }
    
    const data = await response.json();
    
    // 缓存结果
    cache[cacheKey] = {
      data: data,
      timestamp: Date.now()
    };
    
    return data;
  } catch (error: any) {
    console.error(`Error fetching details for ${owner}/${repo}:`, error.message);
    // 返回null作为降级处理
    return null;
  }
}

/**
 * 获取仓库的README内容
 * @param owner 仓库所有者
 * @param repo 仓库名称
 * @returns README内容
 */
export async function getGitHubRepoReadme(owner: string, repo: string): Promise<string | null> {
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 10000); // 10秒超时
    
    const response = await fetch(`https://api.github.com/repos/${owner}/${repo}/readme`, {
      headers: {
        'Accept': 'application/vnd.github.v3.html',
        'User-Agent': 'Data-Analysis-Portfolio'
      },
      signal: controller.signal
    });
    
    clearTimeout(timeoutId);
    
    if (!response.ok) {
      throw new Error(`GitHub API request failed with status ${response.status}`);
    }
    
    const data = await response.json();
    return data.html; // 返回HTML格式的README
  } catch (error: any) {
    console.error(`Error fetching README for ${owner}/${repo}:`, error.message);
    return null;
  }
}