import type { AfterToolCallContext, AgentEvent } from "../vendor/pi/packages/agent/src/types.ts";

/** Record final tool outcomes by ID for one loop invocation. */
export function createObserver() {
	const records = new Map<string, { toolCallId: string; isError: boolean }>();
	return {
		records,
		afterToolCall(_context: Pick<AfterToolCallContext, "toolCall" | "isError">) {
			// The hook remains available for diagnostics; final outcomes are recorded below.
		},
		onEvent(event: AgentEvent) {
			if (event.type === "tool_execution_end") {
				records.set(event.toolCallId, { toolCallId: event.toolCallId, isError: event.isError });
			}
		},
	};
}
