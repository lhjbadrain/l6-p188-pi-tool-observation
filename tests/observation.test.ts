import { afterEach, expect, it, vi } from "../vendor/pi/node_modules/vitest/dist/index.js";
import { runCase } from "./harness.ts";
import { createObserver } from "./observer.ts";

afterEach(() => vi.restoreAllMocks());

it("pair: normal and missing arguments traverse the real loop", async () => {
	vi.spyOn(Date, "now").mockReturnValue(1000);
	for (const fixture of ["normal", "missing-value"] as const) {
		const result = await runCase(fixture, fixture);
		const isError = fixture === "missing-value";
		expect(result.executeCalls).toBe(isError ? 0 : 1);
		expect(result.sideEffects).toEqual(isError ? [] : [{ toolCallId: "tool-1", value: "hello" }]);
		expect(result.modelRequests).toBe(2);
		const starts = result.events.filter((e) => e.type === "tool_execution_start");
		const ends = result.events.filter((e) => e.type === "tool_execution_end");
		expect(starts.map((e) => e.toolCallId)).toEqual(["tool-1"]);
		expect(ends.map((e) => [e.toolCallId, e.isError])).toEqual([["tool-1", isError]]);
		const feedback = result.requests[1].filter((m) => m.role === "toolResult");
		expect(feedback).toHaveLength(1);
		expect(feedback[0]).toMatchObject({ toolCallId: "tool-1", isError });
		expect(JSON.stringify(feedback[0].content)).toContain(isError ? "Validation failed" : "echoed: hello");
		expect(result.hookObservations).toHaveLength(isError ? 0 : 1);
		expect(result.observations).toEqual([{ toolCallId: "tool-1", isError }]);
		expect(result.events.findIndex((e) => e.type === "tool_execution_start")).toBeLessThan(
			result.events.findIndex((e) => e.type === "tool_execution_end"),
		);
	}
});

// The same requirement runs red with L6_OBSERVER=before and green with after.
it("observer requirement: record a rejected call as a completed observation", async () => {
	vi.spyOn(Date, "now").mockReturnValue(1000);
	const result = await runCase(
		"missing-value",
		`observer-${process.env.L6_OBSERVER === "before" ? "before" : "after"}`,
	);
	expect(result.observations).toEqual([{ toolCallId: "tool-1", isError: true }]);
});

it("regression: observing end events preserves execution and feedback", async () => {
	vi.spyOn(Date, "now").mockReturnValue(1000);
	for (const fixture of ["normal", "missing-value"] as const) {
		const before = await runCase(fixture, `before-${fixture}`, "before");
		const after = await runCase(fixture, `after-${fixture}`, "after");
		// Only measured execution duration is nondeterministic; all semantic payloads remain compared.
		const semantic = (value: unknown) =>
			JSON.parse(JSON.stringify(value, (key, item) => (key === "durationMs" ? undefined : item)));
		for (const field of [
			"args",
			"executeCalls",
			"modelRequests",
			"sideEffects",
			"hookObservations",
			"timeline",
			"events",
			"requests",
			"messages",
		] as const) {
			expect(semantic(after[field]), field).toEqual(semantic(before[field]));
		}
		expect(after.observations).toHaveLength(1);
	}
});

it("adjacent: an empty string is present and satisfies the string schema", async () => {
	vi.spyOn(Date, "now").mockReturnValue(1000);
	const result = await runCase("empty-value", "empty-value");
	expect(result.executeCalls).toBe(1);
	expect(result.sideEffects).toEqual([{ toolCallId: "tool-1", value: "" }]);
	expect(result.observations).toEqual([{ toolCallId: "tool-1", isError: false }]);
	expect(result.requests[1].filter((m) => m.role === "toolResult")).toMatchObject([
		{ toolCallId: "tool-1", isError: false, content: [{ type: "text", text: "echoed: " }] },
	]);
});

it("observer: records by ID and ignores start events", () => {
	const observer = createObserver();
	observer.onEvent({ type: "tool_execution_start", toolCallId: "first", toolName: "echo", args: {} });
	expect(observer.records.size).toBe(0);
	for (const toolCallId of ["first", "first", "second"]) {
		observer.onEvent({
			type: "tool_execution_end",
			toolCallId,
			toolName: "echo",
			result: { content: [], details: {} },
			isError: true,
		});
	}
	expect([...observer.records.keys()]).toEqual(["first", "second"]);
});

it("variant: a tool error retains its earlier side effect and one final observation", async () => {
	vi.spyOn(Date, "now").mockReturnValue(1000);
	for (const version of ["before", "after"] as const) {
		const result = await runCase("throw-after-effect", `variant-${version}`, version);
		expect(result.executeCalls).toBe(1);
		expect(result.sideEffects).toEqual([{ toolCallId: "tool-1", value: "hello" }]);
		expect(result.modelRequests).toBe(2);
		expect(result.hookObservations).toEqual([{ toolCallId: "tool-1", isError: true }]);
		expect(result.observations).toEqual([{ toolCallId: "tool-1", isError: true }]);
		expect(result.events.filter((event) => event.type === "tool_execution_end")).toMatchObject([
			{ toolCallId: "tool-1", isError: true },
		]);
		expect(result.requests[1].filter((message) => message.role === "toolResult")).toMatchObject([
			{ toolCallId: "tool-1", isError: true, content: [{ type: "text", text: "boom" }] },
		]);
	}
});
