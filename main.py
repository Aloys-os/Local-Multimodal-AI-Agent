# -*- coding: utf-8 -*-
"""
本地多模态AI智能助手主程序
支持文献管理和图像管理功能
"""
import argparse
import sys
import os
from modules.paper_manager import PaperManager
from modules.image_manager import ImageManager

def main():
    parser = argparse.ArgumentParser(
        description='本地多模态AI智能助手',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
使用示例:
  # 添加单个论文
  python main.py add_paper paper.pdf --topics "CV,NLP"
  
  # 批量整理论文
  python main.py organize_papers ./papers_folder --topics "CV,NLP"
  
  # 搜索论文
  python main.py search_paper "Transformer architecture"
  
  # 清除所有论文（需要确认）
  python main.py clear_papers --confirm
  
  # 添加单个图像
  python main.py add_image image.jpg
  
  # 批量添加图像
  python main.py add_images ./images_folder
  
  # 以文搜图
  python main.py search_image "sunset on the beach"
  
  # 清除所有图像（需要确认）
  python main.py clear_images --confirm
  
  # 同步数据库（删除已不存在文件的记录）
  python main.py sync --all
  python main.py sync --papers
  python main.py sync --images
        '''
    )
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 添加论文命令
    parser_add = subparsers.add_parser('add_paper', help='添加并分类论文')
    parser_add.add_argument('path', help='PDF文件路径')
    parser_add.add_argument('--topics', help='可选主题列表，逗号分隔（如: CV,NLP）')
    
    # 批量整理论文命令
    parser_org = subparsers.add_parser('organize_papers', help='批量整理论文文件夹')
    parser_org.add_argument('directory', help='包含PDF文件的目录')
    parser_org.add_argument('--topics', help='可选主题列表，逗号分隔')
    
    # 搜索论文命令
    parser_search = subparsers.add_parser('search_paper', help='搜索论文')
    parser_search.add_argument('query', help='搜索查询（自然语言）')
    parser_search.add_argument('--top_k', type=int, default=1, help='返回结果数量（默认1）')
    
    # 添加图像命令
    parser_add_img = subparsers.add_parser('add_image', help='添加单个图像')
    parser_add_img.add_argument('path', help='图像文件路径')
    
    # 批量添加图像命令
    parser_add_imgs = subparsers.add_parser('add_images', help='批量添加图像')
    parser_add_imgs.add_argument('directory', help='包含图像的目录')
    
    # 搜索图像命令
    parser_search_img = subparsers.add_parser('search_image', help='以文搜图')
    parser_search_img.add_argument('query', help='搜索查询（自然语言描述）')
    parser_search_img.add_argument('--top_k', type=int, default=1, help='返回结果数量（默认1）')
    
    # 清除所有论文命令
    parser_clear = subparsers.add_parser('clear_papers', help='清除所有论文文件和数据库')
    parser_clear.add_argument('--confirm', action='store_true', help='确认执行清除操作')
    
    # 清除所有图像命令
    parser_clear_img = subparsers.add_parser('clear_images', help='清除所有图像文件和数据库')
    parser_clear_img.add_argument('--confirm', action='store_true', help='确认执行清除操作')
    
    # 同步数据库命令
    parser_sync = subparsers.add_parser('sync', help='同步数据库，删除已不存在文件的记录')
    parser_sync.add_argument('--papers', action='store_true', help='同步论文数据库')
    parser_sync.add_argument('--images', action='store_true', help='同步图像数据库')
    parser_sync.add_argument('--all', action='store_true', help='同步所有数据库')
    
    args = parser.parse_args()
    
    # 如果没有提供命令，显示帮助
    if not args.command:
        parser.print_help()
        return
    
    # 执行相应命令
    try:
        if args.command == 'add_paper':
            paper_manager = PaperManager()
            topics = args.topics.split(',') if args.topics else None
            paper_manager.add_paper(args.path, topics)
        
        elif args.command == 'organize_papers':
            paper_manager = PaperManager()
            topics = args.topics.split(',') if args.topics else None
            paper_manager.batch_organize(args.directory, topics)
        
        elif args.command == 'search_paper':
            paper_manager = PaperManager()
            paper_manager.search_papers(args.query, args.top_k)
        
        elif args.command == 'add_image':
            image_manager = ImageManager()
            image_manager.add_image(args.path)
        
        elif args.command == 'add_images':
            image_manager = ImageManager()
            image_manager.batch_add_images(args.directory)
        
        elif args.command == 'search_image':
            image_manager = ImageManager()
            image_manager.search_images(args.query, args.top_k)
        
        elif args.command == 'clear_papers':
            paper_manager = PaperManager()
            paper_manager.clear_all_papers(args.confirm)
        
        elif args.command == 'clear_images':
            image_manager = ImageManager()
            image_manager.clear_all_images(args.confirm)
        
        elif args.command == 'sync':
            # 如果没有指定任何参数，默认同步所有
            if not args.papers and not args.images and not args.all:
                args.all = True
            
            if args.all or args.papers:
                print("=" * 50)
                print("同步论文数据库")
                print("=" * 50)
                paper_manager = PaperManager()
                paper_manager.sync_database()
            
            if args.all or args.images:
                if args.all or args.papers:
                    print()  # 空行分隔
                print("=" * 50)
                print("同步图像数据库")
                print("=" * 50)
                image_manager = ImageManager()
                image_manager.sync_database()
    
    except KeyboardInterrupt:
        print("\n\n操作已取消")
        sys.exit(0)
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()

