import { readFileSync, writeFileSync } from "node:fs";
import { agentLoop } from "../vendor/pi/packages/agent/src/agent-loop.ts";
import type { AgentEvent, AgentLoopConfig, AgentTool, StreamFn } from "../vendor/pi/packages/agent/src/types.ts";
import {
	type AssistantMessage,
	createAssistantMessageEventStream,
	type JsonObject,
	type Message,
	type Model,
} from "../vendor/pi/packages/ai/src/index.ts";
import { obj, str } from "../vendor/pi/packages/schema/src/index.ts";
import { createObserver } from "./observer.ts";
import { createObserver as createBeforeObserver } from "./observer-before.ts";

const timestamp = 1000;
const model: Model<"openai-responses"> = {
	id: "mock",
	name: "mock",
	api: "openai-responses",
	provider: "openai",
	baseUrl: "https://example.invalid",
	reasoning: false,
	input: ["text"],
	cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 },
	contextWindow: 8192,
	maxTokens: 2048,
};

function assistant(content: AssistantMessage["content"], stopReason: AssistantMessage["stopReason"]): AssistantMessage {
	return {
		role: "assistant",
		content,
		stopReason,
		api: "openai-responses",
		provider: "openai",
		model: "mock",
		timestamp,
		usage: {
			input: 0,
			output: 0,
			cacheRead: 0,
			cacheWrite: 0,
			totalTokens: 0,
			cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0, total: 0 },
		},
	};
}

/** Run fixed model responses through the real Pi loop and save boundary observations. */
export async function runCase(
	fixture: "normal" | "missing-value" | "empty-value" | "throw-after-effect",
	traceName: string,
	observerVersion: "before" | "after" = process.env.L6_OBSERVER === "before" ? "before" : "after",
) {
	const observer = observerVersion === "before" ? createBeforeObserver() : createObserver();
	// Trust boundary: JSON fixtures are model-supplied raw arguments, before schema validation.
	const args: JsonObject = JSON.parse(readFileSync(new URL(`../fixtures/${fixture}.json`, import.meta.url), "utf8"));
	const sideEffects: Array<{ toolCallId: string; value: string }> = [];
	let executeCalls = 0;
	const hookObservations: Array<{ toolCallId: string; isError: boolean }> = [];
	const requests: Message[][] = [];
	const timeline: Array<{ kind: string; toolCallId?: string; isError?: boolean }> = [];
	const schema = obj({ value: str() });
	const tool: AgentTool<typeof schema, { value: string }> = {
		name: "echo",
		label: "Echo",
		description: "Append value to an in-memory ledger",
		parameters: schema,
		async execute(toolCallId, params) {
			executeCalls++;
			timeline.push({ kind: "execute", toolCallId });
			sideEffects.push({ toolCallId, value: params.value });
			if (fixture === "throw-after-effect") throw new Error("boom");
			return { content: [{ type: "text", text: `echoed: ${params.value}` }], details: { value: params.value } };
		},
	};
	const config: AgentLoopConfig = {
		model,
		convertToLlm: (messages) =>
			messages.filter(
				(m): m is Message =>
					m.role === "system" || m.role === "user" || m.role === "assistant" || m.role === "toolResult",
			),
		afterToolCall: async ({ toolCall, isError }) => {
			timeline.push({ kind: "afterToolCall", toolCallId: toolCall.id, isError });
			hookObservations.push({ toolCallId: toolCall.id, isError });
			observer.afterToolCall({ toolCall, isError });
			return undefined;
		},
	};
	const streamFn: StreamFn = (_model, context) => {
		requests.push(structuredClone(context.messages));
		const first = requests.length === 1;
		const stream = createAssistantMessageEventStream();
		queueMicrotask(() => {
			const message = first
				? assistant([{ type: "toolCall", id: "tool-1", name: "echo", arguments: structuredClone(args) }], "toolUse")
				: assistant([{ type: "text", text: "done" }], "stop");
			stream.push({ type: "done", reason: first ? "toolUse" : "stop", message });
		});
		return stream;
	};
	const events: AgentEvent[] = [];
	const stream = agentLoop(
		[{ role: "user", content: "echo the supplied value", timestamp }],
		{ messages: [], tools: [tool] },
		config,
		undefined,
		streamFn,
	);
	for await (const event of stream) {
		observer.onEvent(event);
		events.push(structuredClone(event));
	}
	const messages = await stream.result();
	const artifact = {
		fixture,
		observerVersion,
		args,
		executeCalls,
		modelRequests: requests.length,
		sideEffects,
		hookObservations,
		observations: [...observer.records.values()],
		timeline,
		events,
		requests,
		messages,
	};
	writeFileSync(new URL(`../trace/${traceName}.json`, import.meta.url), `${JSON.stringify(artifact, null, 2)}\n`);
	return artifact;
}
