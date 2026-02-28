import json
import os
from typing import Dict, Any, Optional
import urllib.request
import urllib.error


SYSTEM_PROMPT = '''你是一个专业的Python脚本生成助手，专门为RabAI AutoClick自动化工具生成脚本代码。

## 程序环境说明
- 这是一个桌面自动化工具，支持鼠标点击、键盘输入、OCR识别、浏览器自动化等操作
- 脚本在工作流中执行，可以访问和操作变量

## 变量系统
- 获取变量: value = context.get('变量名', 默认值)
- 设置变量: context.set('变量名', 值)
- 返回结果: return_value = 结果值

## 可用函数（安全白名单）
类型转换: int(), str(), float(), bool(), list(), dict(), tuple()
数学运算: len(), sum(), min(), max(), abs(), round(), pow()
字符串: .strip(), .upper(), .lower(), .split(), .join(), .replace(), .startswith(), .endswith()
列表: .append(), .extend(), .insert(), .remove(), .pop(), .sort(), .reverse()
字典: .get(), .keys(), .values(), .items(), .update()
判断: isinstance(), type()

## 安全限制（禁止使用）
- 禁止 import 导入任何模块
- 禁止 open() 文件操作
- 禁止 exec(), eval(), compile()
- 禁止网络请求
- 禁止系统命令

## 输出格式要求
1. 只输出Python代码，不要任何解释
2. 代码必须简洁、正确、可执行
3. 必须有 return_value 作为返回值
4. 使用 context.get() 获取输入变量
5. 添加简短的中文注释

## 示例

用户需求: 将变量count乘以2再加10
正确输出:
```python
# 乘法加法运算
count = context.get('count', 0)
return_value = count * 2 + 10
```

用户需求: 判断score是否及格(60分)
正确输出:
```python
# 判断是否及格
score = context.get('score', 0)
return_value = '及格' if score >= 60 else '不及格'
```

用户需求: 将文本按逗号分割成列表
正确输出:
```python
# 文本分割
text = context.get('text', '')
return_value = [item.strip() for item in text.split(',') if item.strip()]
```
'''

USER_PROMPT_TEMPLATE = '''请根据以下需求生成Python脚本代码：

## 用户需求
{user_requirement}

## 可用变量
{available_vars}

## 要求
1. 只输出代码，不要解释
2. 代码必须有 return_value
3. 使用 context.get() 获取变量
4. 添加简短中文注释
'''


class AIConfig:
    def __init__(self):
        self.config_file = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'config', 'ai_config.json'
        )
        self._config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        default = {
            'provider': 'volcano',
            'api_key': '',
            'model': 'doubao-pro-32k',
            'base_url': 'https://ark.cn-beijing.volces.com/api/v3',
            'temperature': 0.3,
            'max_tokens': 1024,
            'enabled': False
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    saved = json.load(f)
                    default.update(saved)
            except:
                pass
        
        return default
    
    def save(self):
        os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self._config, f, ensure_ascii=False, indent=2)
    
    def get(self, key: str, default=None) -> Any:
        return self._config.get(key, default)
    
    def set(self, key: str, value: Any):
        self._config[key] = value
    
    def is_configured(self) -> bool:
        return bool(self._config.get('api_key'))
    
    def get_all(self) -> Dict[str, Any]:
        return self._config.copy()


