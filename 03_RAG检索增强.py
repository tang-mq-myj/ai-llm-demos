'''
简单 RAG（检索增强生成）Demo
=============================
纯 Python 实现，无需安装额外依赖，无需 API Key

RAG 核心流程：
1. 文档加载    → 准备知识库
2. 文档切分    → 把长文档切成小块
3. 向量化      → 把文本转成向量（本文用词频向量模拟）
4. 检索        → 根据用户问题，找到最相关的文档块
5. 生成回答    → 把检索到的内容拼入提示词，生成回答

生产环境中：
- 向量化用 sentence-transformers / OpenAI Embedding API
- 向量检索用 FAISS / Chroma / Weaviate
- 生成回答用 OpenAI / Claude / 本地 Ollama
'''

import math
import re
from collections import Counter

# ========================================
# 第一部分：知识库（模拟文档数据）
# ========================================

# 模拟5篇文档，实际项目中从文件/数据库加载
DOCUMENTS = [
    "Python是一种高级编程语言，由Guido van Rossum于1989年创建。Python强调代码可读性和简洁性，适合初学者学习。",
    "链表是一种线性数据结构，由节点组成。每个节点包含数据域和指针域，指针指向下一个节点。链表的特点是插入和删除操作高效。",
    "Docker是一个容器化平台，可以将应用及其依赖打包到容器中运行。Docker解决了环境一致性问题，广泛应用于微服务部署。",
    "RAG是检索增强生成的缩写，通过检索外部知识库来增强大模型的回答能力。RAG由检索和生成两个阶段组成，能有效减少模型幻觉。",
    "向量数据库专门用于存储和检索向量数据，常见的有FAISS、Chroma、Weaviate。向量数据库是RAG系统的核心组件之一。",
]


# ========================================
# 第二部分：文本预处理工具
# ========================================

def tokenize(text):
    """简单的中文分词：去除标点后，逐字切分（中文按字，英文按字母）"""
    # 去除标点符号和空格
    text = re.sub(r'[，。、；：！？\s,.!?;:()（）]', '', text)
    # 逐字符切分
    return list(text)


def text_to_vector(text):
    """将文本转换为词频向量（词 → 出现次数）"""
    tokens = tokenize(text)
    return Counter(tokens)


# ========================================
# 第三部分：向量化 + 相似度计算
# ========================================

def cosine_similarity(vec1, vec2):
    """计算两个向量的余弦相似度"""
    # 找到所有出现过的词
    all_words = set(vec1.keys()) | set(vec2.keys())
    # 计算点积
    dot_product = sum(vec1.get(word, 0) * vec2.get(word, 0) for word in all_words)
    # 计算向量长度
    magnitude1 = math.sqrt(sum(v ** 2 for v in vec1.values()))
    magnitude2 = math.sqrt(sum(v ** 2 for v in vec2.values()))
    # 避免除零
    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0
    return dot_product / (magnitude1 * magnitude2)


# ========================================
# 第四部分：RAG 核心 —— 检索
# ========================================

class SimpleRAG:
    def __init__(self, documents):
        self.documents = documents
        # 预计算所有文档的向量
        self.doc_vectors = [text_to_vector(doc) for doc in documents]
        print(f'知识库已加载：{len(documents)} 篇文档')

    def retrieve(self, query, top_k=2):
        """根据用户问题检索最相关的文档"""
        query_vector = text_to_vector(query)
        # 计算查询与每篇文档的相似度
        scores = []
        for i, doc_vec in enumerate(self.doc_vectors):
            score = cosine_similarity(query_vector, doc_vec)
            scores.append((i, score))
        # 按相似度降序排序
        scores.sort(key=lambda x: x[1], reverse=True)
        # 返回前 top_k 篇
        results = []
        for i, score in scores[:top_k]:
            results.append({
                'doc_index': i,
                'score': round(score, 4),
                'content': self.documents[i]
            })
        return results

    def generate(self, query, top_k=2):
        """RAG 完整流程：检索 + 生成回答"""
        print(f'\n{"="*60}')
        print(f'用户问题：{query}')
        print(f'{"="*60}')

        # 第一步：检索
        print(f'\n--- 第一步：检索相关文档 ---')
        results = self.retrieve(query, top_k)
        for r in results:
            print(f'  [文档{r["doc_index"]}] 相似度: {r["score"]} | {r["content"][:30]}...')

        # 第二步：组装上下文
        print(f'\n--- 第二步：组装上下文 ---')
        context = '\n'.join([r['content'] for r in results])
        print(f'  上下文：{context[:50]}...')

        # 第三步：生成回答
        # 实际项目中这里调用 LLM API，这里用模板模拟
        print(f'\n--- 第三步：生成回答 ---')
        prompt = f'基于以下知识回答问题。\n\n知识：{context}\n\n问题：{query}'
        print(f'  Prompt：\n  {prompt}')

        # 模拟 LLM 生成（实际项目中替换为 API 调用）
        answer = self._mock_llm_answer(query, results)
        print(f'\n  回答：{answer}')
        return answer

    def _mock_llm_answer(self, query, results):
        """模拟 LLM 生成回答（实际项目中替换为真正的 LLM API 调用）"""
        if not results:
            return '抱歉，知识库中没有找到相关内容。'
        # 简单模拟：返回最相关文档的内容
        best = results[0]
        return f'根据知识库检索，{best["content"]}'

    def chat(self):
        """交互式问答循环"""
        print('\n' + '=' * 60)
        print('  Simple RAG 问答系统（输入 quit 退出）')
        print('=' * 60)
        while True:
            query = input('\n请输入问题：').strip()
            if query.lower() in ('quit', 'exit', 'q'):
                print('再见！')
                break
            if not query:
                continue
            self.generate(query)


# ========================================
# 第五部分：测试
# ========================================

if __name__ == '__main__':
    # 创建 RAG 实例
    rag = SimpleRAG(DOCUMENTS)

    # 测试几个问题
    rag.generate('什么是Python？')
    rag.generate('链表有什么特点？')
    rag.generate('RAG是什么意思？')
    rag.generate('向量数据库有哪些？')
    rag.generate('Docker有什么用？')

    # 进入交互式问答
    rag.chat()
