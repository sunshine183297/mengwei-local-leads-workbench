# 客户线索跟进工作台（安全精简版）

这是一个本地运行的客户线索整理工具，用于管理用户已经合法获得或自行整理的客户资料。当前安全版只提供手工新增、CSV/XLSX 导入、搜索筛选、跟进状态、负责人、下次跟进时间、统计和导出备份。

本项目不抓取客户，不登录闲鱼、淘宝、Upwork 等平台账号，不自动私信，不批量发布，不养号，也不提供绕过平台规则的功能。

## 安全产品模式

默认配置为：

```text
MATRIX_PRODUCT_PROFILE=safe_lead_tracker
```

后端采用路由白名单，只开放：

- `/api/v1/health`
- `/api/v1/public/*`
- `/api/v1/local-leads/*`

历史原型中的账号、抓取、发布、养号、调度、裂变和平台自动化路由不会在安全产品模式中注册；调度器和监控器也不会自动启动。

## 当前功能

- 手工新增、编辑和删除客户线索
- 记录客户来源、联系方式、负责人和备注
- 记录新线索、已联系、跟进中、已成交、已放弃
- 安排下次跟进时间并统计逾期项目
- 导入 UTF-8/GB18030 CSV 或 XLSX
- 导出 CSV/XLSX 独立备份
- 按客户名称、联系方式、沟通记录或备注搜索

导入表头：

```text
客户名称,联系方式,来源,跟进状态,负责人,下次跟进时间,最近沟通,备注
```

其中“客户名称”为必填。

## 本地开发

后端：

```powershell
cd backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .[dev]
$env:MATRIX_PRODUCT_PROFILE="safe_lead_tracker"
uvicorn app.main:app --reload
```

前端：

```powershell
cd frontend
npm install
npm run dev
```

测试与构建：

```powershell
cd backend
pytest

cd ..\frontend
npm run build
```

## 开源来源与增值内容

本仓库 Fork 自 [`22kk12/mengwei-local-leads-workbench`](https://github.com/22kk12/mengwei-local-leads-workbench)，原项目和本 Fork 均保留 MIT License，详见 [LICENSE](LICENSE)。

原仓库是 Tauri 2 + Vue 3 + FastAPI + SQLite 的半开发工作台原型，并明确不保证可直接投入生产。本分支的增值内容是安全产品模式、路由收敛、线索字段和导入导出、中文界面、测试与交付说明；不声称拥有原项目版权。

仓库仍保留部分历史研究代码以方便对照上游，但默认安全产品模式不会向用户暴露或启动这些模块。发布商品或提供安装服务时，应如实说明开源来源、许可证和实际服务内容。

## 数据与合规边界

- 只录入、导入和处理你有权保存的客户资料。
- 真实数据导入前应删除不需要的敏感字段。
- 建议每周导出 XLSX 备份，并自行保护备份文件。
- 不承诺获客数量、成交、盈利、平台过审或永久稳定。
- 不将本工具用于垃圾营销、违规骚扰或未经授权的数据处理。

## License

MIT License. See [LICENSE](LICENSE).