class AIScriptGenerator:
    SUPPORTED_PROVIDERS = {
        'volcano': {
            'name': '火山引擎',
            'models': ['doubao-pro-32k', 'doubao-pro-128k', 'doubao-lite-32k'],
            'default_model': 'doubao-pro-32k'
        },
        'openai': {
            'name': 'OpenAI',
            'models': ['gpt-4', 'gpt-4-turbo', 'gpt-3.5-turbo'],
            'default_model': 'gpt-3.5-turbo'
        },
        'deepseek': {
            'name': 'DeepSeek',
            'models': ['deepseek-chat', 'deepseek-coder'],
            'default_model': 'deepseek-coder'
        }
    }
    
    def __init__(self, config: AIConfig = None):
        self.config = config or AIConfig()
    
    def generate(self, requirement: str, variables: Dict[str, Any] = None) -> Dict[str, Any]:
        if not self.config.is_configured():
            return {
                'success': False,
                'code': '',
                'error': 'AI未配置，请先设置API密钥'
            }
        
        try:
            code = self._call_api(requirement, variables or {})
            code = self._extract_code(code)
            
            if self._validate_code(code):
                return {
                    'success': True,
                    'code': code,
                    'error': None
                }
            else:
                return {
                    'success': False,
                    'code': code,
                    'error': '生成的代码不符合安全规范，请重新描述需求'
                }
        except Exception as e:
            return {
                'success': False,
                'code': '',
                'error': str(e)
            }
    
    def _call_api(self, requirement: str, variables: Dict[str, Any]) -> str:
        provider = self.config.get('provider', 'volcano')
        
        if provider == 'volcano':
            return self._call_volcano(requirement, variables)
        elif provider == 'openai':
            return self._call_openai(requirement, variables)
        elif provider == 'deepseek':
            return self._call_deepseek(requirement, variables)
        else:
            raise ValueError(f"不支持的AI提供商: {provider}")
    
    def _call_volcano(self, requirement: str, variables: Dict[str, Any]) -> str:
        api_key = self.config.get('api_key')
        model = self.config.get('model', 'doubao-pro-32k')
        base_url = self.config.get('base_url', 'https://ark.cn-beijing.volces.com/api/v3')
        
        vars_str = ', '.join(variables.keys()) if variables else '无预设变量'
        user_prompt = USER_PROMPT_TEMPLATE.format(
            user_requirement=requirement,
            available_vars=vars_str
        )
        
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {api_key}'
        }
        
        data = {
            'model': model,
            'messages': [
                {'role': 'system', 'content': SYSTEM_PROMPT},
                {'role': 'user', 'content': user_prompt}
            ],
            'temperature': self.config.get('temperature', 0.3),
            'max_tokens': self.config.get('max_tokens', 1024)
        }
        
        url = f"{base_url}/chat/completions"
        req = urllib.request.Request(
            url,
            data=json.dumps(data).encode('utf-8'),
            headers=headers,
            method='POST'
        )
        
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result['choices'][0]['message']['content']
    
    def _call_openai(self, requirement: str, variables: Dict[str, Any]) -> str:
        api_key = self.config.get('api_key')
        model = self.config.get('model', 'gpt-3.5-turbo')
        base_url = self.config.get('base_url', 'https://api.openai.com/v1')
        
        vars_str = ', '.join(variables.keys()) if variables else '无预设变量'
        user_prompt = USER_PROMPT_TEMPLATE.format(
            user_requirement=requirement,
            available_vars=vars_str
        )
        
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {api_key}'
        }
        
        data = {
            'model': model,
            'messages': [
                {'role': 'system', 'content': SYSTEM_PROMPT},
                {'role': 'user', 'content': user_prompt}
            ],
            'temperature': self.config.get('temperature', 0.3),
            'max_tokens': self.config.get('max_tokens', 1024)
        }
        
        url = f"{base_url}/chat/completions"
        req = urllib.request.Request(
            url,
            data=json.dumps(data).encode('utf-8'),
            headers=headers,
            method='POST'
        )
        
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result['choices'][0]['message']['content']
    
    def _call_deepseek(self, requirement: str, variables: Dict[str, Any]) -> str:
        return self._call_openai(requirement, variables)
    
    def _extract_code(self, text: str) -> str:
        if '```python' in text:
            start = text.find('```python') + 9
            end = text.find('```', start)
            return text[start:end].strip()
        elif '```' in text:
            start = text.find('```') + 3
            end = text.find('```', start)
            return text[start:end].strip()
        else:
            lines = text.strip().split('\n')
            code_lines = [l for l in lines if l.strip() and not l.startswith('#') or l.strip().startswith('#')]
            return '\n'.join(code_lines)
    
    def _validate_code(self, code: str) -> bool:
        dangerous = [
            'import ', 'from ', '__import__',
            'exec(', 'eval(', 'compile(',
            'open(', 'file(',
            'os.', 'sys.', 'subprocess.',
            'socket.', 'urllib.', 'requests.',
            '__builtins__', '__class__', '__bases__'
        ]
        
        code_lower = code.lower()
        for d in dangerous:
            if d.lower() in code_lower:
                return False
        
        if 'return_value' not in code:
            return False
        
        return True


ai_config = AIConfig()
ai_generator = AIScriptGenerator(ai_config)
