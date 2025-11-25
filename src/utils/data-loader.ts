// src/utils/data-loader.ts
import fs from 'fs';
import path from 'path';
import { fetchGitHubProjects } from './github';

// 定义技能接口
interface Skill {
  name: string;
  level: number;
}

interface SkillCategory {
  category: string;
  skills: Skill[];
}

// 定义经历接口
interface ExperienceItem {
  role: string;
  company: string;
  period: string;
  description: string;
  achievements: string[];
}

interface EducationItem {
  degree: string;
  school: string;
  period: string;
  description: string;
  major?: string;
  achievements?: string[];
}

interface Profile {
  name: string;
  title: string;
  email: string;
  phone: string;
  summary: string;
}

interface ExperienceData {
  profile: Profile;
  experience: ExperienceItem[];
  education: EducationItem[];
}

// 加载技能数据
export const loadSkills = (): SkillCategory[] => {
  const skillsPath = path.join(process.cwd(), 'data', 'skills.json');
  const skillsContent = fs.readFileSync(skillsPath, 'utf-8');
  return JSON.parse(skillsContent);
};

// 加载经历数据
export const loadExperience = (): ExperienceData => {
  const experiencePath = path.join(process.cwd(), 'data', 'experience.json');
  const experienceContent = fs.readFileSync(experiencePath, 'utf-8');
  return JSON.parse(experienceContent);
};

// 加载GitHub项目数据
export const loadGitHubProjects = async () => {
  return await fetchGitHubProjects();
};

// 加载单个GitHub项目详情
export const loadGitHubProjectDetails = async (repoName: string) => {
  // 这里可以实现获取项目详情的逻辑
  // 暂时返回null，后续可以完善
  return null;
};