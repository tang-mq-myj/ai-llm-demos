'''
简单 AI Agent Demo
===================
纯 Python 实现，无需安装额外依赖，无需 API Key

AI Agent 核心概念：
1. 感知    → 理解用户意图
2. 规划    → 决定使用哪些工具、按什么顺序
3. 行动    → 调用工具执行任务
4. 观察    → 获取工具返回的结果
5. 循环    → 根据结果决定是否继续调用工具

与 RAG 的区别：
- RAG：检索文档 → 生成回答（单次检索）
- Agent：自主决策 → 调用工具 → 观察结果 → 可能继续调用（多步推理）

生产环境中：
- 推理引擎用 OpenAI Function Calling / LangChain Agent / ReAct 框架
- 工具可以是任何 API：搜索、数据库、发邮件、执行代码等
'''

import datetime
import re

# ========================================
# 第一部分：工具定义（Agent 的"手和眼"）
# ========================================

class Tool:
    """工具基类"""
    def __init__(self, name, description, keywords):
        self.name = name              # 工具名称
        self.description = description  # 工具描述
        self.keywords = keywords      # 触发关键词

    def execute(self, params):
        """执行工具（子类实现）"""
        raise NotImplementedError

    def match(self, query):
        """判断用户问题是否需要此工具"""
        query_lower = query.lower()
        for kw in self.keywords:
            if kw in query_lower:
                return True
        return False


class CalculatorTool(Tool):
    """计算器工具"""
    def __init__(self):
        super().__init__(
            name='计算器',
            description='执行数学计算，支持加减乘除',
            keywords=['计算', '加', '减', '乘', '除', '+', '-', '*', '/']
        )

    def execute(self, expression):
        # 先尝试中文运算描述（如"3加5等于多少"）
        nums = re.findall(r'\d+', expression)
        if len(nums) >= 2 and any(op in expression for op in ['加', '减', '乘', '除', '+', '-', '*', '/']):
            return self._calculate_chinese(expression, nums)
        # 再尝试纯数学表达式（如"3+5"、"12*8"）
        math_expr = re.findall(r'[\d+\-*/().\s]+', expression)
        if math_expr:
            expr = math_expr[0].strip()
            if any(op in expr for op in ['+', '-', '*', '/']):
                try:
                    result = eval(expr)
                    return f'计算结果: {expr} = {result}'
                except:
                    return f'无法计算: {expr}'
        return '无法识别计算表达式'

    def _calculate_chinese(self, text, nums):
        """处理中文描述的计算"""
        nums = [int(n) for n in nums]
        if '加' in text or '+' in text:
            return f'计算结果: {nums[0]} + {nums[1]} = {nums[0] + nums[1]}'
        elif '减' in text or '-' in text:
            return f'计算结果: {nums[0]} - {nums[1]} = {nums[0] - nums[1]}'
        elif '乘' in text or '*' in text:
            return f'计算结果: {nums[0]} * {nums[1]} = {nums[0] * nums[1]}'
        elif '除' in text or '/' in text:
            if nums[1] != 0:
                return f'计算结果: {nums[0]} / {nums[1]} = {nums[0] / nums[1]}'
            return '错误: 除数不能为0'
        return '无法识别运算类型'


class TimeTool(Tool):
    """时间工具"""
    def __init__(self):
        super().__init__(
            name='时间查询',
            description='获取当前日期和时间',
            keywords=['时间', '日期', '今天', '几点', '几号', '星期']
        )

    def execute(self, params=''):
        now = datetime.datetime.now()
        weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
        weekday = weekdays[now.weekday()]
        return f'当前时间: {now.strftime("%Y年%m月%d日 %H:%M:%S")} {weekday}'


class WordCountTool(Tool):
    """字数统计工具"""
    def __init__(self):
        super().__init__(
            name='字数统计',
            description='统计文本的字数和字符数',
            keywords=['字数', '多少字', '字符', '统计', '长度']
        )

    def execute(self, text):
        # 去除空格和标点
        clean = re.sub(r'[，。、；：！？\s,.!?;:()（）]', '', text)
        char_count = len(clean)
        return f'统计结果: 共 {char_count} 个字符（不含标点和空格）'


