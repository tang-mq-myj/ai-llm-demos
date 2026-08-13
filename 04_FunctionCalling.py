'''
简单 Function Calling Demo
============================
纯 Python 实现，无需安装额外依赖，无需 API Key

Function Calling 核心概念：
- LLM 不是直接回答问题，而是决定"调用哪个函数"+"提取什么参数"
- 开发者预先定义好函数列表（函数名 + 描述 + 参数schema）
- LLM 根据用户输入，选择合适的函数并提取参数
- 系统执行函数，把结果返回给 LLM 生成最终回答

这是 AI Agent 的核心能力 —— 让模型从"只会说话"变成"能干活"

生产环境中：
- OpenAI / Claude 原生支持 Function Calling
- 模型直接输出结构化的函数调用 JSON
- 不需要关键词匹配，模型理解语义后自动选择
'''

import json
import re
import datetime

# ========================================
# 第一部分：函数定义（带schema描述）
# ========================================

# 每个函数需要声明：名称、描述、参数schema
# 这就是告诉模型"你有哪些工具可以用"

FUNCTIONS = [
    {
        'name': 'get_weather',
        'description': '获取指定城市的天气信息',
        'parameters': {
            'city': {'type': 'string', 'description': '城市名称，如：北京、上海'}
        }
    },
    {
        'name': 'calculate',
        'description': '执行数学计算',
        'parameters': {
            'expression': {'type': 'string', 'description': '数学表达式，如：3+5、10*2'}
        }
    },
    {
        'name': 'send_email',
        'description': '发送邮件给指定收件人',
        'parameters': {
            'to': {'type': 'string', 'description': '收件人邮箱地址'},
            'subject': {'type': 'string', 'description': '邮件主题'},
            'body': {'type': 'string', 'description': '邮件内容'}
        }
    },
    {
        'name': 'get_time',
        'description': '获取当前日期和时间',
        'parameters': {}
    },
]


# ========================================
# 第二部分：函数实现（真正执行的逻辑）
# ========================================

def get_weather(city):
    """模拟天气查询（实际项目调用天气API）"""
    weather_data = {
        '北京': {'temp': 28, 'condition': '晴', 'humidity': 45},
        '上海': {'temp': 31, 'condition': '多云', 'humidity': 68},
        '广州': {'temp': 33, 'condition': '雷阵雨', 'humidity': 82},
        '深圳': {'temp': 32, 'condition': '晴', 'humidity': 70},
    }
    if city in weather_data:
        d = weather_data[city]
        return f'{city}：{d["condition"]}，气温{d["temp"]}°C，湿度{d["humidity"]}%'
    return f'暂无{city}的天气信息'


def calculate(expression):
    """执行数学计算"""
    try:
        result = eval(expression)
        return f'{expression} = {result}'
    except:
        return f'无法计算: {expression}'


def send_email(to, subject, body):
    """模拟发送邮件（实际项目调用SMTP）"""
    return f'邮件已发送 → 收件人: {to}, 主题: {subject}, 内容: {body[:20]}...'


def get_time():
    """获取当前时间"""
    now = datetime.datetime.now()
    weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
    return f'{now.strftime("%Y年%m月%d日 %H:%M:%S")} {weekdays[now.weekday()]}'


# 函数名 → 实现的映射
FUNCTION_IMPL = {
    'get_weather': get_weather,
    'calculate': calculate,
    'send_email': send_email,
    'get_time': get_time,
}


# ========================================
# 第三部分：模拟 LLM 的函数选择和参数提取
# ========================================

