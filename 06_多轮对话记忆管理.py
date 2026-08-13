'''
简单多轮对话 + 记忆管理 Demo
==============================
纯 Python 实现，无需安装额外依赖，无需 API Key

多轮对话核心概念：
- LLM 本身是无状态的（每次调用独立）
- "记忆"= 把历史对话作为上下文传给 LLM
- 上下文有长度限制（Token 上限），需要管理记忆

本 Demo 展示：
1. 对话历史的存储和管理
2. Token 计数（简化版）
3. 上下文窗口截断策略（保留最近N轮）
4. 系统提示词（System Prompt）的作用
5. 记忆对多轮对话的影响

生产环境中：
- Token 计数用 tiktoken 库（OpenAI官方）
- 记忆管理用 LangChain Memory / 自定义缓冲区
- 长对话用摘要记忆（Summary Memory）
'''

import datetime

# ========================================
# 第一部分：Token 计数器（简化版）
# ========================================

class TokenCounter:
    """
    简化版 Token 计数器
    实际：中文约1字=1-2 token，英文约4字符=1 token
    这里简化：1个字符 = 1个 token（近似）
    """

    @staticmethod
    def count(text):
        """计算文本的 token 数"""
        return len(text)

    @staticmethod
    def count_messages(messages):
        """计算消息列表的总 token 数"""
        total = 0
        for msg in messages:
            # 每条消息额外约4 token（角色标记等开销）
            total += TokenCounter.count(msg['content']) + 4
        return total


# ========================================
# 第二部分：记忆管理器
# ========================================

class MemoryManager:
    """
    对话记忆管理器
    负责存储、截断、摘要历史对话
    """

    def __init__(self, max_tokens=500, system_prompt=None):
        self.max_tokens = max_tokens  # 上下文窗口大小
        self.system_prompt = system_prompt or '你是一个友好的AI助手。'
        self.messages = []  # 历史消息列表

        # 初始化系统提示词
        self.messages.append({
            'role': 'system',
            'content': self.system_prompt
        })

    def add_message(self, role, content):
        """添加一条消息到记忆"""
        self.messages.append({'role': role, 'content': content})
        # 检查是否超出窗口
        self._truncate()

    def _truncate(self):
        """
        截断策略：当总 token 超限时，删除最早的对话（保留 system prompt）
        实际项目中还有：摘要记忆、滑动窗口+摘要等策略
        """
        while TokenCounter.count_messages(self.messages) > self.max_tokens:
            # 保留 system prompt（第一条），删除第二条
            if len(self.messages) <= 1:
                break
            removed = self.messages.pop(1)
            print(f'  [记忆管理] 截断旧消息: [{removed["role"]}] {removed["content"][:20]}...')

    def get_context(self):
        """获取当前上下文（传给 LLM 的消息列表）"""
        return self.messages.copy()

    def get_token_count(self):
        """获取当前上下文的 token 数"""
        return TokenCounter.count_messages(self.messages)

    def clear(self):
        """清空记忆（保留 system prompt）"""
        self.messages = [self.messages[0]]  # 只保留 system
        print(f'  [记忆管理] 记忆已清空')

    def get_summary(self):
        """获取对话摘要（模拟，实际由 LLM 生成）"""
        user_messages = [m['content'] for m in self.messages if m['role'] == 'user']
        if not user_messages:
            return '暂无对话历史'
        return f'已进行 {len(user_messages)} 轮对话，话题: {", ".join(user_messages[:3])}'


# ========================================
# 第三部分：多轮对话机器人
# ========================================

