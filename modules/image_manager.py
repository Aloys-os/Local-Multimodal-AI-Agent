# -*- coding: utf-8 -*-
"""图像管理模块"""
import os
import shutil
import hashlib
from datetime import datetime
from PIL import Image
from tqdm import tqdm
import config
from modules.embeddings import EmbeddingManager
from modules.database import VectorDatabase

class ImageManager:
    """图像管理器"""
    
    def __init__(self):
        self.embedding_manager = EmbeddingManager()
        self.db = VectorDatabase()
        self.supported_formats = ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp']
    
    def get_file_id(self, file_path):
        """生成文件ID"""
        with open(file_path, 'rb') as f:
            file_hash = hashlib.md5(f.read()).hexdigest()
        return file_hash
    
    def add_image(self, image_path, copy_to_data=True):
        """添加图像"""
        if not os.path.exists(image_path):
            print(f"文件不存在: {image_path}")
            return False
        
        # 检查文件格式
        ext = os.path.splitext(image_path)[1].lower()
        if ext not in self.supported_formats:
            print(f"不支持的图像格式: {ext}")
            return False
        
        print(f"正在处理: {image_path}")
        
        # 生成ID
        image_id = self.get_file_id(image_path)
        
        # 检查是否已存在
        if self.db.image_exists(image_id):
            filename = os.path.basename(image_path)
            print(f"图像已存在，跳过: {filename}")
            return False
        
        # 目标路径
        filename = os.path.basename(image_path)
        target_path = os.path.join(config.IMAGES_DIR, filename)
        
        # 复制文件
        if copy_to_data and os.path.abspath(image_path) != os.path.abspath(target_path):
            counter = 1
            base_name, ext = os.path.splitext(filename)
            while os.path.exists(target_path):
                filename = f"{base_name}_{counter}{ext}"
                target_path = os.path.join(config.IMAGES_DIR, filename)
                counter += 1
            
            shutil.copy2(image_path, target_path)
            print(f"文件已复制到: {target_path}")
        else:
            target_path = image_path
        
        print("正在生成图像嵌入...")
        embedding = self.embedding_manager.encode_image_with_clip(target_path)
        
        # 保存到数据库
        try:
            img = Image.open(target_path)
            width, height = img.size
        except:
            width, height = 0, 0
        
        metadata = {
            "filename": filename,
            "path": target_path,
            "width": width,
            "height": height,
            "added_date": datetime.now().isoformat()
        }
        
        self.db.add_image(image_id, embedding, metadata)
        print(f"图像已成功添加到数据库 (ID: {image_id})")
        
        return True
    
    def batch_add_images(self, source_dir):
        """批量添加图像"""
        if not os.path.exists(source_dir):
            print(f"目录不存在: {source_dir}")
            return
        
        image_files = []
        for root, dirs, files in os.walk(source_dir):
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in self.supported_formats:
                    image_files.append(os.path.join(root, file))
        
        if not image_files:
            print("未找到图像文件")
            return
        
        print(f"找到 {len(image_files)} 个图像文件，开始批量处理...")
        
        # 批量处理
        success_count = 0
        for image_path in tqdm(image_files, desc="处理进度"):
            try:
                if self.add_image(image_path):
                    success_count += 1
            except Exception as e:
                print(f"\n处理失败 {image_path}: {e}")
        
        skipped_count = len(image_files) - success_count
        print(f"\n完成！成功处理 {success_count}/{len(image_files)} 个文件")
        if skipped_count > 0:
            print(f"跳过 {skipped_count} 个已存在的图像")
    
    def search_images(self, query, top_k=None):
        """以文搜图"""
        if top_k is None:
            top_k = config.TOP_K
        
        print(f"搜索查询: {query}")
        
        # 使用CLIP编码文本查询
        print("正在生成查询嵌入...")
        query_embedding = self.embedding_manager.encode_text_with_clip(query)
        results = self.db.search_images(query_embedding, top_k)
        
        # 格式化结果
        if results and results['ids'] and len(results['ids'][0]) > 0:
            result_count = len(results['ids'][0])
            if result_count == 1:
                print(f"\n找到最相关的图像:\n")
            else:
                print(f"\n找到 {result_count} 个相关图像:\n")
            
            for i, (image_id, metadata, distance) in enumerate(zip(
                results['ids'][0],
                results['metadatas'][0],
                results['distances'][0]
            ), 1):
                similarity = 1 - (distance / 2)
                
                if result_count == 1:
                    print(f"🖼️  {metadata['filename']}")
                    print(f"   尺寸: {metadata.get('width', 0)} x {metadata.get('height', 0)}")
                    print(f"   路径: {metadata['path']}")
                    print(f"   距离: {distance:.4f}")
                    print(f"   相似度: {similarity:.4f}")
                else:
                    print(f"{i}. {metadata['filename']}")
                    print(f"   尺寸: {metadata.get('width', 0)} x {metadata.get('height', 0)}")
                    print(f"   路径: {metadata['path']}")
                    print(f"   距离: {distance:.4f}")
                    print(f"   相似度: {similarity:.4f}")
                print()
        else:
            print("未找到相关图像")
        
        return results
    
    def clear_all_images(self, confirm=False):
        """清除所有图像"""
        if not confirm:
            print("警告: 此操作将删除所有图像文件和数据库记录！")
            print("提示: 使用 --confirm 参数确认执行此操作")
            return False
        
        # 清空数据库
        print("正在清空图像数据库...")
        try:
            all_images = self.db.get_all_images()
            count = len(all_images['ids']) if all_images and all_images['ids'] else 0
            
            if self.db.delete_image_collection():
                print(f"已从数据库删除 {count} 条图像记录并重建集合")
            else:
                print("重建集合失败")
        except Exception as e:
            print(f"清空数据库时出错: {e}")
        
        print("\n正在清空图像文件夹...")
        deleted_count = 0
        if os.path.exists(config.IMAGES_DIR):
            for filename in os.listdir(config.IMAGES_DIR):
                file_path = os.path.join(config.IMAGES_DIR, filename)
                try:
                    if os.path.isfile(file_path):
                        ext = os.path.splitext(filename)[1].lower()
                        if ext in self.supported_formats:
                            os.remove(file_path)
                            deleted_count += 1
                except Exception as e:
                    print(f"删除文件失败 {file_path}: {e}")
        
        print(f"已删除 {deleted_count} 个图像文件")
        print("\n清除完成！所有图像文件和数据库记录已删除。")
        return True
    
    def sync_database(self):
        """同步数据库，删除已不存在文件的记录"""
        print("正在扫描数据库中的图像记录...")
        
        try:
            # 获取所有图像记录
            all_images = self.db.get_all_images()
            
            if not all_images or not all_images['ids']:
                print("数据库中没有图像记录")
                return
            
            total_count = len(all_images['ids'])
            print(f"找到 {total_count} 条图像记录")
            
            # 检查每个文件是否存在
            deleted_ids = []
            for image_id, metadata in zip(all_images['ids'], all_images['metadatas']):
                file_path = metadata.get('path', '')
                if not os.path.exists(file_path):
                    deleted_ids.append((image_id, metadata.get('filename', 'Unknown')))
            
            # 删除无效记录
            if deleted_ids:
                print(f"\n发现 {len(deleted_ids)} 个文件已被删除，正在清理数据库...")
                for image_id, filename in deleted_ids:
                    self.db.delete_image(image_id)
                    print(f"  - 已删除记录: {filename}")
                
                print(f"\n数据库同步完成")
                print(f"  总记录: {total_count}")
                print(f"  已清理: {len(deleted_ids)}")
                print(f"  剩余: {total_count - len(deleted_ids)}")
            else:
                print("\n所有图像文件都存在，数据库无需更新")
        
        except Exception as e:
            print(f"同步数据库时出错: {e}")

