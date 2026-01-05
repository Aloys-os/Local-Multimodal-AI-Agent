# 本地多模态 AI 智能助手

> 基于 Python 的本地多模态 AI 智能助手，支持文献和图像的语义搜索与自动分类

## 📌 项目简介

本项目是一个基于 Python 的本地多模态 AI 智能助手，旨在解决本地大量文献和图像素材管理困难的问题。不同于传统的文件名搜索，本项目利用多模态神经网络技术，实现对内容的**语义搜索**和**自动分类**。

项目采用完全本地化部署，所有数据和处理都在本地完成，保护数据隐私。

---

## ✨ 核心功能

### 1. 文献管理

#### 1.1 语义搜索
- 支持使用自然语言提问（如"Transformer 的核心架构是什么？"）
- 基于语义理解返回最相关的论文文件
- 同时显示论文所属类别、路径和相似度分数
- 支持中英文搜索

#### 1.2 自动分类与整理
- **单文件处理**：添加新论文时，自动分析内容并归类到 CV、NLP、DL、Other 类别
- **批量整理**：支持对现有混乱文件夹进行"一键整理"，自动扫描所有 PDF 并归档
- 基于关键词匹配的智能分类算法

#### 1.3 重复检测
- 基于文件内容的 MD5 哈希检测重复文件
- 自动跳过已添加的论文，避免重复索引

### 2. 图像管理

#### 2.1 以文搜图
- 利用 CLIP 多模态图文匹配技术
- 支持通过自然语言描述（如"可爱小猫"）查找匹配图像
- 支持中英文描述

#### 2.2 批量管理
- 批量添加图像到数据库
- 自动生成图像向量嵌入
- 支持 JPG、JPEG、PNG、BMP、GIF、WEBP 格式

### 3. 数据库管理

#### 3.1 清除功能
- 一键清除所有论文或图像
- 自动重建数据库集合

#### 3.2 同步功能
- 检测手动删除的文件
- 自动清理数据库中的失效记录
- 保持文件系统与数据库同步

---

## 🛠️ 技术选型

### 模型选择

| 组件 | 模型/技术 | 说明 |
|------|----------|------|
| 文本嵌入 | SentenceTransformers<br/>(`all-MiniLM-L6-v2`) | 轻量级文本嵌入模型，速度快，内存占用小 |
| 图像嵌入 | CLIP<br/>(`openai/clip-vit-base-patch32`) | OpenAI 开源的图文匹配模型，支持多模态检索 |
| 向量数据库 | ChromaDB | 嵌入式向量数据库，无需服务器，开箱即用 |
| PDF 处理 | pdfplumber + PyPDF2 | PDF 文本提取，双重备份确保兼容性 |

### 技术架构

```
项目架构
├── 前端接口: 命令行界面 (CLI)
├── 核心模块
│   ├── 嵌入模型管理 (embeddings.py)
│   ├── 向量数据库 (database.py)
│   ├── 文献管理 (paper_manager.py)
│   └── 图像管理 (image_manager.py)
├── 向量存储: ChromaDB (余弦相似度)
└── 数据存储: 本地文件系统
```

---

## 📦 环境配置

### 系统要求

- **操作系统**: Windows
- **Python 版本**: Python 3.8 及以上
- **内存**: 建议 8GB 及以上
- **存储空间**: 至少 5GB（用于模型和数据）
- **GPU**: 可选，支持 CUDA 加速

### 安装步骤

#### 步骤 1: 创建虚拟环境

```bash
# Windows
conda create -n agent_env python=3.10 -y
conda activate agent_env
```

#### 步骤 2: 安装依赖

```bash
pip install -r requirements.txt
```

**依赖包列表**：
```
sentence-transformers>=2.2.0
transformers>=4.30.0
chromadb>=0.4.0
Pillow>=9.0.0
PyPDF2>=3.0.0
pdfplumber>=0.9.0
ftfy>=6.1.0
regex>=2023.0.0
```

#### 步骤 3: 验证安装

```bash
python main.py --help
```

如果看到帮助信息，说明安装成功！

---

## 📖 使用说明

### 项目结构

