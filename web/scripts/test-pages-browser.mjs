import { spawn } from "node:child_process";
import { once } from "node:events";
import { setTimeout } from "node:timers/promises";
import assert from "node:assert/strict";
import { pagesBase } from "./pages-base.mjs";

const port = "4176";
const server = spawn(
  process.execPath,
  [
    "node_modules/vite/bin/vite.js",
    "preview",
    "--mode",
    "pages",
    "--host",
    "127.0.0.1",
    "--port",
    port,
    "--strictPort",
  ],
  { stdio: "inherit" },
);
const stopped = once(server, "exit");
try {
  for (let attempt = 0; ; attempt++) {
    assert.equal(server.exitCode, null, "Preview server stopped");
    const response = await fetch("http://127.0.0.1:" + port + pagesBase).catch(
      () => null,
    );
    if (response?.ok && (await response.text()).includes(pagesBase + "assets/"))
      break;
    assert(attempt < 40, "Pages preview failed to start");
    await setTimeout(250);
  }
  const checks = spawn(process.execPath, ["tests/browser.mjs"], {
    stdio: "inherit",
    env: { ...process.env, MERIDIAN_TEST_PORT: port, MERIDIAN_PAGES_TEST: "1" },
  });
  const [code] = await once(checks, "exit");
  assert.equal(code, 0, "Browser checks failed");
} finally {
  if (server.exitCode === null) server.kill();
  await stopped;
}
