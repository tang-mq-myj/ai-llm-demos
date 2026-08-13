'''
简单 Embedding 向量搜索 Demo
==============================
纯 Python 实现，无需安装额外依赖，无需 API Key

Embedding 核心概念：
- 把文本转换成数字向量，让计算机能"理解"语义
- 语义相近的文本，向量也相近（距离小/相似度高）
- 是 RAG、语义搜索、推荐系统的基础

本 Demo 展示：
1. 文本如何被向量化（词袋模型 + TF-IDF 思想）
2. 向量空间中相似度的计算
3. Top-K 检索（找最相关的文档）
4. 可视化展示向量空间

生产环境中：
- Embedding 用 OpenAI text-embedding-ada-002 / sentence-transformers
- 向量维度通常 768~1536 维
- 向量检索用 FAISS / Chroma / Milvus
'''

import math
import re
from collections import Counter

# ========================================
# 第一部分：文本预处理
# ========================================

def tokenize(text):
    """逐字符切分（适用于中文）"""
    text = re.sub(r'[，。、；：！？\s,.!?;:()（）""'']', '', text)
    return list(text)


# ========================================
# 第二部分：Embedding —— 文本向量化
# ========================================

class SimpleEmbedding:
    """
    简单 Embedding 模型
    使用词袋模型（Bag of Words）将文本转为固定维度向量

    原理：
    1. 收集所有出现过的字符，建立词汇表（每个字符一个维度）
    2. 对每段文本，统计每个字符出现的次数
    3. 用 TF-IDF 加权（常见字权重低，稀有字权重高）
    4. 输出固定维度的向量
    """

    def __init__(self):
        self.vocabulary = {}  # 词汇表：{字符: 索引}
        self.idf = {}         # 逆文档频率：{字符: idf值}

    def fit(self, documents):
        """训练：建立词汇表 + 计算 IDF"""
        # 建立词汇表
        all_chars = set()
        for doc in documents:
            all_chars.update(tokenize(doc))

        self.vocabulary = {char: idx for idx, char in enumerate(sorted(all_chars))}
        vocab_size = len(self.vocabulary)

        # 计算 IDF（逆文档频率）
        # IDF(char) = log(文档总数 / 包含该字符的文档数)
        doc_count = len(documents)
        for char in self.vocabulary:
            count = sum(1 for doc in documents if char in tokenize(doc))
            self.idf[char] = math.log((doc_count + 1) / (count + 1)) + 1

        print(f'Embedding 模型训练完成:')
        print(f'  词汇表大小: {vocab_size} 维')
        print(f'  训练文档数: {doc_count}')
        return self

    def embed(self, text):
        """
        将文本转换为向量
        向量第 i 维 = TF(字符i) * IDF(字符i)
        """
        tokens = tokenize(text)
        token_count = Counter(tokens)
        vector = [0.0] * len(self.vocabulary)

        for char, count in token_count.items():
            if char in self.vocabulary:
                idx = self.vocabulary[char]
                tf = count / len(tokens)  # 词频
                vector[idx] = tf * self.idf[char]

        return vector

    def embed_batch(self, texts):
        """批量向量化"""
        return [self.embed(text) for text in texts]


# ========================================
# 第三部分：向量相似度计算
# ========================================

def cosine_similarity(vec1, vec2):
    """余弦相似度：衡量两个向量的方向一致性"""
    dot = sum(a * b for a, b in zip(vec1, vec2))
    norm1 = math.sqrt(sum(a * a for a in vec1))
    norm2 = math.sqrt(sum(b * b for b in vec2))
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)

def euclidean_distance(vec1, vec2):
    """欧氏距离：衡量两个向量的绝对距离"""
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(vec1, vec2)))


# ========================================
# 第四部分：向量数据库（存储 + 检索）
# ========================================

class VectorStore:
    """简易向量数据库"""

    def __init__(self, embedding_model):
        self.model = embedding_model
        self.documents = []    # 原始文本
        self.vectors = []      # 向量

    def add(self, documents):
        """添加文档：文本 → 向量 → 存储"""
        self.documents.extend(documents)
        vectors = self.model.embed_batch(documents)
        self.vectors.extend(vectors)
        print(f'已添加 {len(documents)} 篇文档，共存储 {len(self.documents)} 篇')

    def search(self, query, top_k=3, metric='cosine'):
        """
        向量检索：
        1. 把查询文本转成向量
        2. 与所有文档向量计算相似度
        3. 返回 Top-K 最相关的文档
        """
        query_vec = self.model.embed(query)
        scores = []

        for i, doc_vec in enumerate(self.vectors):
            if metric == 'cosine':
                score = cosine_similarity(query_vec, doc_vec)
            else:
                score = -euclidean_distance(query_vec, doc_vec)  # 距离越小越相似
            scores.append((i, score))

        # 降序排序，取 Top-K
        scores.sort(key=lambda x: x[1], reverse=True)
        results = []
        for i, score in scores[:top_k]:
            results.append({
                'index': i,
                'score': round(score, 4),
                'content': self.documents[i],
            })
        return results


