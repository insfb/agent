from mcp_client import Client
import asyncio

async def main():
    client = Client("amap-weather-mcp-server")
    # 查询实时天气
    current_weather = await client.get_current_weather("北京市")
    print("实时天气:")
    print(current_weather)
    # 查询天气预报
    forecast = await client.get_weather_forecast("上海市")
    print("\n天气预报:")
    print(forecast)
    # 搜索城市
    cities = await client.search_city("广州")
    print("\n城市搜索:")
    print(cities)

asyncio.run(main())