class KnowledgeTool(Tool):
    """知识库工具（简化版 RAG）"""
    def __init__(self):
        super().__init__(
            name='知识库',
            description='查询内置知识库获取信息',
            keywords=['什么是', '解释', '介绍', '区别', '原理', '意思']
        )
        self.knowledge = {
            'python': 'Python是一种高级编程语言，由Guido van Rossum创建，强调代码可读性和简洁性。',
            'docker': 'Docker是容器化平台，将应用及其依赖打包到容器中运行，解决环境一致性问题。',
            'rag': 'RAG是检索增强生成，通过检索外部知识库增强大模型回答能力，减少幻觉。',
            'agent': 'AI Agent是智能体，能自主感知、规划、调用工具完成任务，是多步推理系统。',
            '链表': '链表是线性数据结构，由节点组成，每个节点包含数据和指向下一节点的指针。',
        }

    def execute(self, query):
        query_lower = query.lower()
        for key, value in self.knowledge.items():
            if key in query_lower:
                return f'知识库查询: {value}'
        return '知识库中未找到相关信息'


# ========================================
# 第二部分：Agent 核心 —— 推理引擎
# ========================================

class SimpleAgent:
    """简单 AI Agent"""

    def __init__(self, name='小智'):
        self.name = name
        # 注册工具
        self.tools = [
            CalculatorTool(),
            TimeTool(),
            WordCountTool(),
            KnowledgeTool(),
        ]
        # 记录对话历史
        self.history = []
        print(f'Agent [{self.name}] 已启动，注册了 {len(self.tools)} 个工具')
        for tool in self.tools:
            print(f'  - {tool.name}: {tool.description}')

    def think(self, query):
        """规划阶段：分析用户意图，选择合适的工具"""
        print(f'\n  [思考] 分析用户意图...')

        matched_tools = []
        for tool in self.tools:
            if tool.match(query):
                matched_tools.append(tool)

        if not matched_tools:
            print(f'  [思考] 无需工具，直接回答')
            return None

        # 简单策略：取第一个匹配的工具
        # 实际项目中 LLM 会根据上下文智能选择
        selected = matched_tools[0]
        print(f'  [思考] 匹配到 {len(matched_tools)} 个工具，选择: {selected.name}')
        return selected

    def act(self, tool, query):
        """行动阶段：调用工具"""
        print(f'  [行动] 调用工具: {tool.name}')
        result = tool.execute(query)
        print(f'  [观察] 工具返回: {result}')
        return result

    def respond(self, query):
        """Agent 完整流程：感知 → 思考 → 行动 → 观察 → 回答"""
        print(f'\n{"="*60}')
        print(f'用户: {query}')
        print(f'{"="*60}')

        # 第一步：感知（记录对话）
        self.history.append({'role': 'user', 'content': query})

        # 第二步：思考（选择工具）
        tool = self.think(query)

        # 第三步：行动 + 观察
        if tool:
            result = self.act(tool, query)
        else:
            # 无需工具，直接回答
            result = self._direct_response(query)

        # 第四步：生成最终回答
        # 实际项目中这里调用 LLM，把工具结果传给 LLM 生成自然语言回答
        answer = self._generate_answer(query, result)

        print(f'\n  [回答] {self.name}: {answer}')
        self.history.append({'role': 'assistant', 'content': answer})
        return answer

    def _direct_response(self, query):
        """无需工具时的直接回答"""
        if '你好' in query or 'hello' in query.lower():
            return '你好！我是小智，可以帮你计算、查时间、统计字数、查询知识。'
        if '谢谢' in query or 'thanks' in query.lower():
            return '不客气！还有其他问题吗？'
        if '你是谁' in query or '介绍' in query:
            return '我是小智，一个简单的AI Agent，拥有计算器、时间查询、字数统计、知识库等工具。'
        return '我目前支持计算、时间查询、字数统计、知识库查询，试试问我这些问题吧！'

    def _generate_answer(self, query, tool_result):
        """生成最终自然语言回答（实际项目中由 LLM 完成）"""
        return tool_result

    def chat(self):
        """交互式对话循环"""
        print(f'\n{"="*60}')
        print(f'  AI Agent [{self.name}] 对话系统（输入 quit 退出）')
        print(f'  试试问我：')
        print(f'    - 3加5等于多少')
        print(f'    - 现在几点了')
        print(f'    - 什么是Docker')
        print(f'    - 这段话有多少字：人工智能正在改变世界')
        print(f'{"="*60}')
        while True:
            query = input('\n你: ').strip()
            if query.lower() in ('quit', 'exit', 'q'):
                print(f'{self.name}: 再见！')
                break
            if not query:
                continue
            self.respond(query)


# ========================================
# 第三部分：测试
# ========================================

if __name__ == '__main__':
    agent = SimpleAgent('小智')

    # 测试各种工具
    agent.respond('你好')
    agent.respond('3加5等于多少')
    agent.respond('12乘以8等于多少')
    agent.respond('现在几点了')
    agent.respond('什么是Docker')
    agent.respond('什么是AI Agent')
    agent.respond('这段话有多少字：人工智能正在改变世界')
    agent.respond('100除以4等于多少')

    # 进入交互式对话
    agent.chat()
