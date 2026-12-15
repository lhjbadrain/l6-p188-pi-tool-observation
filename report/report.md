# Pi 工具调用失败的观测与修复
## 固定模型输入下的参数校验与终态记录

李侯君　2601210357
《大语言模型与应用实践》L6第12节　2026年12月15日

### 1. 我研究的问题

缺少必填参数时，工具没有运行，下一轮模型却收到了错误。为什么只看执行后回调的统计程序没有记下这次失败？我选择课件P188的Pi案例，沿着一次工具请求查这个问题。

实验使用Pi v1.6.0，提交faac585884ae2c013a6b1400f3e9e77f10b34bac。echo工具要求提供字符串value。正常输入为{value:"hello"}；故障输入为{}，只删除这个字段。正常组进入工具1次，缺参组0次。两组都有tool_execution_end，缺参的结束事件带原调用ID和isError:true。

本地观测器原来在afterToolCall中记录结果。缺参在参数准备阶段返回，绕过了这个回调。我把统计入口改为消费tool_execution_end后，缺参记录由0条变成1条，工具执行次数仍为0。这里修的是本作业的观测程序，不是上游校验逻辑。

### 实验范围

模型流是固定输入：第一轮提出工具调用，第二轮返回stop。工具体只往sideEffects数组追加一行。Pi的循环、参数准备、Schema校验、调度、核心事件和结果回填均运行原源码。没有调用真实模型API，也没有执行文件编辑工具。

CLI、扩展桥接和SessionManager作了静态阅读。本次没有实跑JSONL落盘、重开或分支恢复，因此报告不以磁盘会话状态作为结论。工程记录、测试输出和对应文件放在附件，复验入口为replay.ps1。

环境准备、夹具与补丁代码、测试运行和报告初稿使用了AI辅助。我参与了输入预测、提示后的源码定位，并亲自重放了最后的变体。个人自评在报告末页说明这部分工作的独立程度。

<!-- pagebreak -->

## 2. 从测试入口找到拒绝分支

先运行官方agent-loop.test.ts中的should prepare tool arguments for validation。这个用例给edit工具传入oldText/newText，prepareArguments将它整理成edits数组后再校验。它证明了参数准备有效，并不是缺字段故障本身。

本地测试从tests/observation.test.ts进入tests/harness.ts，再调用packages/agent/src/agent-loop.ts中的agentLoop。下图用loop简称该源码文件。

[CALL_GRAPH]

prepareToolCall先查工具名，再准备和校验参数；校验通过后才进入beforeToolCall。异常被捕获为kind:immediate，实际工具体没有机会运行。通过准备的调用交给executePreparedToolCall；该函数还会捕获工具体抛出的异常。

模型提出的toolCall.id沿这两条分支保留。结束事件和toolResult消息都使用toolCallId，本实验为tool-1。结果追加到currentContext.messages后，下一轮streamFn实际收到对应反馈。工具请求次数、进入execute的次数和模型请求轮数分别计数。

外层入口在packages/coding-agent/src/cli.ts及main.ts；AgentSession把执行后回调桥接为扩展tool_result。会话持久化则在message_end后交给SessionManager.appendMessage。这个外层路径没有在本地循环测试中启动。接口名字相近，覆盖的阶段不同。

<!-- pagebreak -->

## 3. 正常输入与缺参输入

两组保持用户消息、工具名、调用ID和模型响应结构相同。Date.now固定为1000；执行耗时使用实测值。输入文件为fixtures/normal.json与missing-value.json。

| 观察项 | 正常 | 缺少value |
| --- | --- | --- |
| 模型请求次数 | 2 | 2 |
| 模型提出工具调用次数 | 1 | 1 |
| execute入口计数 | 1 | 0 |
| sideEffects行数 | 1 | 0 |
| start / end事件数 | 1 / 1 | 1 / 1 |
| end.toolCallId | tool-1 | tool-1 |
| end.isError | false | true |
| afterToolCall次数 | 1 | 0 |
| 第二轮toolResult内容 | echoed: hello | Validation failed；value: missing |

我最初预测缺参会执行两次。按提示找到immediate分支后，我改为预测不执行，实跑的入口计数为0。这个修正也提醒我：模型请求了两轮，不能据此判断工具运行了两次。

### 差异最早出现在哪里

按完整事件载荷逐项比较，第6项user message_end仍完全相同；第7项assistant message_start中的参数首先不同。这是主动注入的输入差异。到第9项tool_execution_start，两组的事件类型和ID仍相同，但args不同；第10项结束事件首次显示不同的结果状态。

两组核心事件类型序列均为18项。开始事件可以早于实际执行，所以我另外检查工具入口计数和sideEffects。故障反馈已经进入第二轮模型输入，旧观测器却为空，漏记位置因此可以缩小到执行后回调。

