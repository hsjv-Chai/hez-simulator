#!/bin/zsh
set -eu
cd -- "${0:A:h}"
export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"

if ! command -v node >/dev/null 2>&1; then
  print "请先安装 Node.js 22.16 或更新版本。"
  exit 1
fi
if [[ ! -f dist/index.html ]]; then
  if [[ ! -f node_modules/esbuild/package.json ]]; then
    print "从源码初次启动，请先在 Campus-Plaza 目录中运行 npm ci。"
    exit 1
  fi
  node tools/build.mjs
fi

print "请在游览期间保留此窗口，按 Control+C 停止本机服务。"
export PORT=0
exec node tools/server.mjs --open
