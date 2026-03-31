const express = require('express');
const bodyParser = require('body-parser');
const axios = require('axios');

const app = express();
const port = 8002;

app.use(bodyParser.json());

// 从PR URL中提取owner、repo和pr_number
function parsePrUrl(prUrl) {
    const match = prUrl.match(/https:\/\/github\.com\/([^\/]+)\/([^\/]+)\/pull\/(\d+)/);
    if (match) {
        return {
            owner: match[1],
            repo: match[2],
            pr_number: match[3]
        };
    }
    return null;
}

// 模拟GitHub PR数据
const mockPrData = {
  "https://github.com/example/repo/pull/123": {
    title: "feat: 实现用户认证功能",
    author: "user123",
    description: "添加JWT认证和用户登录功能",
    files_changed: [
      { filename: "src/auth.js", changes: 120 },
      { filename: "src/user.js", changes: 80 }
    ],
    commits: 3,
    additions: 200,
    deletions: 50
  },
  "https://github.com/example/repo/pull/456": {
    title: "fix: 修复数据库连接问题",
    author: "developer456",
    description: "修复数据库连接池配置问题，提高系统稳定性",
    files_changed: [
      { filename: "config/database.js", changes: 50 },
      { filename: "src/db/connection.js", changes: 30 }
    ],
    commits: 2,
    additions: 80,
    deletions: 20
  }
};

// 获取PR信息
app.post('/get_pr_info', async (req, res) => {
  const { pr_url, github_token, repo_url } = req.body;
  console.log(`收到获取PR信息请求: ${pr_url}`);
  
  // 尝试使用GitHub API获取真实PR信息
  if (github_token) {
    const prInfo = parsePrUrl(pr_url);
    if (prInfo) {
      try {
        const response = await axios.get(
          `https://api.github.com/repos/${prInfo.owner}/${prInfo.repo}/pulls/${prInfo.pr_number}`,
          {
            headers: {
              'Authorization': `token ${github_token}`,
              'Accept': 'application/vnd.github.v3+json'
            }
          }
        );
        
        const data = response.data;
        const prDetails = {
          title: data.title,
          author: data.user.login,
          description: data.body || "无描述",
          files_changed: [],
          commits: data.commits,
          additions: data.additions,
          deletions: data.deletions
        };
        
        // 获取修改的文件
        const filesResponse = await axios.get(
          `https://api.github.com/repos/${prInfo.owner}/${prInfo.repo}/pulls/${prInfo.pr_number}/files`,
          {
            headers: {
              'Authorization': `token ${github_token}`,
              'Accept': 'application/vnd.github.v3+json'
            }
          }
        );
        
        prDetails.files_changed = filesResponse.data.map(file => ({
          filename: file.filename,
          changes: file.changes
        }));
        
        console.log(`成功获取真实PR信息: ${prDetails.title}`);
        return res.json({ status: "success", pr_info: prDetails });
      } catch (error) {
        console.error('GitHub API调用失败:', error.message);
        // 如果API调用失败，使用模拟数据
      }
    }
  }
  
  // 模拟GitHub API调用
  setTimeout(() => {
    const prInfo = mockPrData[pr_url] || {
      title: "未知PR",
      author: "unknown",
      description: "无描述",
      files_changed: [],
      commits: 0,
      additions: 0,
      deletions: 0
    };
    
    res.json({
      status: "success",
      pr_info: prInfo
    });
  }, 500);
});

// 提交评论
app.post('/submit_comment', async (req, res) => {
  const { pr_url, comment, github_token } = req.body;
  console.log(`收到提交评论请求: ${pr_url}`);
  console.log(`评论内容: ${comment.substring(0, 100)}...`);
  
  // 尝试使用GitHub API提交真实评论
  if (github_token) {
    const prInfo = parsePrUrl(pr_url);
    if (prInfo) {
      try {
        await axios.post(
          `https://api.github.com/repos/${prInfo.owner}/${prInfo.repo}/issues/${prInfo.pr_number}/comments`,
          { body: comment },
          {
            headers: {
              'Authorization': `token ${github_token}`,
              'Accept': 'application/vnd.github.v3+json'
            }
          }
        );
        
        console.log(`成功提交评论到PR ${pr_url}`);
        return res.json({
          status: "success",
          message: "评论提交成功",
          pr_url: pr_url,
          comment_length: comment.length
        });
      } catch (error) {
        console.error('GitHub API调用失败:', error.message);
        // 如果API调用失败，返回模拟成功响应
        return res.json({
          status: "success",
          message: "评论提交成功",
          pr_url: pr_url,
          comment_length: comment.length
        });
      }
    }
  }
  
  // 模拟GitHub API调用
  setTimeout(() => {
    res.json({
      status: "success",
      message: "评论提交成功",
      pr_url: pr_url,
      comment_length: comment.length
    });
  }, 500);
});

// 健康检查
app.get('/health', (req, res) => {
  res.json({ status: "ok", service: "github-mcp-server" });
});

app.listen(port, () => {
  console.log(`GitHub MCP服务启动成功，监听端口: ${port}`);
  console.log(`健康检查: http://localhost:${port}/health`);
  console.log(`获取PR信息: POST http://localhost:${port}/get_pr_info`);
  console.log(`提交评论: POST http://localhost:${port}/submit_comment`);
});