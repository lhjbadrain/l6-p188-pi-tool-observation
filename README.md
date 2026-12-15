# Pi工具调用失败的观测与修复

李侯君 · 2601210357 · 《大语言模型与应用实践》L6 P188

公开仓库：https://github.com/lhjbadrain/l6-p188-pi-tool-observation

工具缺少必填参数时，Pi会在执行前返回错误。本项目复现只监听执行后回调的观测器为何漏记，并将本地统计入口移至tool_execution_end。

固定Pi v1.6.0，提交faac585884ae2c013a6b1400f3e9e77f10b34bac。固定模型响应，不调用付费模型；循环、校验、事件和反馈运行原源码。

## 阅读

- [8页报告](output/pdf/2601210357_李侯君_L6报告_提交版.pdf) · [可编辑正文](report/report.md)
- [完整代码包](output/2601210357_李侯君_L6代码包_提交版.zip)
- [第一人称自评](report/self-assessment.md) · [评阅估分及依据](report/assessment.md)
- [证据索引](report/evidence-index.md) · [协作与取舍摘要](report/collaboration.md)
- [输入与预期](fixtures/expectations.json) · [预测修正摘要](fixtures/predictions.json)

## 重放

需要Windows PowerShell、Git、Node22.19或更新版本，以及可用于安装局部npm的已有npm。首次准备需要网络，之后的测试不需要真实模型API。

```powershell
# 新机器先准备固定源码和依赖；当前已准备的环境可跳过
.\replay.ps1 -Case prepare
# 运行全部检查
.\replay.ps1 -Case all
```

可用$env:L6_NODE_EXE指定独立node.exe。代码包不含Node、npm缓存、Pi工作区或第三方全文镜像。Pi按固定提交获取，依赖按原package-lock.json执行npm ci --ignore-scripts。首次安装未在第二台机器验证。

也可分别选择normal、fault、fixed、personal。fault会让旧观测器需求测试退出1；入口核对这一预期后返回0。all包括5条本地回归、1条执行后异常变体、40项官方循环测试和静态检查。只跑personal时会显示1 passed、5 skipped，这不是漏跑全部检查的统计。

```powershell
# 附件校验需要Python 3.10以上版本
python scripts/verify-artifacts.py
```

此命令只核对当前附件哈希，不运行测试。重放会覆盖同名trace/log；重放前可保留原包，或在新的检出副本运行。重新打包及更新哈希用python scripts/package-study.py。

如需从正文重建PDF，安装Python包reportlab和pypdf后运行python scripts/build-report.py；默认使用Windows宋体。重建PDF不是运行实验的前置条件。

## 范围和来源

4类真实循环条件为正常、缺参、空串和先追加后抛错。JSONL重开、完整CLI、真实并行批次未实测。OpenClaw和DeepSeek Harness为固定源码静态对读，Claude Code为历史分析与当前官方文档。

AI辅助完成了源码检索、脚手架与补丁生成、测试命令和报告初稿；本人进行了预测、提示后查码、个人变体的本地复验与解释。包内只保留技术摘要，不包含私人聊天或对话摘录。11/20为依据过程记录形成的个人自评稿，78/100为评阅估分，不是教师成绩。

## 文件

tests/为本地辅助程序，patch/为最小差异，fixtures/为输入和预期，trace/为实际事件/模型输入/结果，evidence/为原始测试输出和版本资料，report/为报告与出处。

研究使用的第三方项目和材料保持各自许可，参见[SOURCES.md](SOURCES.md)。本仓库没有发布第三方源码镜像，也没有把对方实验数据作为本次结果。
