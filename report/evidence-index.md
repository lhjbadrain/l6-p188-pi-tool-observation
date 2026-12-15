# 结论与证据

各路径相对仓库根目录；附件哈希在evidence/SHA256SUMS.txt。固定Pi源码在prepare之后位于vendor/pi/。

| 编号 | 主张 | 源码/检查与附件 |
| --- | --- | --- |
| E01 | 官方参数准备基线通过 | packages/agent/test/agent-loop.test.ts:642；evidence/official-baseline.log |
| E02 | 缺参未进入工具但反馈错误 | agent-loop.ts:708/824/922；trace/normal.json、missing-value.json；tests/observation.test.ts |
| E03 | CLI/持久化为静态旁线 | coding-agent/src/core/agent-session.ts与session-manager.ts；report/report.md第2节，不声称落盘实测 |
| E04 | 初始预测有修正 | fixtures/predictions.json；report/collaboration.md，不包含对话原文 |
| E05 | 第7项完整载荷首差异 | evidence/pair-comparison.json；两组events数组 |
| E06 | 旧统计漏记、新统计补齐 | tests/observer-before.ts、observer.ts；patch/observer.patch；evidence/observer-red.log、observer-green.log |
| E07 | 正常/故障核心语义保持 | regression测试；trace/before-*.json与after-*.json；evidence/regression.log |
| E08 | 空串合法 | fixtures/empty-value.json；trace/empty-value.json |
| E09 | 官方40项和本地静态检查 | evidence/official-loop-regression.log、typecheck.log、lint.log |
| E10 | 执行后异常不回滚数组 | trace/variant-before.json、variant-after.json；evidence/personal-variant.log |
| E11 | 本人本机复验记录 | evidence/personal-local.log、trace/personal-local.json；report/self-assessment.md |

## 比较材料

S1：[OpenClaw tool-call-outcome.ts](https://github.com/openclaw/openclaw/blob/e31bbf056de321127988ec5c1a36ff1b59297de0/packages/agent-core/src/tool-call-outcome.ts)的finalizeToolCallOutcome与afterToolOutcome；agent-loop.ts的prepareToolCallEntry/validateToolCallForBatchAdmission。仅静态。

S2：[DSH pipeline.ts](https://github.com/deepseek-ai/deepseek-harness/blob/4b399c39a6d1479cd84ca591b4d7c88e24d38a96/packages/core/tools/src/pipeline.ts)的complete/finish/notifyResult；同目录batch.ts的BatchSettlement，contracts.ts的输入自校验约定。仅静态。

S3：[中文历史分析第3章](https://github.com/catyans/claude-code-source-analysis/blob/80caeac20d00885688cda5b953310da579ac37cb/03%20%E5%B7%A5%E5%85%B7%E7%B3%BB%E7%BB%9F.md)§1和§6。S4：[arXiv v1](https://arxiv.org/html/2604.14228v1)§16及开头CLI v2.1.88版本边界。历史分析，不是本组实跑。

S5：[官方hooks文档](https://code.claude.com/docs/en/hooks#posttoolusefailure)，2026-12-15取阅，当前行为资料，不反推历史快照。

固定tag核对见evidence/sources/tag-verification.json；源码获取清单中的失败请求不被用作实测结论。全文镜像与课程课件没有放入公开包，URL和已取得文件的哈希用于定位来源。

公开日志已将本机作业路径替换为<STUDY_ROOT>并去掉终端颜色控制符。personal-local.log是本人复验留下的输出，原终端对中文路径和部分符号的编码有损；测试数字仍可读，未用重新生成的日志冒充本人那次运行。