# ========================================
# 第五部分：测试 + 可视化
# ========================================

if __name__ == '__main__':
    # 知识库文档
    documents = [
        'Python是一种高级编程语言，由Guido van Rossum创建',
        'Java是一种面向对象的编程语言，由Sun公司开发',
        '链表是一种线性数据结构，由节点组成',
        '栈是一种后进先出的数据结构',
        '队列是一种先进先出的数据结构',
        'Docker是容器化平台，用于应用部署',
        'Kubernetes是容器编排工具，管理集群',
        'RAG通过检索知识库增强大模型回答',
        'Agent是能自主调用工具完成任务的智能体',
        'Transformer是深度学习模型架构，用于自然语言处理',
    ]

    print('='*60)
    print('  Embedding 向量搜索 Demo')
    print('='*60)

    # 第一步：训练 Embedding 模型
    print('\n--- 第一步：训练 Embedding 模型 ---')
    model = SimpleEmbedding()
    model.fit(documents)

    # 第二步：查看向量化结果
    print('\n--- 第二步：文本向量化示例 ---')
    sample_text = 'Python编程语言'
    sample_vec = model.embed(sample_text)
    # 只显示非零维度
    non_zero = [(i, round(v, 4)) for i, v in enumerate(sample_vec) if v != 0]
    print(f'  文本: "{sample_text}"')
    print(f'  向量维度: {len(sample_vec)}')
    print(f'  非零维度: {non_zero}')

    # 第三步：构建向量数据库
    print('\n--- 第三步：构建向量数据库 ---')
    store = VectorStore(model)
    store.add(documents)

    # 第四步：向量检索测试
    print('\n--- 第四步：向量检索测试 ---')
    queries = [
        '什么是Python',
        '数据结构有哪些',
        '容器技术是什么',
        'AI大模型相关技术',
    ]

    for query in queries:
        print(f'\n  查询: "{query}"')
        results = store.search(query, top_k=3)
        print(f'  Top-3 结果:')
        for r in results:
            print(f'    [{r["index"]}] 相似度={r["score"]} | {r["content"]}')

    # 第五步：对比不同相似度度量
    print('\n--- 第五步：对比相似度度量 ---')
    query = '编程语言'
    print(f'  查询: "{query}"')
    cosine_results = store.search(query, top_k=3, metric='cosine')
    euclidean_results = store.search(query, top_k=3, metric='euclidean')
    print(f'  余弦相似度 Top-3: {[r["content"][:10] for r in cosine_results]}')
    print(f'  欧氏距离   Top-3: {[r["content"][:10] for r in euclidean_results]}')

    # 第六步：向量空间可视化（文本形式）
    print('\n--- 第六步：向量空间关系图 ---')
    pairs = [
        ('Python编程', 'Java编程'),
        ('Python编程', '链表结构'),
        ('Docker容器', 'Kubernetes编排'),
        ('Docker容器', '链表结构'),
        ('RAG检索', 'Agent智能体'),
        ('RAG检索', '栈数据结构'),
    ]
    for text1, text2 in pairs:
        vec1 = model.embed(text1)
        vec2 = model.embed(text2)
        sim = cosine_similarity(vec1, vec2)
        # 用进度条可视化相似度
        bar_len = int(sim * 20)
        bar = '█' * bar_len + '░' * (20 - bar_len)
        print(f'  [{bar}] {sim:.4f}  "{text1}" ↔ "{text2}"')

    print(f'\n{"="*60}')
    print('  Embedding 核心知识点:')
    print('  1. 文本 → 向量：让计算机理解语义')
    print('  2. 相似度计算：余弦相似度（方向）、欧氏距离（距离）')
    print('  3. Top-K 检索：找最相关的文档')
    print('  4. 语义相近的文本，向量相似度高')
    print(f'{"="*60}')