trace/normal.json和missing-value.json保留events、requests、messages、执行计数及观测记录；evidence/pair-comparison.json保存上述对齐结果。第二轮的done由夹具固定，不代表真实模型会自动修复输入。

<!-- pagebreak -->

## 4. 补丁只改变统计入口

修改前先要求观测器对缺参调用留下[{toolCallId:"tool-1",isError:true}]。实际返回[]，断言退出1，原始输出保存在evidence/observer-red.log。

tests/observer.ts保留按调用ID索引的Map。补丁移除afterToolCall中的records.set，改为在onEvent收到tool_execution_end时写入ID和错误状态。工具定义、参数校验、模型流及Pi源码均未修改。差异文件为patch/observer.patch。

| 条件 | 工具执行旧/新 | 观测记录旧/新 | 新记录状态 |
| --- | --- | --- | --- |
| 正常字符串 | 1 / 1 | 1 / 1 | 非错误 |
| 缺少value | 0 / 0 | 0 / 1 | 错误 |

为什么不在校验失败时补调afterToolCall？那会改变其他使用者收到回调的时机。已有结束事件能表达这次拒绝，本地统计读取它即可。为记一条失败而执行非法请求，还可能让工具在不满足输入条件时做事。

### 怎样检查没有改变执行

同一测试分别使用observer-before.ts和observer.ts，比较args、executeCalls、模型请求数、sideEffects、回调诊断、events、requests和messages。正常与缺参两组语义字段相同；比较时只去掉不确定的durationMs，原始耗时仍留在trace中。

Map使同一ID只有一个最终索引项。当前单测也检查开始事件不记账、重复ID覆盖和不同ID分开记录。不过，这不等于已测过真实并行批次或长期跨会话汇总。本轮记录也不含toolName，这些都是后续可以补的地方。

观测结果保存在内存中。进程崩溃或消费者尚未读到结束事件时，没有持久记录保证。补丁只解决这次直接工具请求的漏记，不负责证明外部工作已经成功提交。

<!-- pagebreak -->

## 5. 回归与两个边界条件

| 检查 | 结果 | 日志 |
| --- | --- | --- |
| 官方最窄基线 | 1通过 | official-baseline.log |
| 旧观测需求 | 按预期失败，退出1 | observer-red.log |
| 本地回归 | 5通过 | regression.log |
| 官方agent-loop文件 | 40通过 | official-loop-regression.log |
| 类型、格式及规则 | 退出0 | typecheck.log、lint.log |
| 执行后异常变体 | 1通过 | personal-variant.log |

上表日志均在evidence目录。统一入口核对每一步退出码，包括旧观测器的预期失败。6条本地测试不等于6种独立场景：实际循环条件有正常、缺参、空字符串、追加后抛错4类；还有重复输入的回归和手工事件单测。

### 空字符串

我原来认为{value:""}会像缺字段一样被拒绝，还把原因指向了工具名查找。实际执行了1次。工具名echo未变，参数value也确实是字符串；obj({value:str()})没有要求它非空。这个反例把名称匹配与参数约束分开了。

### 先追加，再抛错

最后的变体仍传合法参数，但工具体在sideEffects.push之后抛出boom。实测进入execute1次，数组保留1行，结束结果为错误，旧新观测器各记1条。第二轮收到boom。工具确实开始过，所以执行后回调也能看到这次失败。

我亲自运行该变体，结果为1 passed、5 skipped。最初对数组行数和写入顺序的解释有误；沿executePreparedToolCall的catch和工具体顺序核对后，才理清追加先于抛错，catch只转换错误，没有撤销已完成的追加。

实际环境为Windows、Node24.22.3与局部npm10.9.4。依赖使用原锁文件执行npm ci --ignore-scripts。默认Node未改；旁支p3的Node版本警告不影响已运行的agent测试。包首次准备需要网络，未在另一台干净机器验证安装。

<!-- pagebreak -->

## 6. 四套系统的观测边界

比较问题限定为：一次调用未正常完成时，结果怎样关联原请求，哪个观察点能够覆盖执行前拒绝？Pi为本地实跑，其余材料按静态或文档证据使用。

| 对象与版本 | 本次查到的机制 | 能说明什么 |
| --- | --- | --- |
| Pi v1.6.0，faac585 | immediate绕过execute和afterToolCall，end与toolResult仍保留ID和错误 | 执行后回调不足以统计全部直接请求终态 |
| OpenClaw v2026.11.7，e31bbf0 | afterToolOutcome携带executionStarted、errorKind；afterToolCall限于已开始执行 | 可以显式区分结果错误与工具是否开始 |
| DSH dsh-v0.2.3-alpha.2，4b399c3 | complete汇合到finish/notifyResult；最终tools/result与post-execute分工 | 策略回调与最终观察点不能混用 |
| Claude Code历史分析及当前文档 | 历史材料描述TrackedTool状态；当前文档说明校验拒绝跳过执行失败hook | 不能仅按回调名称推断覆盖范围 |

