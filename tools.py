import requests
import openai
from tavily import TavilyClient
import os
import dotenv

# dotenv.load_dotenv()

def get_weather(city: str):
    url = f"https://wttr.in/{city}?format=j1"
    print("天气服务被调用")
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        current_condition = data["current_condition"][0]
        weather_desc = current_condition['weatherDesc'][0]['value']
        temp_C = current_condition['temp_C']
        return f"{city}当前天气为{weather_desc}，温度为{temp_C}摄氏度。"
    except requests.exceptions.RequestException as e:
        # 处理网络错误
        return f"错误:查询天气时遇到网络问题 - {e}"
    except (KeyError, IndexError) as e:
        # 处理数据解析错误
        return f"错误:解析天气数据失败，可能是城市名称无效 - {e}"
        
def search_attraction(city: str, weather: str) -> str:
    api_key = os.getenv("TAVILY_API_KEY")
    print("查询服务被调用")
    if not api_key:
        return "api_key read error"
    
    client = TavilyClient(api_key=api_key)
    query = f"'{city}'在'{weather}'天气下最值得去的旅游景点与理由"
    
    try:
        response = client.search(query=query, include_answer=True, search_depth="basic")
        return response["answer"]
    except Exception as e:
        return f"error {e}"
    
    
avaliable_tools = {
    "get_weather": get_weather,
    "search_attraction": search_attraction
}