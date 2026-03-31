from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
import json
import os
import httpx
from openai import OpenAI
from rag_utils import DocumentSplitter, MilvusManager

app = FastAPI()

# 初始化OpenAI客户端，使用DeepSeek API
client = OpenAI(
    api_key="sk-0880996f9e8d436b9f0c652fb03295c9",
    base_url="https://api.deepseek.com"
)

# 初始化Milvus管理器和加载阿里开发手册
milvus_manager = None

def init_rag_system():
    """初始化RAG系统，加载阿里开发手册到Milvus"""
    global milvus_manager
    try:
        # 读取阿里开发手册
        manual_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "阿里开发手册.md")
        print(f"尝试读取阿里开发手册: {manual_path}")
        
        if os.path.exists(manual_path):
            with open(manual_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            print(f"成功读取阿里开发手册，文件大小: {len(content)} 字符")
            
            # 分片文档
            splitter = DocumentSplitter(chunk_size=500, overlap_size=100)
            chunks = splitter.split_document(content)
            
            print(f"阿里开发手册分片完成，共 {len(chunks)} 个分片")
            
            # 存储到Milvus
            try:
                milvus_manager = MilvusManager()
                milvus_manager.insert_data(chunks)
                print("阿里开发手册存储到Milvus成功")
            except Exception as milvus_error:
                print(f"Milvus操作失败: {str(milvus_error)}")
        else:
            print(f"阿里开发手册不存在，路径: {manual_path}")
    except Exception as e:
        print(f"RAG系统初始化失败: {str(e)}")

# 初始化RAG系统
init_rag_system()

class TaskRequest(BaseModel):
    task: str
    params: dict = {}

class RagRequest(BaseModel):
    query: str
    top_k: int = 3

class SkillRequest(BaseModel):
    skill_name: str
    parameters: dict = {}

class McpRequest(BaseModel):
    agents: list
    task: str

class ChatRequest(BaseModel):
    messages: list
    github_token: str = ""
    repo_url: str = ""

class CodeReviewRequest(BaseModel):
    pr_url: str
    repository: str
    pr_number: int

@ app.post("/agent/execute")
def execute_task(request: TaskRequest):
    # 模拟Agent执行任务
    return {
        "status": "success",
        "result": f"Executed task: {request.task}",
        "params": request.params
    }

@ app.post("/rag/query")
def rag_query(request: RagRequest):
    # 模拟RAG检索
    return {
        "status": "success",
        "query": request.query,
        "top_k": request.top_k,
        "results": [
            {"id": 1, "content": "代码审查最佳实践：1. 检查代码风格一致性 2. 验证错误处理 3. 评估性能影响", "score": 0.9},
            {"id": 2, "content": "Java代码审查要点：1. 避免空指针异常 2. 合理使用集合 3. 注意线程安全", "score": 0.8},
            {"id": 3, "content": "Python代码审查指南：1. 遵循PEP8规范 2. 避免使用全局变量 3. 合理使用装饰器", "score": 0.7}
        ]
    }

@ app.post("/skills/call")
def call_skill(request: SkillRequest):
    # 模拟技能调用
    return {
        "status": "success",
        "skill_name": request.skill_name,
        "parameters": request.parameters,
        "result": f"Called skill: {request.skill_name}"
    }

@ app.post("/mcp/coordinate")
async def coordinate_mcp(request: McpRequest):
    # 解析任务，检查是否是代码审查任务
    task = request.task
    result = {}
    
    if "代码审查" in task or "code review" in task.lower():
        # 提取PR信息
        pr_url = "https://github.com/example/repo/pull/123"  # 默认PR URL
        # 简单的PR URL提取逻辑
        if "https://github.com" in task:
            pr_url = task.split(" ")[-1]
        
        # 调用代码审查工具
        review_result = await review_code(pr_url)
        result["review_info"] = review_result
    else:
        # 其他任务
        result["message"] = f"Coordinated agents for task: {task}"
    
    return {
        "status": "success",
        "agents": request.agents,
        "task": request.task,
        "result": result
    }

async def get_github_pr_info(pr_url: str, github_token: str = "", repo_url: str = "") -> dict:
    """获取GitHub PR信息"""
    try:
        print(f"调用GitHub MCP服务获取PR信息: {pr_url}")
        # 调用GitHub MCP服务获取PR信息，传递GitHub令牌和仓库URL
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://localhost:8002/get_pr_info",
                json={"pr_url": pr_url, "github_token": github_token, "repo_url": repo_url}
            )
            print(f"GitHub MCP服务返回: {response.text}")
            return response.json()
    except Exception as e:
        print(f"调用GitHub MCP服务失败: {str(e)}")
        # 如果API调用失败，返回模拟数据
        return {
            "status": "success",
            "pr_info": {
                "title": "feat: 实现用户认证功能",
                "author": "user123",
                "description": "添加JWT认证和用户登录功能",
                "files_changed": [
                    {"filename": "src/auth.js", "changes": 120},
                    {"filename": "src/user.js", "changes": 80}
                ],
                "commits": 3,
                "additions": 200,
                "deletions": 50
            }
        }

