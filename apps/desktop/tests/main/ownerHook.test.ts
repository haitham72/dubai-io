import type { ChildProcess } from "child_process";
import { describe, expect, it, vi } from "vitest";
import { OwnerHook, TokenStore, redactArgs, workerArgs } from "../../electron/main/ownerHook";
import { SYNTHETIC_HOOK_INPUT, SYNTHETIC_HOOK_TOKEN } from "./fixtures";

const TOKEN = SYNTHETIC_HOOK_TOKEN;

interface FakeStdin {
  written: string[];
  ended: boolean;
  write(chunk: string): void;
  end(): void;
}

interface FakeChild {
  killed: boolean;
  exitCode: number | null;
  stdin: FakeStdin | null;
  kill(): void;
}

function fakeStdin(): FakeStdin {
  return {
    written: [],
    ended: false,
    write(chunk: string) {
      this.written.push(chunk);
    },
    end() {
      this.ended = true;
    },
  };
}

function fakeChild(stdin: FakeStdin | null = fakeStdin()): FakeChild {
  return {
    killed: false,
    exitCode: null,
    stdin,
    kill() {
      this.killed = true;
      this.exitCode = 0;
    },
  };
}

describe("owner hook", () => {
  it("passes the bearer token via piped stdin, never argv, and never logs it", () => {
    const lines: string[] = [];
    const children: FakeChild[] = [];
    const spawnFn = vi.fn((_command: string, args: string[]) => {
      const child = fakeChild();
      children.push(child);
      expect(args).toEqual(workerArgs(args[0], SYNTHETIC_HOOK_INPUT));
      return child as unknown as ChildProcess;
    });

    const hook = new OwnerHook({ info: (line) => lines.push(line) }, spawnFn, "python", "agent_worker.py");
    const started = hook.start(SYNTHETIC_HOOK_INPUT);
    expect(started).toEqual({ running: true, model: "claude-sonnet" });
    expect(hook.status().running).toBe(true);
    expect(spawnFn).toHaveBeenCalledWith(
      "python",
      expect.arrayContaining(["--model", "claude-sonnet", "--token-stdin", "--runner", "owner-hook"]),
      expect.objectContaining({ windowsHide: true }),
    );

    // Happy path: the worker receives the token on stdin (first line, newline-terminated).
    expect(children).toHaveLength(1);
    expect(children[0].stdin?.written).toEqual([`${TOKEN}\n`]);
    expect(children[0].stdin?.ended).toBe(true);

    // The token is nowhere in argv or the logs.
    const spawnedArgs = spawnFn.mock.calls[0][1] as string[];
    expect(spawnedArgs).not.toContain("--token");
    expect(spawnedArgs).not.toContain(TOKEN);
    expect(spawnedArgs.join(" ")).not.toContain(TOKEN);
    expect(lines.join("\n")).toContain("--model claude-sonnet");
    expect(lines.join("\n")).toContain("--token-stdin");
    expect(lines.join("\n")).not.toContain(TOKEN);

    hook.stop();
    expect(children[0].killed).toBe(true);
    expect(hook.status().running).toBe(false);
    expect(lines.at(-1)).toBe("owner-hook stop");
    expect(lines.join("\n")).not.toContain(TOKEN);
  });

  it("failure path: argv carries no secret even when the token looks like a flag value", () => {
    const tricky = "--token";
    const args = workerArgs("agent_worker.py", { ...SYNTHETIC_HOOK_INPUT, token: `prefix-${tricky}-suffix` });
    expect(args).not.toContain("--token");
    expect(args).toContain("--token-stdin");
    expect(args.join("\n")).not.toContain(`prefix-${tricky}-suffix`);
  });

  it("failure path: logs stay redacted (legacy --token argv still redacts)", () => {
    expect(redactArgs(["python", "--token", TOKEN])).toEqual(["python", "--token", "[redacted]"]);
    expect(redactArgs(["python", "--token-stdin", "--model", "m"]).join(" ")).not.toContain(TOKEN);
    // A legacy argv pair that already leaked into a log line redacts the secret, not the flag.
    const redacted = redactArgs(["python", "agent_worker.py", "--token", TOKEN, "--runner", "owner-hook"]);
    expect(redacted.join(" ")).toContain("[redacted]");
    expect(redacted.join(" ")).not.toContain(TOKEN);
  });

  it("failure path: a worker without piped stdin is killed and start throws without running", () => {
    const lines: string[] = [];
    const child = fakeChild(null);
    const spawnFn = vi.fn(() => child as unknown as ChildProcess);
    const hook = new OwnerHook({ info: (line) => lines.push(line) }, spawnFn, "python", "agent_worker.py");
    expect(() => hook.start(SYNTHETIC_HOOK_INPUT)).toThrow(/stdin is unavailable/);
    expect(child.killed).toBe(true);
    expect(hook.status().running).toBe(false);
    expect(lines.join("\n")).not.toContain(TOKEN);
  });

  it("failure path: blank token, blank model and non-http url are rejected before spawn", () => {
    expect(() => workerArgs("agent_worker.py", { ...SYNTHETIC_HOOK_INPUT, token: "  " })).toThrow(/token is required/);
    expect(() => workerArgs("agent_worker.py", { ...SYNTHETIC_HOOK_INPUT, model: " " })).toThrow(/model is required/);
    expect(() => workerArgs("agent_worker.py", { ...SYNTHETIC_HOOK_INPUT, url: "gopher://x" })).toThrow(/url must be http/);
  });

  it("stores a token as ciphertext and reports only a mask", () => {
    const lines: string[] = [];
    const vault = {
      isEncryptionAvailable: () => true,
      encryptString: (value: string) => Buffer.from(`enc:${value}`),
      decryptString: (value: Buffer) => value.toString("utf8").replace(/^enc:/, ""),
    };
    const store = new TokenStore(vault, { info: (line) => lines.push(line) });
    store.save(TOKEN);
    expect(store.status()).toEqual({ stored: true, masked: "••••••••", encryptionAvailable: true });
    expect(lines.join("\n")).not.toContain(TOKEN);
    let seen = "";
    store.withToken((token) => {
      seen = token;
    });
    expect(seen).toBe(TOKEN);
    expect(JSON.stringify(store.status())).not.toContain(TOKEN);
  });
});
