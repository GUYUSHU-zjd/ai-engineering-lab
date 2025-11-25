// src/types.ts

export interface SiteConfig {
  name: string;
  description: string;
  url: string;
  links: {
    github: string;
  };
  author: {
    name: string;
    email: string;
  };
}