# CantoneseText

Windows x64 普通话和粤语离线配音工具，使用 GPT-SoVITS v2Pro 和 SenseVoice。开发中。

## 恢复环境

1. 把仓库下载到短路径，例如 D:\CantoneseText。使用 Python 3.10+ 执行 python restore.py 补齐识别模型和识别库。
2. 从 [上游整合包](https://huggingface.co/lj1995/GPT-SoVITS-windows-package/resolve/main/GPT-SoVITS-v2pro-20250604.7z) 下载普通版。SHA-256 为 bd60d0796553ff05d8568136e199c13e0dc22ebe2ed24273134e34ed6f215cd6 。用 7-Zip 解压到仓库根目录，确保 GPT-SoVITS-v2pro-20250604/runtime/python.exe 存在。预留 30 GB。
3. 在 cmd 中执行 call env.cmd，然后执行 runtime\python.exe -X utf8 ..\work\recognize.py ..\work\asr\yue.wav auto 测试粤语。普通话替换为 zh.wav。

## 目标

录音创建多个授权角色，语音听写或手动输入文字，可编辑文案，普通话与粤语分别可选。口语改写默认关闭。训练与推理分离。未完成的功能以代码实测为准。

仅使用本人或获授权的声音。不要提交录音、权重、训练集或缓存。各上游组件和模型受各自许可约束。

## 双向翻译

[Dual 使用与恢复说明](Dual/README.md) · 支持普通话与粤语互译，文字或 WAV 输入，译文和音频输出。保留原有 Bridge，两个服务使用同一端口，请分别启动。训练入口为本机 9847 端口。