class ChatBot:
    """
    带记忆的多轮对话机器人

    展示 LLM 多轮对话的原理：
    1. 用户输入 → 加入记忆
    2. 把整个记忆（历史对话）作为上下文发给 LLM
    3. LLM 根据上下文生成回答
    4. 回答加入记忆 → 等待下一轮输入
    """

    def __init__(self, name='小智', max_tokens=500, system_prompt=None):
        self.name = name
        self.memory = MemoryManager(max_tokens, system_prompt)
        print(f'ChatBot [{name}] 已启动')
        print(f'  上下文窗口: {max_tokens} tokens')
        print(f'  系统提示词: "{self.memory.system_prompt}"')

    def _mock_llm_response(self, user_input):
        """
        模拟 LLM 生成回答
        实际项目中调用：
        response = client.chat.completions.create(
            model="gpt-4",
            messages=self.memory.get_context()
        )

        这里用简单规则模拟，重点展示"记忆如何影响回答"
        """
        context = self.memory.get_context()
        history = [m for m in context if m['role'] == 'user']

        # 模拟：检查用户是否在引用之前的对话
        if '刚才' in user_input or '之前' in user_input or '前面' in user_input:
            if len(history) > 1:
                prev_topic = history[-2]['content']
                return f'你刚才提到的是"{prev_topic}"，我记得我们的对话内容。'
            return '我们刚开始对话，还没有之前的内容。'

        # 模拟：检查用户是否在补充信息
        if '它' in user_input or '这个' in user_input or '那个' in user_input:
            if len(history) > 1:
                prev_topic = history[-2]['content']
                return f'根据上下文，你说的"{user_input}"应该指的是"{prev_topic}"相关的。'
            return '我需要更多上下文来理解你说的"它"指什么。'

        # 模拟：自我介绍
        if '你是谁' in user_input or '你叫' in user_input:
            return f'我是{self.name}，一个有记忆的对话机器人。我们刚才聊了{len(history)}个话题。'

        # 模拟：查询自己的名字（必须在"我叫XX"之前判断）
        if '我叫什么' in user_input or '我的名字' in user_input:
            # 排除当前消息（history[-1]是当前输入），只搜索之前的历史
            for msg in reversed(history[:-1]):
                if '我叫' in msg['content'] and '什么' not in msg['content']:
                    name = msg['content'].replace('我叫', '').replace('，', '').strip()
                    return f'你叫{name}，我记着呢！'
            return '你还没告诉我你的名字。'

        # 模拟：记住用户名字
        if '我叫' in user_input:
            name = user_input.replace('我叫', '').replace('，', '').strip()
            return f'你好{name}！我记住你的名字了。'

        # 默认回答
        return f'收到你的消息："{user_input}"。当前对话共{len(history)}轮，token数：{self.memory.get_token_count()}。'

    def chat(self, user_input):
        """单轮对话流程"""
        print(f'\n{"="*60}')
        print(f'用户: {user_input}')
        print(f'{"="*60}')

        # 第一步：用户消息加入记忆
        print(f'\n  [记忆] 添加用户消息到记忆...')
        self.memory.add_message('user', user_input)

        # 第二步：获取上下文
        context = self.memory.get_context()
        token_count = self.memory.get_token_count()
        print(f'  [上下文] 当前 {len(context)} 条消息, {token_count} tokens')
        for msg in context:
            print(f'    [{msg["role"]}] {msg["content"][:30]}...')

        # 第三步：调用 LLM（传入完整上下文）
        print(f'\n  [LLM] 传入 {len(context)} 条上下文消息生成回答...')
        response = self._mock_llm_response(user_input)

        # 第四步：回答加入记忆
        self.memory.add_message('assistant', response)

        print(f'\n  [{self.name}]: {response}')
        print(f'  [Token] 当前总 token: {self.memory.get_token_count()}/{self.memory.max_tokens}')

        return response

    def interactive(self):
        """交互式对话循环"""
        print(f'\n{"="*60}')
        print(f'  多轮对话机器人 [{self.name}]（输入 quit 退出）')
        print(f'  试试：')
        print(f'    1. 我叫小明')
        print(f'    2. 你是谁')
        print(f'    3. 我叫什么名字')
        print(f'    4. 刚才我们聊了什么')
        print(f'{"="*60}')
        while True:
            user_input = input('\n你: ').strip()
            if user_input.lower() in ('quit', 'exit', 'q'):
                print(f'{self.name}: 再见！')
                break
            if not user_input:
                continue
            self.chat(user_input)


# ========================================
# 第四部分：测试 —— 展示记忆的作用
# ========================================

if __name__ == '__main__':
    print('='*60)
    print('  多轮对话 + 记忆管理 Demo')
    print('='*60)

    # === 测试1：有记忆的对话 ===
    print('\n\n' + '─'*60)
    print('  测试1：有记忆的对话（能记住上下文）')
    print('─'*60)
    bot = ChatBot(name='小智', max_tokens=500)
    bot.chat('我叫小明')
    bot.chat('你是谁')
    bot.chat('我叫什么名字')
    bot.chat('刚才我们聊了什么')

    # === 测试2：记忆截断 ===
    print('\n\n' + '─'*60)
    print('  测试2：记忆截断（超出窗口自动删除旧消息）')
    print('─'*60)
    bot2 = ChatBot(
        name='小忆',
        max_tokens=200,  # 很小的窗口，触发截断
        system_prompt='你是一个有记忆的助手，但你的记忆窗口很小。'
    )
    bot2.chat('第一个话题：Python')
    bot2.chat('第二个话题：Java')
    bot2.chat('第三个话题：Docker')
    bot2.chat('第四个话题：RAG')
    bot2.chat('你还记得第一个话题是什么吗？')

    # === 测试3：对比有记忆 vs 无记忆 ===
    print('\n\n' + '─'*60)
    print('  测试3：对比有记忆 vs 无记忆')
    print('─'*60)

    # 有记忆
    bot_with_memory = ChatBot(name='有记忆', max_tokens=500)
    bot_with_memory.chat('我喜欢吃苹果')
    result1 = bot_with_memory.chat('我刚才说我喜欢什么？')
    print(f'\n  >>> 有记忆的回答: {result1}')

    # 无记忆（每次都是新对话）
    print(f'\n  --- 无记忆的对比 ---')
    bot_no_memory = ChatBot(name='无记忆', max_tokens=500)
    bot_no_memory.chat('我喜欢吃苹果')
    # 模拟无记忆：清空记忆后回答
    bot_no_memory.memory.clear()
    result2 = bot_no_memory.chat('我刚才说我喜欢什么？')
    print(f'\n  >>> 无记忆的回答: {result2}')

    print(f'\n{"="*60}')
    print('  记忆管理核心知识点:')
    print('  1. LLM 本身无状态，"记忆"= 历史对话作为上下文')
    print('  2. 上下文有 token 上限，超出需要截断')
    print('  3. 截断策略：滑动窗口、摘要记忆、混合策略')
    print('  4. System Prompt 始终保留，不被截断')
    print(f'{"="*60}')

    # 进入交互模式
    bot.interactive()