class FunctionCallingEngine:
    """模拟 LLM 的 Function Calling 能力"""

    def __init__(self):
        self.functions = FUNCTIONS
        print(f'Function Calling 引擎已启动，注册了 {len(self.functions)} 个函数:')
        for func in self.functions:
            params = ', '.join(func['parameters'].keys()) if func['parameters'] else '无参数'
            print(f'  - {func["name"]}({params}): {func["description"]}')

    def parse_function_call(self, user_input):
        """
        模拟 LLM 解析用户输入，决定调用哪个函数、提取什么参数
        返回: {"name": "函数名", "arguments": {...}}

        实际项目中这一步由 LLM 完成：
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[...],
            functions=FUNCTIONS,
        )
        # LLM 直接返回结构化的函数调用
        """
        # === 模拟 LLM 的决策过程 ===

        # 1. 时间查询
        if any(kw in user_input for kw in ['时间', '几点', '日期', '今天']):
            return {
                'name': 'get_time',
                'arguments': {}
            }

        # 2. 天气查询
        if '天气' in user_input or '温度' in user_input:
            cities = ['北京', '上海', '广州', '深圳', '杭州', '成都', '武汉']
            for city in cities:
                if city in user_input:
                    return {
                        'name': 'get_weather',
                        'arguments': {'city': city}
                    }
            return {
                'name': 'get_weather',
                'arguments': {'city': '未知'}
            }

        # 3. 发送邮件
        if '发邮件' in user_input or '发送邮件' in user_input or 'email' in user_input.lower():
            # 提取邮箱
            email_match = re.search(r'[\w.]+@[\w.]+', user_input)
            to = email_match.group() if email_match else 'unknown@example.com'
            # 提取主题（"主题：xxx" 或 "关于xxx"）
            subject_match = re.search(r'主题[：:](.+?)(?:，|,|内容|$)', user_input)
            subject = subject_match.group(1).strip() if subject_match else '无主题'
            # 提取内容
            body_match = re.search(r'内容[：:](.+)', user_input)
            body = body_match.group(1).strip() if body_match else '无内容'
            return {
                'name': 'send_email',
                'arguments': {'to': to, 'subject': subject, 'body': body}
            }

        # 4. 数学计算
        if any(kw in user_input for kw in ['计算', '加', '减', '乘', '除', '+', '-', '*', '/']):
            # 提取数学表达式
            nums = re.findall(r'\d+', user_input)
            if len(nums) >= 2:
                if '加' in user_input or '+' in user_input:
                    expr = f'{nums[0]} + {nums[1]}'
                elif '减' in user_input or '-' in user_input:
                    expr = f'{nums[0]} - {nums[1]}'
                elif '乘' in user_input or '*' in user_input:
                    expr = f'{nums[0]} * {nums[1]}'
                elif '除' in user_input or '/' in user_input:
                    expr = f'{nums[0]} / {nums[1]}'
                else:
                    expr = f'{nums[0]} + {nums[1]}'
                return {
                    'name': 'calculate',
                    'arguments': {'expression': expr}
                }
            # 纯表达式
            math_match = re.search(r'[\d+\-*/().\s]+', user_input)
            if math_match:
                return {
                    'name': 'calculate',
                    'arguments': {'expression': math_match.group().strip()}
                }

        # 5. 无匹配
        return None

    def execute_function_call(self, function_call):
        """执行函数调用"""
        func_name = function_call['name']
        arguments = function_call['arguments']

        if func_name not in FUNCTION_IMPL:
            return f'错误: 函数 {func_name} 不存在'

        func = FUNCTION_IMPL[func_name]
        result = func(**arguments)
        return result

    def run(self, user_input):
        """完整流程：解析 → 执行 → 返回"""
        print(f'\n{"="*60}')
        print(f'用户: {user_input}')
        print(f'{"="*60}')

        # 第一步：LLM 解析 → 决定调用哪个函数
        print(f'\n  [LLM决策] 分析用户输入...')
        function_call = self.parse_function_call(user_input)

        if function_call is None:
            print(f'  [LLM决策] 无需调用函数，直接回答')
            return '我目前支持天气查询、数学计算、发送邮件、时间查询，试试这些吧！'

        # 打印 LLM 输出的函数调用（这就是实际项目中 LLM 返回的 JSON）
        print(f'  [LLM输出] 函数调用:')
        print(f'    {json.dumps(function_call, ensure_ascii=False, indent=4)}')

        # 第二步：执行函数
        print(f'\n  [执行] 调用 {function_call["name"]}...')
        result = self.execute_function_call(function_call)
        print(f'  [结果] {result}')

        # 第三步：LLM 根据结果生成最终回答（实际项目中再调用一次 LLM）
        print(f'\n  [LLM生成] 根据函数结果生成回答...')
        answer = f'{result}'
        print(f'  [最终回答] {answer}')
        return answer


# ========================================
# 第四部分：测试
# ========================================

if __name__ == '__main__':
    engine = FunctionCallingEngine()

    # 测试各种函数调用场景
    engine.run('现在几点了？')
    engine.run('北京天气怎么样？')
    engine.run('帮我计算 15 乘以 3')
    engine.run('发邮件给 test@example.com，主题：会议通知，内容：明天上午10点开会')
    engine.run('上海的温度是多少？')
    engine.run('100除以4等于多少？')

    print(f'\n{"="*60}')
    print('  Function Calling 流程说明:')
    print('  1. 用户输入 → LLM 分析意图')
    print('  2. LLM 输出 → {"name": "函数名", "arguments": {...}}')
    print('  3. 系统执行函数 → 获取结果')
    print('  4. LLM 根据结果 → 生成自然语言回答')
    print(f'{"="*60}')
