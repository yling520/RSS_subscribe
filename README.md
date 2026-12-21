# Bilibili RSS Generator

生成 Bilibili UP 主视频的 RSS feed，支持一次订阅多位 UP 主。

## 功能

- 自动抓取 UP 主主页视频列表
- 生成标准 RSS 2.0 feed（包含标题、链接、发布日期、封面图）
- 支持批量处理多个 UID
- 自动重试机制（最多 10 次），应对 412 限流和超时
- GitHub Actions / Gitee Go 自动更新（每 6 小时）

## 文件结构

```
├── multiple_requests.py      # 主程序
├── list_of_UID.txt           # UP 主 UID 列表（一行一个）
├── requirements.txt          # Python 依赖
├── .github/workflows/rss.yml # GitHub Actions 配置
├── .workflow/rss-pipeline.yml # Gitee Go 流水线配置
├── output/                   # 生成的 RSS 文件（自动创建）
└── chromedriver              # ChromeDriver 二进制（CI 中自动下载）
```

## 快速开始

### 本地运行

```bash
# 安装依赖
pip install feedgen selenium selenium-stealth

# 添加 UP 主 UID（每行一个）
echo "668510224" >> list_of_UID.txt

# 运行
python multiple_requests.py

# 查看输出
ls output/*.xml
```

### GitHub Actions 自动运行

1. 将代码推送到 GitHub 仓库
2. 启用 Actions（仓库页 → Actions → Enable）
3. 可手动触发：Actions → "Bilibili RSS Update" → Run workflow
4. RSS 文件每 6 小时自动更新并推送回仓库

### Gitee Go 自动运行

1. **准备私人令牌**：Gitee → 设置 → 私人令牌 → 新建（勾选 `projects` 权限）
2. **配置流水线变量**：进入仓库 → 流水线 → 全局参数，添加：

   | 变量名 | 值 | 私密 |
   |--------|-----|------|
   | `GITEE_USERNAME` | 你的 Gitee 登录用户名 | 否 |
   | `GITEE_TOKEN` | 上一步生成的令牌 | 是 |

3. **提交代码**：推送 `.workflow/rss-pipeline.yml` 到 Gitee 仓库
4. **手动触发**：流水线页面 → 找到 "Bilibili RSS 更新" → 点击执行
5. **自动更新**：定时触发已配置为每 6 小时自动运行

## UID 获取方式

访问 UP 主主页，URL 中包含的数字即为 UID：

```
https://space.bilibili.com/668510224/video
                               ^^^^^^^^^
                               这个就是 UID
```

## 环境要求

- Python 3.11+
- Chrome / Chromium（本地运行需要）
- ChromeDriver（自动下载，无需手动管理）