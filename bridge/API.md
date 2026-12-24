> 此页仅适用于 Bridge 0.1。使用新版双向翻译请阅读 [用户指南](../docs/USER.md)、[开发者指南](../docs/DEVELOPER.md) 或 [Agent 指南](../AGENTS.md)。

# CantoneseText Bridge 0.1 · 本机 HTTP API

本接口供引擎同机后端调用。浏览器跨域、远程网关、异步任务与多客户隔离尚未提供。

## 启动

在已部署引擎的项目根目录运行以下 PowerShell 示例。调用方生成临时令牌并传给子进程。CPU 模式把启动参数改为 cpu --headless。

```powershell
$env:CT_SESSION = [guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N')
Start-Process -FilePath '.\bridge\Start-Bridge.cmd' -ArgumentList '--headless'
$base = 'http://127.0.0.1:17861/v1'
$headers = @{Authorization = 'Bearer ' + $env:CT_SESSION}
```

等控制台显示监听地址，再在同一 PowerShell 会话执行以下示例。仅使用已获授权的角色。

```powershell
$state = Invoke-RestMethod -Method Post -Uri "$base/roles" -Headers $headers -ContentType 'application/json' -Body '{}'
$state.roles
$role = Read-Host '输入列表中的授权角色名'
if ($role -cnotin $state.roles) { throw '请先在工作台建声或选择已有角色' }
$json = @{role=$role;lang='yue';text='我哋今日一齊飲茶。'} | ConvertTo-Json -Compress
$file = Join-Path $PWD ((New-Guid).Guid + '.wav')
Invoke-WebRequest -UseBasicParsing -Method Post -Uri "$base/speak" -Headers $headers -ContentType 'application/json' -Body ([Text.Encoding]::UTF8.GetBytes($json)) -OutFile $file
```

## 请求与响应

全部使用 POST、UTF-8 JSON 和 Authorization: Bearer <会话令牌>。Host 必须是 127.0.0.1:17861。如发送 Origin，必须与本机服务同源。下表路径均相对 /v1/。

| 路径 | 请求字段 | 成功返回 |
|---|---|---|
| roles | {} | roles 数组、device（cpu 或 cuda） |
| asr | data, lang | text |
| rewrite | text, lang | text，供人工复核 |
| create | role, data, lang, text, consent | role |
| material | role, data, lang, text, consent | role, count，仅追加素材 |
| preview | role | audio/wav 原声 |
| export | role | application/zip，含 reference.wav 和 prompt.json |
| import | role, data, consent | role，使用新名称 |
| speak | role, lang, text | audio/wav 二进制，48 kHz 双声道 PCM 16 位 |

- lang 明确传 zh 或 yue。听写、建声、追加素材指原语言，改写和合成指目标语言。合成不自动调用改写。
- text 最多 500 字。建声及素材使用录音原文，素材原文限单行且不含竖线。新角色名用 1–32 个中文、字母、数字、下划线或短横线，不能重名。
- data 为文件字节的标准 Base64，不带 Data URL 前缀。import 使用快速包 ZIP，其余使用 WAV（8–96 kHz，单声道或双声道）。听写每段最多 120 秒，建声与素材每段 3–10 秒。请求体总计最多 34,000,000 字节，含编码开销。
- consent 为 JSON 布尔值 true，仅在核实授权后传入。快速包含明文录音和文稿，不含专属权重。
- 响应成功为 200。400 检查输入，403 检查令牌、Host 及 Origin，500 检查引擎环境。错误响应可能只有空对象，按状态码判断。
- 服务串行处理。宿主应避免阻塞界面，首次加载可预留 300 秒。超时不表示取消，追加素材和生成文件前先查结果，避免盲目重试。令牌只保留在受信任进程中。