OpenClaw的固定源码中，validateToolCallForBatchAdmission捕获参数校验错误，prepareToolCallEntry将immediate结果标为executionStarted:false。tool-call-outcome.ts的finalizeToolCallOutcome可调用afterToolOutcome；afterToolCall另受executed.executionStarted条件限制。[S1]

DSH的NativeToolExecutor进入executeToolBatch。pipeline.complete处理post-result或final-result，最终调用notifyResult发布tools/result。contracts声明具体工具自行校验输入，因此不能把Pi的execute入口计数原样套到DSH。BatchSettlement仅在input.log存在时追加tool/call和tool/result，并用callId、sourceEventSeqs建立关联。[S2]

这两套系统没有在本次运行。结论限于固定文件和分支，未验证DSH的磁盘后端或恢复器。固定tag与提交核对记录放在evidence/sources/tag-verification.json。

<!-- pagebreak -->

## 7. 历史材料、实现取舍与协作

中文分析第3章描述Tool的inputSchema、validateInput与StreamingToolExecutor/TrackedTool状态。它能帮助区分排队、执行和结果产出，但不能单独证明缺参的完整hook路径。[S3]

arXiv:2604.14228v1明确分析CLI v2.1.88静态快照，§16列出证据类型与局限。当前官方hooks文档则说明：PostToolUseFailure面向已开始执行的失败，校验拒绝通过tool_use_error反馈，跳过相关hook。这是2026年12月15日保存的当前文档，不据此反推历史CLI完全相同。[S4][S5]

回到本次补丁，已有结束事件足够完成统计，没有必要同时修改Pi核心类型或增加存储。OpenClaw更细的执行阶段字段有助于诊断；DSH的来源序号有助于追查历史。但这两种能力都需要额外验证，不能由本次内存观测器代替。

### 三项实际取舍

第一，保留错误预测。我曾预测缺参执行2次，后来通过immediate分支和入口计数修正。报告留下修正过程，而不是把实测结果倒写成事前判断。

第二，改统计入口而不放宽校验。在AI协助下，补丁放在本地观测器。正常与缺参的核心轨迹没有变化；缺参记录补齐。这比为了触发执行后回调而改变调用流程更符合本次目标。

第三，把副作用与结果状态分开。我在最后变体里一度混淆sideEffects和observations。查工具体与catch后，才理解错误结果并不自动撤销先前动作。这个区别会影响以后判断带副作用工具能否重试。

源码检索、环境准备、辅助代码及补丁生成、运行命令和报告初稿均使用了AI帮助。我完成的是预测、提示后的查码、本机重放和结果解释。提交包只保留技术摘要与实验记录，不附对话摘录。源码路径和输出对应关系见report/evidence-index.md。

<!-- pagebreak -->

## 8. 自评与后续工作

李侯君　2601210357

本次没有课时答辩，我按课件要求完成了一轮变体练习。回顾实际过程，我不再采用最初10+10的满分估计。下面按已留下的记录给个人部分打分。

### 独立预测与代码定位：4/10

缺参、空字符串和执行后异常这几次预测中，我对执行次数、参数约束和记录顺序都有误判。定位immediate及executePreparedToolCall时，也用到了具体的搜索提示。我能够根据代码修正判断，但还没有达到在陌生调用链中独立、熟练导航的程度。

### 工具辅助复验与结果解释：7/10

我亲自重放了最后的变体，能找到测试结果，并在查阅工具体和catch后解释为什么报错时数组中的一行仍在。最初把工具数组与观测表混在一起，说明理解还不稳定。因此这一项也不按满分计。个人部分合计11/20。

### 对现有提交物的评阅估分

| 维度 | 分数 | 依据与不足 |
| --- | --- | --- |
| 代码路径与机制 | 16/20 | 核心循环和异常出口可查；CLI、会话状态保存仅静态阅读 |
| 实验与故障定位 | 21/25 | 有单变量、运行前判断、计数与首差异；真实循环场景较窄 |
| 补丁与回归 | 22/25 | 跑红、修复、语义对比与40项官方测试；缺真实混合批次和干净环境复验 |
| 架构比较与报告 | 8/10 | 同题比较且区分证据类型；未深入恢复与存储提交 |
| 个人演示 | 11/20 | 预测有误、提示后定位；本人重放并修正解释 |
| 合计 | 78/100 | 工程67/80，个人11/20；评阅估分，不是教师最终成绩 |

后续优先补真实SessionManager写入与重开回读，以及合法/缺参混合批次的顺序检查。现有结果只支持本报告的调用路径，不扩展成对整个Agent系统可靠性的判断。
