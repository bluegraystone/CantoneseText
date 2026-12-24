# 开发者指南｜Dual 部署与集成

适用代码基线 [a16eae2](https://github.com/bluegraystone/CantoneseText/tree/a16eae2)。面向 Windows x64 单机。目标是让同机宿主接收普通话或粤语，返回另一种语言的可编辑文本与 WAV。

## 1. 部署前先核对目录

~~~text
CantoneseText/
  env.cmd
  restore.py
  Train.cmd
  GPT-SoVITS-v2pro-20250604/
    runtime/python.exe
    GPT_SoVITS/configs/tts_infer.yaml
    GPT_SoVITS/pretrained_models/
  work/
    engine.py    studio.py    recognize.py
    asr/         asrlib/      home/       temp/
  Dual/
    Start.cmd    server.py    translate.py    index.html
    prepare_models.py             源码恢复工具，模型齐备时无需运行
    models/
      zh-yue/                    普通话转粤语
      yue-zh/                    粤语转普通话
    data/                        首次启动创建
  bridge/                        旧版集成，按需保留
~~~

**拿到交付包**：将 ZIP 中的 Dual 目录解压到已有环境根目录，确保 `Dual/../env.cmd` 存在。不要再套一层同名目录，也不要放到 runtime 或 GPT_SoVITS 内部。若已有 Dual，请用独立目录测试新版，保留原来的 data。双向模型随交付包提供，不需手填路径。单独的两个翻译模型不能替代听写、语音合成引擎和 Python 依赖。

**从源码恢复**：在可写的短路径准备仓库，建议为整合包及其解压预留至少 30 GB，翻译权重下载和转换另留空间。下面的命令均从项目根目录执行。

1. 使用 Python 3.10 或以上运行 `python restore.py`。首次联网获取 SenseVoice、词表、两条默认参考音和便携 Python 3.9 对应的识别库。不要用系统 Python 直接启动服务。
2. 下载 [GPT-SoVITS v2Pro Windows 整合包](https://huggingface.co/lj1995/GPT-SoVITS-windows-package/resolve/main/GPT-SoVITS-v2pro-20250604.7z)，核对 SHA-256 后用 7-Zip 解压至项目根目录。仓库原说明记录的校验值为 `bd60d0796553ff05d8568136e199c13e0dc22ebe2ed24273134e34ed6f215cd6`。不一致时先核对来源和版本。
3. 如果已有交付包的 models，核对目录后跳过转换。否则在未执行 env.cmd 的新命令提示符中运行下面的命令。该脚本需要联网，建议在开发机执行，再把转换结果放到客户机。

~~~bat
GPT-SoVITS-v2pro-20250604\runtime\python.exe -X utf8 Dual\prepare_models.py
~~~

4. 检查两方向各自包含 `config.json`、`model.bin`、`shared_vocabulary.json` 和 `spiece.model`。恢复脚本会跳过已存在的方向目录，残缺目录请保留并改用新的空目录恢复。公开模型卡和许可证随分发版本保留。
5. 双击 `Dual/Start.cmd`。以默认声音跑一条短句，切换方向再试。要验证识别，用 work/asr 下与来源语言对应的 zh.wav 或 yue.wav。不要把网页能打开当成翻译或合成通过。

## 2. 启动与资源

| 入口 | 作用 | 注意事项 |
|---|---|---|
| Dual/Start.cmd | 默认 CPU 启动 | 本机 127.0.0.1，端口 17861 |
| Dual/Start.cmd gpu | 尝试用 CUDA 合成 | 仅翻译仍固定用 CPU。检查 roles 响应中的 device |
| bridge/Start-Bridge.cmd | 旧版 Bridge 0.1 | 与 Dual 共用端口，不能同时启动 |
| 根目录 Start.cmd | 原配音程序 | 不提供新版双向翻译页面 |
| 根目录 Train.cmd | 独立训练页面 | 本机 9847，训练不属于翻译请求 |

Start.cmd 调用上一级 env.cmd，设置工作目录、便携 Python 和缓存路径。默认翻译目录为 Dual/models。只有把模型放到别处时才设置环境变量，例如在命令提示符中运行：

~~~bat
set "CT_TRANSLATION_DIR=D:\SpeechModels"
call Dual\Start.cmd
~~~

该变量指向直接包含 zh-yue、yue-zh 的父目录。不要指向某个 model.bin。prepare_models.py 始终写入 Dual/models；环境变量只控制服务读取位置。

语音由 GPT-SoVITS v2Pro 合成，听写由独立识别进程完成。翻译按方向启动 CPU 子进程，采用 CTranslate2 INT8，结束后退出。开发机短句翻译进程峰值约 1 GiB，单独 CPU 合成测试进程峰值曾约 5.1 GiB。两者不是整机最低配置。正式部署请在目标机实测启动、持续运行和长文峰值。

## 3. 同机 HTTP 接口

浏览器使用启动脚本自动生成的会话。宿主集成请通过子进程环境传入临时 CT_SESSION，勿把令牌写入源码、网页日志或交接文件。服务不提供远程认证、用户隔离或异步队列。不要开放外网端口。

以下 PowerShell 示例从根目录运行。先关闭已有的 17861 服务，保留启动窗口以便观察和停止服务。

~~~powershell
$env:CT_SESSION = [guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N')
$headers = @{ Authorization = 'Bearer ' + $env:CT_SESSION }
Start-Process -FilePath '.\Dual\Start.cmd' -ArgumentList '--headless' -WorkingDirectory $PWD.Path
Remove-Item Env:CT_SESSION
$base = 'http://127.0.0.1:17861/v1'
~~~

看到服务监听后在同一 PowerShell 窗口运行。例子使用默认声音，文件以随机名称保存。

~~~powershell
function Invoke-CantoneseText {
    param([string]$Operation, [hashtable]$Payload, [string]$OutputPath)
    $json = ConvertTo-Json -InputObject $Payload -Compress
    $request = @{
        Method='Post'
        Uri="$base/$Operation"
        Headers=$headers
        ContentType='application/json'
        Body=[Text.Encoding]::UTF8.GetBytes($json)
    }
    if ($OutputPath) { $request.OutFile = $OutputPath }
    Invoke-RestMethod @request
}
Invoke-CantoneseText roles @{}
$source = 'zh'
$target = 'yue'
$original = '你明天几点到车站？'
$translation = Invoke-CantoneseText translate @{lang=$target; text=$original}
$translation.text
$file = Join-Path $PWD ((New-Guid).Guid + '.wav')
Invoke-CantoneseText speak @{lang=$target; text=$translation.text} $file
Get-Item $file
~~~

音频输入先调用 asr，得到的 text 替换上例的 original，再执行翻译和合成。反向时把 source 设为 yue、target 设为 zh，并选择粤语录音。

~~~powershell
$wav = Join-Path $PWD "work\asr\$source.wav"
$data = [Convert]::ToBase64String([IO.File]::ReadAllBytes($wav))
$original = (Invoke-CantoneseText asr @{lang=$source; data=$data}).text
~~~

### 请求与返回

所有操作使用 POST /v1/操作名、Bearer 会话和 UTF-8 JSON。zh 表示普通话，yue 表示粤语。音频 data 为原始文件的 Base64 字符串，无 data URL 前缀。全流程由宿主按顺序调用，服务没有单次返回文字和音频的合并接口。

| 操作 | 请求字段 | 成功结果 |
|---|---|---|
| roles | 空对象 | roles 数组、device；空角色列表也可使用默认声音 |
| asr | lang 为源语言、data 为 WAV | text 为听写原文 |
| translate | lang 为目标语言、text 为原文 | text 为译文，seconds 为耗时秒数，peak 为翻译进程峰值 MiB |
| speak | lang 为目标语言、text 为定稿、role 可省略 | audio/wav。省略角色时用目标语言默认音色 |
| rewrite | lang、text | text 为词表替换结果，只适用于原工作台 |
| create | role、lang、text、data、consent 为 true | role 为新角色名 |
| preview / export | role | 原声 WAV / 快速包 ZIP |
| import | 新 role、data 为快速包、consent 为 true | 新角色名，原声语言和原文从包内读取 |
| material | 已有 role、lang、单行 text、data、consent 为 true | role 和累计 count，不触发训练 |

- 页面 WAV 限 20,000,000 字节。服务限制整个 JSON 请求体最多 34,000,000 字节。听写最长 300 秒，1–2 声道，采样率 8–96 kHz，须包含有效声音。普通文本上限 3000 字，角色原文最多 500 字。长文由宿主分段并保持顺序。
- 新角色名 1–32 位，使用汉字、字母、数字、下划线或短横线；不得重名。参考音和训练素材为 3–10 秒。快速包只有 reference.wav 和 prompt.json，解压合计小于 9,000,000 字节。
- 400 检查输入、授权和模型目录。403 检查本机地址、Origin、会话令牌。500 查看本机运行环境及资源。服务串行执行任务，写入类操作超时后先查询结果，避免重复追加。

## 4. 兼容、数据与替换

Bridge 0.1 的文本上限 500 字、听写 120 秒，使用 work/roles。Dual 使用 Dual/data/roles，原角色不会自动迁移。用已获授权的快速包导出再导入，专属权重不会装入快速包。保留旧接口时参考 [Bridge API](../bridge/API.md)。

默认语音参考文件在 work/asr。Dual/data 下的 roles、output、training_data、temp 均属本机运行数据。专属模型需同名 .ckpt 和 .pth 成对存在。打包时排除整个 data、用户音频和训练结果。

更换翻译模型时核对 Dual/translate.py 的提示前缀、分词器、繁简转换和推理格式。只有兼容该格式的模型才可直接切换目录。更换推理后端时保持翻译进程的 JSON 输入与返回约定，再执行 [四路验收](../AGENTS.md)。模型来源为 [普通话转粤语](https://huggingface.co/botisan-ai/mt5-translate-zh-yue) 和 [粤语转普通话](https://huggingface.co/botisan-ai/mt5-translate-yue-zh)。
