# -*- coding: utf-8 -*-
"""向量数据库管理模块"""
import chromadb
from chromadb.config import Settings
import config
import os

class VectorDatabase:
    """ChromaDB向量数据库管理"""
    
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=config.DB_DIR,
            settings=Settings(anonymized_telemetry=False)
        )
        
        self.paper_collection = self.client.get_or_create_collection(
            name=config.PAPER_COLLECTION,
            metadata={"description": "论文向量存储", "hnsw:space": "cosine"}
        )
        
        self.image_collection = self.client.get_or_create_collection(
            name=config.IMAGE_COLLECTION,
            metadata={"description": "图像向量存储", "hnsw:space": "cosine"}
        )
    
    def add_paper(self, paper_id, embedding, metadata, content):
        """添加论文到数据库"""
        self.paper_collection.add(
            embeddings=[embedding.tolist()],
            documents=[content],
            metadatas=[metadata],
            ids=[paper_id]
        )
    
    def add_image(self, image_id, embedding, metadata):
        """添加图像到数据库"""
        self.image_collection.add(
            embeddings=[embedding.tolist()],
            documents=[metadata.get("path", "")],
            metadatas=[metadata],
            ids=[image_id]
        )
    
    def search_papers(self, query_embedding, top_k=5):
        """搜索论文"""
        results = self.paper_collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k
        )
        return results
    
    def search_images(self, query_embedding, top_k=5):
        """搜索图像"""
        results = self.image_collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k
        )
        return results
    
    def delete_paper(self, paper_id):
        """删除论文"""
        self.paper_collection.delete(ids=[paper_id])
    
    def delete_image(self, image_id):
        """删除图像"""
        self.image_collection.delete(ids=[image_id])
    
    def get_all_papers(self):
        """获取所有论文"""
        return self.paper_collection.get()
    
    def get_all_images(self):
        """获取所有图像"""
        return self.image_collection.get()
    
    def delete_paper_collection(self):
        """删除并重建论文集合"""
        try:
            self.client.delete_collection(name=config.PAPER_COLLECTION)
            self.paper_collection = self.client.get_or_create_collection(
                name=config.PAPER_COLLECTION,
                metadata={"description": "论文向量存储", "hnsw:space": "cosine"}
            )
            return True
        except:
            return False
    
    def delete_image_collection(self):
        """删除并重建图像集合"""
        try:
            self.client.delete_collection(name=config.IMAGE_COLLECTION)
            self.image_collection = self.client.get_or_create_collection(
                name=config.IMAGE_COLLECTION,
                metadata={"description": "图像向量存储", "hnsw:space": "cosine"}
            )
            return True
        except:
            return False
    
    def paper_exists(self, paper_id):
        """检查论文是否已存在"""
        try:
            result = self.paper_collection.get(ids=[paper_id])
            return len(result['ids']) > 0
        except:
            return False
    
    def image_exists(self, image_id):
        """检查图像是否已存在"""
        try:
            result = self.image_collection.get(ids=[image_id])
            return len(result['ids']) > 0
        except:
            return False

