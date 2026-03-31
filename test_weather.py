import requests

# 直接调用Python服务
url = "http://localhost:8000/weather/query"
data = {"city": "成都"}

response = requests.post(url, json=data)
print("Python服务直接调用结果:")
print("状态码:", response.status_code)
print("响应内容:", response.json())

# 调用Java服务
java_url = "http://localhost:8080/api/agent/weather/query"
java_response = requests.post(java_url, json=data)
print("\nJava服务调用结果:")
print("状态码:", java_response.status_code)
print("响应内容:", java_response.json())
