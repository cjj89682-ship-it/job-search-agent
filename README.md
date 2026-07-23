# AI 求职对接助手

一个面向求职流程的本地 Web 应用。它可以对标岗位要求与个人简历，自动生成可编辑的面试表、HR 开场白、预测面试题和准备计划，并管理求职进度。

> 当前版本不会自动登录、抓取或批量操作招聘平台，也不会替用户发送消息。所有内容必须由本人核对确认。

## v0.1.0 功能

- 粘贴前程无忧或其他平台的岗位信息
- 提取公司、岗位、薪资、地点及技能关键词
- 将岗位要求与简历/项目经历逐项匹配
- 显示匹配技能、能力缺口和匹配度
- 生成可编辑的 HR 开场白
- 根据岗位生成预测面试题和准备计划
- 自动填充并保存面试表
- 保存求职状态，支持导出 CSV
- 根据 HR 消息生成三种回复建议

## 运行环境

- Python 3.10 或更高版本

## Windows 运行方法

在项目目录打开 PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

浏览器通常会自动打开：

```text
http://localhost:8501
```

## 测试

```powershell
python -m unittest discover -s tests -v
```

## 数据安全

- 面试记录默认保存在本机 `data/job_agent.db`
- `.env`、数据库和 Streamlit 密钥文件不会上传 GitHub
- 请勿在公开仓库中提交身份证号、电话号码、住址或 API Key
- AI 建议不能代替本人对薪资、经历、面试时间等事实的确认

## 版本计划

- `v0.1.0`：岗位对标、面试表、HR 回复、求职进度
- `v0.2.0`：接入可配置的大模型 API 与简历文件解析
- `v0.3.0`：浏览器扩展读取当前岗位页面，发送前仍由本人确认