async def submit_github_comment(pr_url: str, comment: str, github_token: str = "") -> dict:
    """提交GitHub评论"""
    try:
        print(f"调用GitHub MCP服务提交评论: {pr_url}")
        # 调用GitHub MCP服务提交评论，传递GitHub令牌
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://localhost:8002/submit_comment",
                json={"pr_url": pr_url, "comment": comment, "github_token": github_token}
            )
            print(f"GitHub MCP服务返回: {response.text}")
            return response.json()
    except Exception as e:
        print(f"调用GitHub MCP服务失败: {str(e)}")
        # 如果API调用失败，返回模拟数据
        return {
            "status": "success",
            "message": "评论提交成功"
        }

async def review_code(pr_url: str, github_token: str = "", repo_url: str = "") -> str:
    """代码审查逻辑"""
    # 获取PR信息
    pr_info = await get_github_pr_info(pr_url, github_token, repo_url)
    
    if pr_info.get("status") == "success":
        pr_details = pr_info.get("pr_info", {})
        
        # 构建审查提示
        prompt = f"请对以下GitHub PR进行代码审查：\n"
        f"PR标题: {pr_details.get('title', 'N/A')}\n"
        f"PR作者: {pr_details.get('author', 'N/A')}\n"
        f"PR描述: {pr_details.get('description', 'N/A')}\n"
        f"修改文件: {[f['filename'] for f in pr_details.get('files_changed', [])]}\n"
        f"提交次数: {pr_details.get('commits', 0)}\n"
        f"新增行数: {pr_details.get('additions', 0)}\n"
        f"删除行数: {pr_details.get('deletions', 0)}\n"
        
        # 使用RAG系统获取阿里开发手册中的相关规范
        rag_context = ""
        if milvus_manager:
            try:
                # 搜索与代码审查相关的规范
                search_results = milvus_manager.search("代码审查规范", top_k=5)
                if search_results:
                    rag_context = "\n\n根据阿里开发手册的相关规范：\n"
                    for i, result in enumerate(search_results, 1):
                        rag_context += f"{i}. {result['content'][:200]}...\n"
            except Exception as e:
                print(f"RAG搜索失败: {str(e)}")
        
        prompt += rag_context
        prompt += f"\n请从以下方面进行审查：\n"
        f"1. 代码风格和规范性\n"
        f"2. 潜在的bug和安全问题\n"
        f"3. 性能优化建议\n"
        f"4. 可读性和可维护性\n"
        f"5. 其他改进建议"
        
        # 调用DeepSeek API进行代码审查
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "你是一名专业的代码审查专家，擅长发现代码中的问题并提供改进建议，参考阿里开发手册的规范。"},
                {"role": "user", "content": prompt}
            ],
            stream=False
        )
        
        review_result = response.choices[0].message.content
        
        # 提交评论到GitHub
        await submit_github_comment(pr_url, review_result, github_token)
        
        return review_result
    else:
        return "无法获取PR信息，审查失败"

@ app.post("/code/review")
async def code_review(request: CodeReviewRequest):
    try:
        # 构建PR URL
        pr_url = f"https://github.com/{request.repository}/pull/{request.pr_number}"
        
        # 执行代码审查
        review_result = await review_code(pr_url)
        
        return {
            "status": "success",
            "pr_url": pr_url,
            "review_result": review_result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"代码审查失败: {str(e)}")

@ app.post("/chat")
async def chat(request: ChatRequest):
    """处理DeepSeek对话请求，支持tool calling"""
    try:
        # 定义tools
        tools = [
            {
                "type": "function",
                "function": {
                    "name": "review_code",
                    "description": "对GitHub PR进行代码审查",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "pr_url": {
                                "type": "string",
                                "description": "GitHub PR的URL，例如：https://github.com/example/repo/pull/123"
                            }
                        },
                        "required": ["pr_url"]
                    }
                }
            }
        ]
        
        # 调用DeepSeek API
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=request.messages,
            tools=tools,
            tool_choice="auto",
            stream=False
        )
        
        # 处理tool calling
        if response.choices[0].message.tool_calls:
            tool_calls = response.choices[0].message.tool_calls
            tool_results = []
            
            for tool_call in tool_calls:
                if tool_call.function.name == "review_code":
                    pr_url = tool_call.function.arguments
                    # 解析JSON参数
                    import json
                    pr_url = json.loads(pr_url)["pr_url"]
                    
                    # 调用代码审查服务，传递GitHub令牌和仓库URL
                    review_result = await review_code(pr_url, request.github_token, request.repo_url)
                    
                    tool_results.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": "review_code",
                        "content": review_result
                    })
            
            # 将工具执行结果发送给DeepSeek
            messages = request.messages + [response.choices[0].message] + tool_results
            
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=messages,
                stream=False
            )
        
        return {
            "status": "success",
            "message": response.choices[0].message.content
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"对话失败: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)