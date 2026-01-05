# -*- coding: utf-8 -*-
"""项目配置文件"""
import os

# 基础路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
PAPERS_DIR = os.path.join(DATA_DIR, "papers")
IMAGES_DIR = os.path.join(DATA_DIR, "images")
DB_DIR = os.path.join(DATA_DIR, "db")

# 模型配置
TEXT_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CLIP_MODEL = "openai/clip-vit-base-patch32"

# 数据库配置
PAPER_COLLECTION = "papers"
IMAGE_COLLECTION = "images"

# 论文主题分类
PAPER_TOPICS = ["CV", "NLP", "DL", "Other"]

# 搜索结果数量
TOP_K = 1

# 创建必要的目录
for directory in [DATA_DIR, PAPERS_DIR, IMAGES_DIR, DB_DIR]:
    os.makedirs(directory, exist_ok=True)

# 为每个主题创建子目录
for topic in PAPER_TOPICS:
    os.makedirs(os.path.join(PAPERS_DIR, topic), exist_ok=True)

