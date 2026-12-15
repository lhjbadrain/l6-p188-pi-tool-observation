import type { AfterToolCallContext, AgentEvent } from "../vendor/pi/packages/agent/src/types.ts";

/** Record final tool outcomes by ID for one loop invocation. */
export function createObserver() {
	const records = new Map<string, { toolCallId: string; isError: boolean }>();
	return {
		records,
		afterToolCall(context: Pick<AfterToolCallContext, "toolCall" | "isError">) {
			records.set(context.toolCall.id, { toolCallId: context.toolCall.id, isError: context.isError });
		},
		onEvent(_event: AgentEvent) {
			// Before the fix, only the after-execution hook records an outcome.
		},
	};
}
