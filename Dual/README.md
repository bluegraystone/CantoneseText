# 粤声 · 双向翻译

## 启动

1. 按[根目录说明](../README.md)恢复语音引擎和听写依赖。推荐 Windows 短路径。已有交付包内的 Dual/models 可以直接使用。
2. 从源码安装时，在仓库根目录用 cmd 执行下列命令。首次准备需要联网下载两套公开权重（约 4.66 GB），建议在开发机转换。若便携环境启用了离线模式，另开一个 cmd 窗口执行。

   ~~~bat
   GPT-SoVITS-v2pro-20250604\runtime\python.exe -X utf8 Dual\prepare_models.py
   ~~~

3. 双击 Dual/Start.cmd。默认 CPU，浏览器只连接本机。与 bridge 服务不能同时占用 17861。支持将 CT_TRANSLATION_DIR 指向含两个方向的模型目录。

## 使用

选择目标语言，打字或上传 WAV。文件优先，单段最长 300 秒、20 MB，建议 16 kHz 单声道。单次文稿上限 3000 字。选择翻译并生成语音，或先翻译，核对姓名、数字和语气再朗读。可分别保存译文和 WAV。

默认声音使用恢复环境中的参考音。只导入本人或获授权的录音。首次启动角色为空。data 保存本地角色与输出，不要将它或任何用户素材打包。模型由独立 CPU 进程按方向加载，完成翻译后退出。

## 验证范围

开发机通过四种短句接口测试，包括两种语言各自的文字和音频输入。自动翻译可能保留方言词或误译。五分钟听写已测，长篇全自动翻译质量和客户设备性能需现场验证。

## 模型来源

[普通话转粤语](https://huggingface.co/botisan-ai/mt5-translate-zh-yue) · [粤语转普通话](https://huggingface.co/botisan-ai/mt5-translate-yue-zh)。Botisan AI 模型卡标注 Apache-2.0。转换使用 CTranslate2 INT8。源码仓库不含权重，分发时请保留上游许可与来源。
