import os
import sys

# 添加python-agent目录到系统路径
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "python-agent"))

from rag_utils import DocumentSplitter, MilvusManager

# 测试RAG系统初始化
def test_rag_init():
    print("=== 测试RAG系统初始化 ===")
    
    # 读取阿里开发手册
    manual_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "阿里开发手册.md")
    print(f"尝试读取阿里开发手册: {manual_path}")
    
    if os.path.exists(manual_path):
        with open(manual_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        print(f"成功读取阿里开发手册，文件大小: {len(content)} 字符")
        
        # 分片文档
        splitter = DocumentSplitter(chunk_size=500, overlap_size=100)
        chunks = splitter.split_document(content)
        
        print(f"阿里开发手册分片完成，共 {len(chunks)} 个分片")
        
        # 存储到Milvus
        try:
            pass  # 占位语句，确保try块不为空
            print("正在连接Milvus...")
            milvus = MilvusManager()
            print("成功连接Milvus")
            
            print("正在插入数据...")
            milvus.insert_data(chunks)
            print("数据插入成功")
            
            # 测试搜索
            test_query = "命名规范"
            print(f"正在搜索: {test_query}")
            results = milvus.search(test_query, top_k=3)
            print(f"搜索完成，找到 {len(results)} 个结果")
            
            for i, result in enumerate(results, 1):
                print(f"{i}. 相似度: {result['distance']:.4f}")
                print(f"   内容: {result['content'][:100]}...")
            
            milvus.close()
            print("测试完成")
        except Exception as milvus_error:
            print(f"Milvus操作失败: {str(milvus_error)}")
    else:
        print(f"阿里开发手册不存在，路径: {manual_path}")

if __name__ == "__main__":
    test_rag_init()
