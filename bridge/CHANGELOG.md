# CantoneseText Bridge 更新记录

## 0.1 · 阶段交付

[功能基线 1698654](https://github.com/bluegraystone/CantoneseText/commit/1698654b6b8c25109ece056f2695d61416c57334)

- 已交付浏览器工作台、本机 HTTP 接口、CPU 与 CUDA 推理、快速建声、多角色切换、快速包导入导出及训练素材追加。
- 支持分段听写与编辑、词表改写预览、普通话或粤语配音和 WAV 下载。
- 开发机已验证 CPU 双语合成、快速包往返、授权检查和 Chrome GPU 流程。录音流程使用模拟麦克风。
- 本次补充 [Agent 交接说明](AGENTS.md) 和 [API 参考](API.md)，运行代码和接口版本保持不变。

### 尚未验收或交付

真实客户设备与录音、专属模型端到端训练、完整权重迁移、智能翻译、跨机与多客户部署、ComfyUI 节点及精简安装包。后续阶段见 [Lara 交付说明](README.md)。
