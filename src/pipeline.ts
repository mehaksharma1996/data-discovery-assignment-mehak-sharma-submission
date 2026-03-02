import { spawn } from "node:child_process";

function parseArgs(argv: string[]) {
  const args: any = {};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--input") args.input = argv[++i];
    else if (a === "--out") args.out = argv[++i];
    else if (a === "--concurrency") args.concurrency = argv[++i];
    else if (a === "--delayMs") args.delayMs = argv[++i];
  }
  if (!args.input || !args.out) {
    throw new Error("Usage: npm run pipeline -- --input data\\companies.csv --out out [--concurrency 2] [--delayMs 750]");
  }
  args.concurrency = args.concurrency ?? "2";
  args.delayMs = args.delayMs ?? "750";
  return args as { input: string; out: string; concurrency: string; delayMs: string };
}

async function main() {
  const { input, out, concurrency, delayMs } = parseArgs(process.argv.slice(2));

  const pyCmd = process.platform === "win32" ? "python" : "python3";
  const proc = spawn(pyCmd, ["python/pipeline.py", "--input", input, "--out", out, "--concurrency", concurrency, "--delayMs", delayMs], {
    stdio: "inherit"
  });

  const code: number = await new Promise((resolve) => proc.on("close", resolve));
  process.exit(code);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});