# BabyCare AI | 智能母婴育儿助手

面向新手父母的育儿知识助手。通过 Python / Streamlit 网页调用阿里云百炼中已经发布的工作流，复用现有意图路由、知识库及生成逻辑。

> 本仓库包含网页及 API 接入层，不包含百炼内部工作流、知识库原文、真实评测成绩或任何真实密钥。产品为求职演示版，非医疗服务。

## 产品能力

- 面向科学喂养、医疗知识参考、教育启蒙和默认兜底分支的问答（实际能力由百炼工作流决定）
- 保存百炼 session_id，在会话内支持多轮追问（需在工作流中配置历史记忆）
- 新建对话、示例问题、空回答与接口异常反馈
- 演示访问码和每次浏览器会话 20 次调用的软限制
- API Key 在服务端读取，不发送给浏览器

## 架构

网页交互（Streamlit） → HTTP API（Python） → 阿里云百炼工作流 → 回答聚合 → 网页展示

## 线上部署：无需本地安装 Python

1. 前往 https://github.com/new 创建仓库 BabyCare-AI，推荐添加 README 可见性根据共享需要选择 Public 或 Private。
2. 解压项目包，在仓库中选择 Add file → Upload files，上传项目文件 **本身**，不要只上传 ZIP。保证 app.py、bailian_client.py、requirements.txt、README.md 位于仓库根目录。若隐藏文件未被上传，可通过 Add file → Create new file 创建 .gitignore 和 .streamlit/config.toml，再复制相应内容。
3. 提交 Commit changes。
4. 前往 https://share.streamlit.io/，以 GitHub 登录并授权访问该仓库，选择 Create app → 已有应用。
5. Repository 选择自己的仓库；Branch 选择 main（或者实际默认分支）；Main file path 填 app.py。
6. 打开 Advanced settings → Secrets，将 secrets.example.toml 中三项配置复制进去并替换真实值。API Key 使用新创建的密钥，切勿提交真实 Secrets 到仓库。
7. 保存并 Deploy，部署完成后使用生成的 streamlit.app 链接，输入演示码并测试。
8. 建议给面试官同时提供 GitHub 地址、受控 Demo 链接及录屏。网页是否可访问取决于网络、部署和百炼账户状态。

官方文档：
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management
- https://help.aliyun.com/zh/model-studio/invoke-workflow-application

## 本地运行（可选）

要求 Python 3.10+；推荐 3.12。

1. 安装依赖：`python -m pip install -r requirements.txt`
2. 复制 secrets.example.toml 的内容，新建 .streamlit/secrets.toml，填入真实值。
3. 执行 `python -m streamlit run app.py`。
4. 在浏览器打开命令提示的本地网址。

## 测试（无 API Key）

```bash
python -m unittest discover -s tests -v
```

测试通过模拟 HTTP 响应检查请求、上下文、空输出、异常行为，不替代真实百炼联调。

## 联调验收

- 使用一条实际育儿问题，确认返回非空回答。
- 连续追问，确认智能体使用同一会话的上下文；新建对话后检查上下文不再关联。
- 测试三个业务分支及默认兜底分支。
- 检查风险问题的安全引导、接口异常与空回复的提示。
- 记录实际测试结果和失败案例，在项目资料中如实展示。

## 使用边界

本项目默认使用华北2（北京）地域的 DashScope 工作流应用接口，请根据你自己的百炼业务空间确认适用性。若开始节点有自定义必填参数，需在 bailian_client.py 中依照已发布工作流接口补充 biz_params。

演示访问码和每会话限制只是基础保护，不等于全局限流或正式身份认证。部署前应设置百炼用量监控、合理预算及访问范围；避免处理真实儿童敏感数据。用户点击新建对话只清理网页内会话状态，不代表删除百炼云端历史。生产化需另行设计访问控制、隐私合规和安全评测。
