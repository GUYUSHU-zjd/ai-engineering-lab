## git使用教程
### git的介绍
首先，git是软件，是用于版本控制的软件，是一个分布式版本控制系统。它可以记录文件的每一次修改，帮助开发者协作、管理代码版本、追踪项目历史，并在需要时恢复到之前的版本。

使用前的说明：一般是使用git自带的命令git bash，而不使用windows自带的CMD，因为git bash 自带的命令行很多命令是和Linux命令都是一致的。

### git的常见命令
| 命令 | 作用 |
| :--- | :--- |
| `git config --global user.name 用户名` | 全局设置 Git 用户名 |
| `git config --global user.email 邮箱` | 全局设置 Git 邮箱 |
| `git init` | 初始化一个空的 Git 仓库 |
| `git status` | 查看工作区和暂存区的状态 |
| `git add 文件名` | 将文件的修改添加到暂存区 |
| `git commit -m "日志信息"` | 将暂存区的更改提交到本地仓库 |
| `git log` | 查看提交历史记录 |
| `git reflog` | 查看 HEAD 的操作历史（用于恢复） |
| `git reset --hard 版本号` | 重置到指定版本，并丢弃所有未提交的更改（慎用） |

### git的简单流程

#### 1. 初始化仓库
首先，你需要在项目文件夹中初始化一个 Git 仓库：
```bash
git init  # 生成 .git 隐藏目录（存储版本历史）
git config --global user.name "你的名字"  # 首次使用需配置
git config --global user.email "your@email.com"
```
初始化后会生成git的配置文件目录.git，属于隐藏文件，包含各种日志、更新信息等，用于存储版本控制相关的信息。

### 2.添加远程仓库
```bash
git remote add origin https://github.com/username/repo.git  # 替换为实际 URL
```
### 3.管理文件
```bash
git status：查看当前管理文件的状态
git add：将文件添加到缓存区
git commit：提交到本地仓库
git log：查看历史提交日志
```
### 4.回滚仓库代码
```bash
git reset --hard 版本号:回滚代码仓库

- reset参数是重置命令
- --hard是重置代码仓库版本
除此以外，还有--soft与--mixed参数

git reset --hard HEAD^：回滚当前仓库指向的版本

```

### 5.远程仓库管理
```bash
git remote add origin <远程仓库URL>：添加远程仓库
git push -u origin master：将本地分支推送到远程仓库
git pull：从远程仓库拉取最新代码

```


