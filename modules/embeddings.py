# -*- coding: utf-8 -*-
"""嵌入模型管理模块"""
import torch
from sentence_transformers import SentenceTransformer
from transformers import CLIPProcessor, CLIPModel
from PIL import Image
import config

class EmbeddingManager:
    """嵌入模型管理"""
    
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"使用设备: {self.device}")
        
        self.text_model = None
        self.clip_model = None
        self.clip_processor = None
    
    def load_text_model(self):
        """加载文本嵌入模型"""
        if self.text_model is None:
            print(f"正在加载文本模型: {config.TEXT_MODEL}")
            self.text_model = SentenceTransformer(config.TEXT_MODEL)
            self.text_model.to(self.device)
        return self.text_model
    
    def load_clip_model(self):
        """加载CLIP图像模型"""
        if self.clip_model is None:
            print(f"正在加载CLIP模型: {config.CLIP_MODEL}")
            self.clip_model = CLIPModel.from_pretrained(config.CLIP_MODEL)
            self.clip_processor = CLIPProcessor.from_pretrained(
                config.CLIP_MODEL,
                use_fast=False
            )
            self.clip_model.to(self.device)
        return self.clip_model, self.clip_processor
    
    def encode_text(self, text):
        """编码文本为向量"""
        model = self.load_text_model()
        embedding = model.encode(text, convert_to_tensor=True)
        return embedding.cpu().numpy()
    
    def encode_image_with_clip(self, image_path):
        """使用CLIP编码图像"""
        model, processor = self.load_clip_model()
        image = Image.open(image_path).convert("RGB")
        inputs = processor(images=image, return_tensors="pt").to(self.device)
        
        with torch.no_grad():
            image_features = model.get_image_features(**inputs)
        
        return image_features.cpu().numpy().flatten()
    
    def encode_text_with_clip(self, text):
        """CLIP文本编码"""
        model, processor = self.load_clip_model()
        inputs = processor(text=text, return_tensors="pt", padding=True).to(self.device)
        
        with torch.no_grad():
            text_features = model.get_text_features(**inputs)
        
        return text_features.cpu().numpy().flatten()