```
Local Multimodal AI Agent/
├── main.py                 # 主程序入口
├── config.py               # 配置文件
├── requirements.txt        # 依赖列表
├── modules/                # 功能模块
│   ├── __init__.py
│   ├── embeddings.py      # 嵌入模型管理
│   ├── database.py        # 向量数据库
│   ├── paper_manager.py   # 文献管理
│   └── image_manager.py   # 图像管理
├── data/                  # 数据目录（自动创建）
│   ├── papers/           # 论文存储
│   │   ├── CV/          # 计算机视觉
│   │   ├── NLP/         # 自然语言处理
│   │   ├── DL/          # 深度学习
│   │   └── Other/       # 其他
│   ├── images/          # 图像存储
│   └── db/              # 数据库文件
└── README.md
```

---

## 🚀 命令行使用指南

### 1. 文献管理命令

#### 1.1 添加单个论文

```bash
python main.py add_paper <论文路径> [--topics "CV,NLP,DL,Other"]
```

**示例**：
```bash
# 基本用法（自动分类）
python main.py add_paper "D:\test\papers\Attention Is All You Need.pdf"

# 指定可能的主题范围
python main.py add_paper "paper.pdf" --topics "NLP,DL"
```

**执行流程**：
1. 提取 PDF 前 10 页文本
2. 基于关键词自动分类
3. 复制到对应类别文件夹
4. 生成向量嵌入并存入数据库

#### 1.2 批量整理论文

```bash
python main.py organize_papers <文件夹路径> [--topics "CV,NLP,DL,Other"]
```

**示例**：
```bash
python main.py organize_papers "D:\test\papers"
```

**特点**：
- 自动扫描文件夹下所有 PDF
- 显示进度条
- 跳过已存在的论文

#### 1.3 搜索论文

```bash
python main.py search_paper "<搜索查询>" [--top_k N]
```

**示例**：
```bash
# 默认返回 1 个最相关的论文
python main.py search_paper "Transformer的核心架构是什么？"

# 返回前 5 个相关论文
python main.py search_paper "object detection methods" --top_k 5

# 中英文混合搜索
python main.py search_paper "深度学习 CNN" --top_k 3
```

**输出示例**：
```
搜索查询: Transformer的核心架构是什么？

找到最相关的论文:

📄 Attention Is All You Need.pdf
   主题: NLP
   路径: C:\...\data\papers\NLP\Attention Is All You Need.pdf
   距离: 0.4521
   相似度: 0.7740
```

#### 1.4 清除所有论文

```bash
python main.py clear_papers --confirm
```

⚠️ **警告**：此操作会删除所有论文文件和数据库记录，不可恢复！

---

### 2. 图像管理命令

#### 2.1 添加单个图像

```bash
python main.py add_image <图像路径>
```

**示例**：
```bash
python main.py add_image "D:\test\images\dog.jpg"
```

**支持格式**：JPG, JPEG, PNG, BMP, GIF, WEBP

#### 2.2 批量添加图像

```bash
python main.py add_images <文件夹路径>
```

**示例**：
```bash
python main.py add_images "D:\test\images"
```

#### 2.3 以文搜图

```bash
python main.py search_image "<描述>" [--top_k N]
```

**示例**：
```bash
# 中文描述
python main.py search_image "森林与河流"
python main.py search_image "可爱小猫" --top_k 3

# 英文描述
python main.py search_image "Forest and Stream"
python main.py search_image "cute cat" --top_k 3
```

#### 2.4 清除所有图像

```bash
python main.py clear_images --confirm
```

---

### 3. 数据库同步命令

#### 3.1 同步所有数据库

```bash
python main.py sync --all
```

**用途**：检测手动删除的文件，自动清理数据库中的失效记录

#### 3.2 只同步论文数据库

```bash
python main.py sync --papers
```

#### 3.3 只同步图像数据库

```bash
python main.py sync --images
```

**输出示例**：
```
==================================================
同步论文数据库
==================================================
正在扫描数据库中的论文记录...
找到 15 条论文记录

发现 3 个文件已被删除，正在清理数据库...
  - 已删除记录: paper1.pdf
  - 已删除记录: paper2.pdf
  - 已删除记录: paper3.pdf

数据库同步完成
  总记录: 15
  已清理: 3
  剩余: 12
```

---