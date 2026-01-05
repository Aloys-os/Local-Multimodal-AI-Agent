# -*- coding: utf-8 -*-
"""文献管理模块"""
import os
import shutil
import hashlib
from datetime import datetime
import PyPDF2
import pdfplumber
from tqdm import tqdm
import config
from modules.embeddings import EmbeddingManager
from modules.database import VectorDatabase

class PaperManager:
    """论文管理器"""
    
    def __init__(self):
        self.embedding_manager = EmbeddingManager()
        self.db = VectorDatabase()
    
    def extract_text_from_pdf(self, pdf_path):
        """提取PDF文本"""
        text = ""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages[:10]:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except:
            try:
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page_num in range(min(10, len(pdf_reader.pages))):
                        text += pdf_reader.pages[page_num].extract_text() + "\n"
            except Exception as e:
                print(f"无法提取PDF文本: {e}")
        
        return text.strip()
    
    def get_file_id(self, file_path):
        """生成文件ID"""
        with open(file_path, 'rb') as f:
            file_hash = hashlib.md5(f.read()).hexdigest()
        return file_hash
    
    def classify_paper(self, text, topics):
        """论文分类"""
        text_lower = text.lower()
        
        # 关键词映射
        topic_keywords = {
            "CV": ["computer vision", "image", "object detection", "segmentation", 
                   "cnn", "convolutional", "visual", "video", "yolo", "rcnn",
                   "recognition", "classification", "pixel", "feature extraction"],
            "NLP": ["natural language", "text", "nlp", "language model", "bert", 
                    "transformer", "gpt", "token", "embedding", "semantic",
                    "attention", "seq2seq", "translation", "sentiment"],
            "DL": ["deep learning", "neural network", "deep neural", "backpropagation",
                   "gradient", "optimization", "loss function", "training",
                   "generative", "gan", "vae", "autoencoder", "reinforcement learning",
                   "machine learning", "batch normalization", "dropout"]
        }
        
        # 计算每个主题的匹配分数
        scores = {}
        for topic in topics:
            if topic in topic_keywords:
                count = sum(text_lower.count(keyword) for keyword in topic_keywords[topic])
                scores[topic] = count
        
        # 返回最高分的主题，如果都没匹配到则默认为Other
        if scores:
            best_topic = max(scores, key=scores.get)
            if scores[best_topic] > 0:
                return best_topic
        
        return "Other"
    
    def add_paper(self, pdf_path, topics=None):
        """添加论文并分类"""
        if not os.path.exists(pdf_path):
            print(f"文件不存在: {pdf_path}")
            return False
        
        if not pdf_path.lower().endswith('.pdf'):
            print("只支持PDF文件")
            return False
        
        print(f"正在处理: {pdf_path}")
        
        # 生成ID
        paper_id = self.get_file_id(pdf_path)
        
        # 检查是否已存在
        if self.db.paper_exists(paper_id):
            filename = os.path.basename(pdf_path)
            print(f"论文已存在，跳过: {filename}")
            return False
        
        # 提取文本
        text = self.extract_text_from_pdf(pdf_path)
        if not text:
            print("警告: 无法提取PDF文本内容")
            text = os.path.basename(pdf_path)
        
        # 分类
        if topics is None:
            topics = config.PAPER_TOPICS
        
        topic = self.classify_paper(text, topics)
        print(f"分类结果: {topic}")
        
        # 目标路径
        filename = os.path.basename(pdf_path)
        target_dir = os.path.join(config.PAPERS_DIR, topic)
        target_path = os.path.join(target_dir, filename)
        
        # 复制文件
        if os.path.abspath(pdf_path) != os.path.abspath(target_path):
            shutil.copy2(pdf_path, target_path)
            print(f"文件已复制到: {target_path}")
        
        # 生成嵌入
        print("正在生成文本嵌入...")
        embedding = self.embedding_manager.encode_text(text[:1000])
        
        # 保存到数据库
        metadata = {
            "filename": filename,
            "path": target_path,
            "topic": topic,
            "added_date": datetime.now().isoformat()
        }
        
        self.db.add_paper(paper_id, embedding, metadata, text[:500])
        print(f"论文已成功添加到数据库 (ID: {paper_id})")
        
        return True
    
    def batch_organize(self, source_dir, topics=None):
        """批量整理论文"""
        if not os.path.exists(source_dir):
            print(f"目录不存在: {source_dir}")
            return
        
        # 查找PDF文件
        pdf_files = []
        for root, dirs, files in os.walk(source_dir):
            for file in files:
                if file.lower().endswith('.pdf'):
                    pdf_files.append(os.path.join(root, file))
        
        if not pdf_files:
            print("未找到PDF文件")
            return
        
        print(f"找到 {len(pdf_files)} 个PDF文件，开始批量处理...")
        
        # 批量处理
        success_count = 0
        for pdf_path in tqdm(pdf_files, desc="处理进度"):
            try:
                if self.add_paper(pdf_path, topics):
                    success_count += 1
            except Exception as e:
                print(f"\n处理失败 {pdf_path}: {e}")
        
        skipped_count = len(pdf_files) - success_count
        print(f"\n完成！成功处理 {success_count}/{len(pdf_files)} 个文件")
        if skipped_count > 0:
            print(f"跳过 {skipped_count} 个已存在的论文")
    
    def search_papers(self, query, top_k=None):
        """搜索论文"""
        if top_k is None:
            top_k = config.TOP_K
        
        print(f"搜索查询: {query}")
        
        # 生成查询嵌入
        query_embedding = self.embedding_manager.encode_text(query)
        results = self.db.search_papers(query_embedding, top_k)
        
        # 格式化结果
        if results and results['ids'] and len(results['ids'][0]) > 0:
            result_count = len(results['ids'][0])
            if result_count == 1:
                print(f"\n找到最相关的论文:\n")
            else:
                print(f"\n找到 {result_count} 个相关论文:\n")
            
            for i, (paper_id, metadata, distance) in enumerate(zip(
                results['ids'][0], 
                results['metadatas'][0],
                results['distances'][0]
            ), 1):
                similarity = 1 - (distance / 2)
                
                if result_count == 1:
                    print(f"📄 {metadata['filename']}")
                    print(f"   主题: {metadata['topic']}")
                    print(f"   路径: {metadata['path']}")
                    print(f"   距离: {distance:.4f}")
                    print(f"   相似度: {similarity:.4f}")
                else:
                    print(f"{i}. {metadata['filename']}")
                    print(f"   主题: {metadata['topic']}")
                    print(f"   路径: {metadata['path']}")
                    print(f"   距离: {distance:.4f}")
                    print(f"   相似度: {similarity:.4f}")
                print()
        else:
            print("未找到相关论文")
        
        return results
    
    def clear_all_papers(self, confirm=False):
        """清除所有论文"""
        if not confirm:
            print("警告: 此操作将删除所有论文文件和数据库记录！")
            print("提示: 使用 --confirm 参数确认执行此操作")
            return False
        
        import shutil
        
        # 清空数据库
        print("正在清空论文数据库...")
        try:
            all_papers = self.db.get_all_papers()
            count = len(all_papers['ids']) if all_papers and all_papers['ids'] else 0
            
            if self.db.delete_paper_collection():
                print(f"已从数据库删除 {count} 条论文记录并重建集合")
            else:
                print("重建集合失败")
        except Exception as e:
            print(f"清空数据库时出错: {e}")
        
        print("\n正在清空论文文件夹...")
        deleted_count = 0
        for topic in config.PAPER_TOPICS:
            topic_dir = os.path.join(config.PAPERS_DIR, topic)
            if os.path.exists(topic_dir):
                # 删除文件夹中的所有文件
                for filename in os.listdir(topic_dir):
                    file_path = os.path.join(topic_dir, filename)
                    try:
                        if os.path.isfile(file_path):
                            os.remove(file_path)
                            deleted_count += 1
                    except Exception as e:
                        print(f"删除文件失败 {file_path}: {e}")
        
        print(f"已删除 {deleted_count} 个论文文件")
        print("\n清除完成！所有论文文件和数据库记录已删除。")
        return True
    
    def sync_database(self):
        """同步数据库"""
        print("正在扫描数据库中的论文记录...")
        
        try:
            # 获取所有论文记录
            all_papers = self.db.get_all_papers()
            
            if not all_papers or not all_papers['ids']:
                print("数据库中没有论文记录")
                return
            
            total_count = len(all_papers['ids'])
            print(f"找到 {total_count} 条论文记录")
            
            # 检查每个文件是否存在
            deleted_ids = []
            for paper_id, metadata in zip(all_papers['ids'], all_papers['metadatas']):
                file_path = metadata.get('path', '')
                if not os.path.exists(file_path):
                    deleted_ids.append((paper_id, metadata.get('filename', 'Unknown')))
            
            # 删除无效记录
            if deleted_ids:
                print(f"\n发现 {len(deleted_ids)} 个文件已被删除，正在清理数据库...")
                for paper_id, filename in deleted_ids:
                    self.db.delete_paper(paper_id)
                    print(f"  - 已删除记录: {filename}")
                
                print(f"\n数据库同步完成")
                print(f"  总记录: {total_count}")
                print(f"  已清理: {len(deleted_ids)}")
                print(f"  剩余: {total_count - len(deleted_ids)}")
            else:
                print("\n所有论文文件都存在，数据库无需更新")
        
        except Exception as e:
            print(f"同步数据库时出错: {e}")

