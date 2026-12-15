import type { ViteUserConfig } from "../vendor/pi/node_modules/vitest/dist/config.js";
import agentConfig from "../vendor/pi/packages/agent/vitest.config.ts";

// Reuse upstream source aliases; only this study's tests are selected.
const config: ViteUserConfig = {
	...agentConfig,
	test: {
		...agentConfig.test,
		include: ["tests/observation.test.ts"],
		reporters: ["verbose"],
	},
};

export default config;
