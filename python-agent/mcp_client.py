import httpx
import json

class Client:
    def __init__(self, service_name):
        self.service_name = service_name
        self.base_url = "http://localhost:8000"
    
    async def get_current_weather(self, city: str):
        """查询实时天气"""
        url = f"{self.base_url}/get_current_weather"
        data = {"city": city}
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=data)
            response.raise_for_status()
            return response.json()
    
    async def get_weather_forecast(self, city: str):
        """查询天气预报"""
        url = f"{self.base_url}/get_weather_forecast"
        data = {"city": city}
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=data)
            response.raise_for_status()
            return response.json()
    
    async def search_city(self, keyword: str):
        """搜索城市"""
        url = f"{self.base_url}/search_city"
        data = {"keyword": keyword}
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=data)
            response.raise_for_status()
            return response.json()
