import os
import re
from typing import List, Dict, Tuple
import numpy as np
from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType
from pymilvus import utility

class DocumentSplitter:
    """文档分片器，支持部分重叠以完善语义"""
    
    def __init__(self, chunk_size: int = 500, overlap_size: int = 100):
        """
        初始化文档分片器
        :param chunk_size: 每个分片的大小
        :param overlap_size: 分片之间的重叠大小
        """
        self.chunk_size = chunk_size
        self.overlap_size = overlap_size
    
    def split_document(self, content: str) -> List[str]:
        """
        分片文档，支持部分重叠
        :param content: 文档内容
        :return: 分片列表
        """
        # 按段落分割
        paragraphs = self._split_into_paragraphs(content)
        
        # 合并段落并分片
        chunks = []
        current_chunk = ""
        
        for paragraph in paragraphs:
            if len(current_chunk) + len(paragraph) <= self.chunk_size:
                current_chunk += paragraph + "\n"
            else:
                # 添加当前分片
                chunks.append(current_chunk.strip())
                
                # 保留重叠部分
                overlap = current_chunk[-self.overlap_size:] if len(current_chunk) > self.overlap_size else current_chunk
                current_chunk = overlap + paragraph + "\n"
        
        # 添加最后一个分片
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def _split_into_paragraphs(self, content: str) -> List[str]:
        """
        将文档分割为段落
        :param content: 文档内容
        :return: 段落列表
        """
        # 按多个换行符分割段落
        paragraphs = re.split(r'\n\s*\n', content)
        # 过滤空段落
        paragraphs = [p.strip() for p in paragraphs if p.strip()]
        return paragraphs

class MilvusManager:
    """Milvus向量库管理器"""
    
    def __init__(self, host: str = "localhost", port: str = "19530"):
        """
        初始化Milvus管理器
        :param host: Milvus服务地址
        :param port: Milvus服务端口
        """
        self.host = host
        self.port = port
        self.collection_name = "alibaba_development_manual"
        self._connect()
        self._create_collection()
    
    def _connect(self):
        """连接到Milvus服务"""
        connections.connect("default", host=self.host, port=self.port)
    
    def _create_collection(self):
        """创建向量集合"""
        # 定义字段
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="content", dtype=DataType.VARCHAR, max_length=3000),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=768)
        ]
        
        # 创建集合
        schema = CollectionSchema(fields, "阿里巴巴开发手册向量库")
        
        # 如果集合已存在，删除后重新创建
        if utility.has_collection(self.collection_name):
            Collection(self.collection_name).drop()
        
        self.collection = Collection(self.collection_name, schema)
    
    def insert_data(self, chunks: List[str]):
        """
        插入数据到Milvus
        :param chunks: 文档分片列表
        """
        # 生成嵌入向量（这里使用随机向量作为示例，实际应用中应使用真实的嵌入模型）
        embeddings = [np.random.rand(768).tolist() for _ in chunks]
        
        # 准备数据
        data = [
            chunks,  # content
            embeddings  # embedding
        ]
        
        # 插入数据
        self.collection.insert(data)
        
        # 创建索引
        index_params = {
            "index_type": "IVF_FLAT",
            "metric_type": "L2",
            "params": {"nlist": 100}
        }
        self.collection.create_index("embedding", index_params)
        
        # 加载集合到内存
        self.collection.load()
    
    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        """
        搜索相关文档
        :param query: 查询文本
        :param top_k: 返回结果数量
        :return: 搜索结果
        """
        # 生成查询向量（这里使用随机向量作为示例）
        query_embedding = np.random.rand(768).tolist()
        
        # 搜索
        search_params = {"metric_type": "L2", "params": {"nprobe": 10}}
        results = self.collection.search(
            [query_embedding],
            "embedding",
            search_params,
            limit=top_k,
            output_fields=["content"]
        )
        
        # 处理结果
        search_results = []
        for hits in results:
            for hit in hits:
                search_results.append({
                    "content": hit.entity.get("content"),
                    "distance": hit.distance
                })
        
        return search_results
    
    def close(self):
        """关闭连接"""
        connections.disconnect("default")

# 示例使用
def process_alibaba_manual():
    """处理阿里巴巴开发手册"""
    # 读取文档
    manual_path = "../阿里开发手册.md"
    if not os.path.exists(manual_path):
        print(f"文档不存在: {manual_path}")
        return
    
    with open(manual_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # 分片文档
    splitter = DocumentSplitter(chunk_size=500, overlap_size=100)
    chunks = splitter.split_document(content)
    
    print(f"文档分片完成，共 {len(chunks)} 个分片")
    
    # 存储到Milvus
    try:
        milvus = MilvusManager()
        milvus.insert_data(chunks)
        print("数据存储到Milvus成功")
        
        # 测试搜索
        test_query = "命名规范"
        results = milvus.search(test_query, top_k=3)
        print(f"\n搜索 '{test_query}' 的结果:")
        for i, result in enumerate(results, 1):
            print(f"{i}. 相似度: {result['distance']:.4f}")
            print(f"   内容: {result['content'][:100]}...")
        
        milvus.close()
    except Exception as e:
        print(f"Milvus操作失败: {str(e)}")

if __name__ == "__main__":
    process_alibaba_manual()