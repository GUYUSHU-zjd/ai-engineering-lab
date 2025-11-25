import requests
import os
import re
from dotenv import load_dotenv
from datetime import datetime

# 加载环境变量
load_dotenv()

# 正确的天气指数类型映射
WEATHER_INDICES = {
    "0": "全部天气指数",
    "1": "运动指数",
    "2": "洗车指数", 
    "3": "穿衣指数",
    "4": "钓鱼指数",
    "5": "紫外线指数",
    "6": "旅游指数",
    "7": "花粉过敏指数",
    "8": "舒适度指数",
    "9": "感冒指数",
    "10": "空气污染扩散条件指数",
    "11": "空调开启指数",
    "12": "太阳镜指数",
    "13": "化妆指数",
    "14": "晾晒指数",
    "15": "交通指数",
    "16": "防晒指数"
}

# 常用的生活指数类型（默认显示这些）
DEFAULT_INDICES = "1,2,3,5,8,9,10,16"

def get_city_info(city_name):
    """根据城市名获取城市信息（ID和坐标）"""
    api_key = os.getenv("QWEATHER_API_KEY")
    api_host = os.getenv("QWEATHER_API_HOST")
    
    url = f"https://{api_host}/geo/v2/city/lookup"
    params = {
        "location": city_name,
        "key": api_key
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("code") == "200" and data.get("location"):
            location = data["location"][0]
            return {
                "id": location["id"],
                "name": location["name"],
                "adm2": location["adm2"],
                "adm1": location["adm1"],
                "lon": location["lon"],
                "lat": location["lat"]
            }
        else:
            print(f"城市查询失败: {data.get('code')} - {data.get('message', '未知错误')}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"网络请求错误: {e}")
        return None
    except Exception as e:
        print(f"解析错误: {e}")
        return None

def get_current_weather(city_id):
    """获取指定城市ID的实时天气信息"""
    api_key = os.getenv("QWEATHER_API_KEY")
    api_host = os.getenv("QWEATHER_API_HOST")
    
    url = f"https://{api_host}/v7/weather/now"
    params = {
        "location": city_id,
        "key": api_key
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("code") == "200":
            now = data["now"]
            return {
                "temperature": now["temp"],
                "description": now["text"],
                "humidity": now["humidity"],
                "wind": f"{now['windDir']} {now['windScale']}级",
                "windSpeed": now.get("windSpeed", "N/A"),
                "pressure": now["pressure"],
                "visibility": now["vis"],
                "feelsLike": now.get("feelsLike", "N/A"),
                "dew": now.get("dew", "N/A")
            }
        else:
            print(f"实时天气查询失败: {data.get('code')} - {data.get('message', '未知错误')}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"网络请求错误: {e}")
        return None
    except Exception as e:
        print(f"解析错误: {e}")
        return None

def get_weather_forecast(city_id, days="7d"):
    """获取指定城市ID的天气预报"""
    api_key = os.getenv("QWEATHER_API_KEY")
    api_host = os.getenv("QWEATHER_API_HOST")
    
    url = f"https://{api_host}/v7/weather/{days}"
    params = {
        "location": city_id,
        "key": api_key
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("code") == "200":
            return data["daily"]
        else:
            print(f"天气预报查询失败: {data.get('code')} - {data.get('message', '未知错误')}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"网络请求错误: {e}")
        return None
    except Exception as e:
        print(f"解析错误: {e}")
        return None

def get_weather_indices(city_id, days="1d", types=DEFAULT_INDICES):
    """获取天气生活指数"""
    api_key = os.getenv("QWEATHER_API_KEY")
    api_host = os.getenv("QWEATHER_API_HOST")
    
    url = f"https://{api_host}/v7/indices/{days}"
    params = {
        "location": city_id,
        "key": api_key,
        "type": types
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("code") == "200":
            return data["daily"]
        else:
            print(f"天气指数查询失败: {data.get('code')} - {data.get('message', '未知错误')}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"网络请求错误: {e}")
        return None
    except Exception as e:
        print(f"解析错误: {e}")
        return None

def get_minutely_precipitation(lon, lat):
    """获取分钟级降水预报"""
    api_key = os.getenv("QWEATHER_API_KEY")
    api_host = os.getenv("QWEATHER_API_HOST")
    
    url = f"https://{api_host}/v7/minutely/5m"
    params = {
        "location": f"{lon},{lat}",
        "key": api_key
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("code") == "200":
            return {
                "summary": data.get("summary", "暂无降水信息"),
                "minutely": data.get("minutely", [])
            }
        else:
            print(f"分钟降水查询失败: {data.get('code')} - {data.get('message', '未知错误')}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"网络请求错误: {e}")
        return None
    except Exception as e:
        print(f"解析错误: {e}")
        return None

def display_complete_weather(city_info, current_weather, forecast_data, indices_data, precipitation_data, days):
    """完整显示天气信息"""
    city_name = city_info["name"]
    
    print(f"\n" + "="*70)
    print(f"                   {city_name} 完整天气信息")
    print("="*70)
    
    # 显示实时天气
    print(f"\n📊 实时天气信息:")
    print(f"   🌡️  温度: {current_weather['temperature']}°C (体感: {current_weather['feelsLike']}°C)")
    print(f"   ☁️  天气: {current_weather['description']}")
    print(f"   💧 湿度: {current_weather['humidity']}% | 📏 气压: {current_weather['pressure']} hPa")
    print(f"   🌬️  风力: {current_weather['wind']} (风速: {current_weather['windSpeed']}km/h)")
    print(f"   👁️  能见度: {current_weather['visibility']} km | 💦 露点: {current_weather['dew']}°C")
    
    # 显示分钟级降水
    if precipitation_data and precipitation_data["minutely"]:
        print(f"\n🌧️  分钟级降水预报:")
        print(f"   {precipitation_data['summary']}")
        
        # 显示最近几个时间点的降水
        print(f"   最近降水预测:")
        for i, precip in enumerate(precipitation_data["minutely"][:6]):  # 显示前6个时间点
            time_str = precip["fxTime"].split("T")[1][:5]  # 提取时间部分
            precip_type = "雨" if precip["type"] == "rain" else "雪"
            print(f"     {time_str}: {precip['precip']}mm ({precip_type})")
    
    # 显示今日天气指数
    if indices_data:
        print(f"\n🌡️  今日生活指数:")
        today_indices = [idx for idx in indices_data]
        
        # 分组显示，每行两个指数
        for i in range(0, min(len(today_indices), 8), 2):  # 最多显示8个指数
            idx1 = today_indices[i]
            name1 = WEATHER_INDICES.get(idx1['type'], idx1['name'])
            level1 = idx1.get('level', 'N/A')
            category1 = idx1.get('category', 'N/A')
            
            if i + 1 < len(today_indices):
                idx2 = today_indices[i + 1]
                name2 = WEATHER_INDICES.get(idx2['type'], idx2['name'])
                level2 = idx2.get('level', 'N/A')
                category2 = idx2.get('category', 'N/A')
                print(f"   {name1}: {category1}({level1})  |  {name2}: {category2}({level2})")
            else:
                print(f"   {name1}: {category1}({level1})")
        
        # 显示指数详细描述（前3个）
        print(f"\n   📝 指数详情:")
        for i, index in enumerate(today_indices[:3]):
            index_name = WEATHER_INDICES.get(index['type'], index['name'])
            print(f"     {index_name}: {index.get('text', '暂无描述')}")
    
    # 显示天气预报
    print(f"\n📅 {days}天气预报:")
    for i, day in enumerate(forecast_data):
        if i >= int(days[:-1]):  # 限制显示天数
            break
            
        print(f"\n   【{day['fxDate']}】 {day['textDay']}☀️ / {day['textNight']}🌙")
        print(f"       温度: {day['tempMin']}°C ~ {day['tempMax']}°C")
        print(f"       日出: {day['sunrise']} | 日落: {day['sunset']}")
        if day.get('moonrise') and day.get('moonset'):
            print(f"       月升: {day['moonrise']} | 月落: {day['moonset']} ({day.get('moonPhase', '')})")
        print(f"       风力: {day['windDirDay']} {day['windScaleDay']}级")
        print(f"       湿度: {day['humidity']}% | 降水: {day['precip']}mm | 紫外线: {day['uvIndex']}")

def is_city_id(input_str):
    """检测输入是否为城市ID（9位数字）"""
    return re.match(r'^\d{9}$', input_str) is not None

def parse_days_input(input_str):
    """解析用户输入的天数参数"""
    valid_days = ["3d", "7d", "10d", "15d", "30d"]
    
    if " " in input_str:
        parts = input_str.split(" ", 1)
        city_input = parts[0]
        days_input = parts[1].lower()
        
        if days_input in valid_days:
            return city_input, days_input
        else:
            print(f"天数参数 '{days_input}' 无效，使用默认值 7d")
            return city_input, "7d"
    else:
        return input_str, "7d"

def print_guide():
    """打印操作指南"""
    print("="*70)
    print("                     和风天气查询系统")
    print("="*70)
    print("\n使用说明:")
    print("• 输入城市名称(如: 北京)或城市ID(9位数字)")
    print("• 可在城市后添加天数参数，如: 北京 7d")
    print("• 支持的天数: 3d, 7d, 10d, 15d, 30d")
    print("• 默认显示: 7天预报 + 实时天气 + 生活指数 + 分钟降水")
    print("• 输入 '退出' 或 'quit' 结束程序")
    print("\n" + "="*70)

def main():
    """主程序 - 用户交互界面"""
    print_guide()
    
    while True:
        user_input = input("\n请输入城市名称或ID: ").strip()
        
        # 检查退出条件
        if user_input.lower() in ['退出', 'quit', 'exit']:
            print("感谢使用和风天气查询系统，再见!")
            break
            
        if not user_input:
            print("输入不能为空，请重新输入!")
            continue
        
        # 解析输入，分离城市和天数
        city_input, days = parse_days_input(user_input)
        
        # 检测输入类型并处理
        if is_city_id(city_input):
            # 对于城市ID，我们需要通过API获取详细信息（包括坐标）
            print(f"检测到城市ID: {city_input}")
            # 这里简化处理，实际应该通过ID查询城市信息
            print("注意: 直接使用城市ID时，分钟降水功能可能不可用")
            city_info = {"id": city_input, "name": f"ID:{city_input}", "lon": None, "lat": None}
            city_id = city_input
        else:
            # 输入的是城市名称
            print(f"正在查询 '{city_input}' 的天气信息...")
            city_info = get_city_info(city_input)
            if not city_info:
                print(f"未找到城市: {city_input}，请检查拼写是否正确")
                continue
            city_id = city_info["id"]
            print(f"找到城市: {city_info['name']}, {city_info['adm2']}, {city_info['adm1']}")
        
        # 获取实时天气
        current_weather = get_current_weather(city_id)
        if not current_weather:
            print("获取实时天气信息失败")
            continue
        
        # 获取天气预报
        forecast_data = get_weather_forecast(city_id, days)
        if not forecast_data:
            print("获取天气预报信息失败")
            continue
        
        # 获取天气指数
        indices_data = get_weather_indices(city_id, "1d")
        
        # 获取分钟级降水（需要经纬度坐标）
        precipitation_data = None
        if city_info.get("lon") and city_info.get("lat"):
            precipitation_data = get_minutely_precipitation(city_info["lon"], city_info["lat"])
        
        # 显示完整天气信息
        display_complete_weather(city_info, current_weather, forecast_data, indices_data, precipitation_data, days)

if __name__ == "__main__":
    main()