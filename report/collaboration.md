# 协作与判断摘要

李侯君（2601210357）一人完成本次课程作业。AI辅助源码检索、环境准备、辅助程序与补丁生成、运行核查和报告初稿；本人参与预测、提示后的代码定位，以及个人变体的本地复验和解释。这里记录技术过程，不附聊天摘录。

| 判断 | 初始认识与修正 | 核查位置 |
| --- | --- | --- |
| 缺参是否执行 | 初始预测2次，查immediate分支后改为0次，入口计数支持修正 | fixtures/predictions.json；trace/missing-value.json；Pi prepareToolCall |
| 记录入口放哪里 | 为记录失败而继续执行无效请求会增加无效工作，最终采用只移动本地统计入口的方案 | patch/observer.patch；observer-red.log与observer-green.log |
| 错误是否撤销副作用 | 初始对数组行数和写入顺序判断有误；查工具体先push后throw及catch后，解释为追加已完成且未回滚 | trace/variant-after.json；tests/harness.ts；Pi executePreparedToolCall |

个人复验的既有本机日志在evidence/personal-local.log，实跑1 passed、5 skipped；控制台编码使部分中文路径和状态符号乱码，计数与退出0可辨。该记录与批量重放结果分开保存。

本人的独立程度仍有不足，个人自评4+7=11/20；不将有具体提示的定位与解释记为无需帮助的熟练掌握。
