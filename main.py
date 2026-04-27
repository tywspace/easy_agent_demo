import requests
import openai
from tavily import TavilyClient
import os
import dotenv
import tools
from tools import avaliable_tools
import re
from LlmClient import OpenAICompatibleClient
dotenv.load_dotenv()

AGENT_SYSTEM_PROMPT = """
你是一个智能旅行助手。你的任务是分析用户的请求，并使用可用工具一步步地解决问题。

# 可用工具:
- `get_weather(city: str)`: 查询指定城市的实时天气。
- `search_attraction(city: str, weather: str)`: 根据城市和天气搜索推荐的旅游景点。
# 补充:
 -get_weather使用的是wwtr.in的API，请正确给定城市名称
 -一定要使用工具获取景点
# 输出格式要求:
你的每次回复必须严格遵循以下格式，包含一对Thought和Action：

Thought: [你的思考过程和下一步计划]
Action: [你要执行的具体行动]

Action的格式必须是以下之一：
1. 调用工具：function_name(arg_name="arg_value")
2. 结束任务：Finish[最终答案]

# 重要提示:
- 每次只输出一对Thought-Action
- Action和Thought必须在同一行，不要换行
- 当收集到足够信息可以回答用户问题时，必须使用 Action: Finish[最终答案] 格式结束

请开始吧！
"""

def main():
    LLM_API_KEY = os.getenv("DEEPSEEK_API_KEY")
    BASE_URL = os.getenv("BASE_URL")
    MODEL_ID = os.getenv("MODEL_ID")
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

    llm = OpenAICompatibleClient(model = MODEL_ID, api_key=LLM_API_KEY, base_url=BASE_URL)
    
    user_prompt = "你好，请帮我查询一下今天北京的天气，然后根据天气推荐一个合适的旅游景点。"
    prompt_history = [f"用户请求: {user_prompt}"]
    
    print(f"用户输入: {user_prompt}\n" , "="*40)
    
    for i in range(5):
        print(f"--- 循环 {i+1} ---\n")
        print('='*40)
        print("上下文")
        print(prompt_history)
        print('='*40)
        full_prompt = "\n".join(prompt_history)
        llm_output = llm.generate(prompt=full_prompt, system_prompt=AGENT_SYSTEM_PROMPT)
        match = re.search(r'(Thought:.*?Action:.*?)(?=\n\s*(?:Thought:|Action:|Observation:)|\Z)', llm_output, re.DOTALL)
        if match:
            truncated = match.group(1).strip()
            llm_output = truncated
        else :
            # assert 0
            observation = "错误,请确保你的回复严格遵循 'Thought: ... Action: ...' 的格式。"
            observation_str = f"Observation: {observation}"
            print(f"{observation_str}\n" + "="*40)
            prompt_history.append(observation_str)
            continue
        print(f"模型输出{llm_output}")
        prompt_history.append(llm_output)
        
        action_match = re.search(r"Action: (.*)", llm_output, re.DOTALL)
        if not action_match:
            observation = "错误: 未能解析到 Action 字段。请确保你的回复严格遵循 'Thought: ... Action: ...' 的格式。"
            observation_str = f"Observation: {observation}"
            print(f"{observation_str}\n" + "="*40)
            prompt_history.append(observation_str)
            continue
        action = action_match.group(1).strip()
        if action.startswith("Finish"):
            final_answer = re.match(r"Finish\[(.*)\]", action).group(1)
            print(f"任务完成，最终答案: {final_answer}")
            break
        
        tool_name = re.search(r"(\w+)\(", action).group(1)
        args_str = re.search(r"\((.*)\)", action).group(1)
        kwargs = dict(re.findall(r'(\w+)="([^"]*)"', args_str))

        if tool_name in avaliable_tools:
            observation = avaliable_tools[tool_name](**kwargs)
        else:
            observation = f"错误:未定义的工具 '{tool_name}'"
            
        observation_str = f"Observation: {observation}"
        print(f"{observation_str}\n" + "="*40)
        prompt_history.append(observation_str)
        
if __name__ == "__main__":
    main()