#!/bin/zsh
set -eu
cd -- "${0:A:h}"
export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"

if ! command -v node >/dev/null 2>&1; then
  print "请先安装 Node.js 22.16 或更新版本。"
  exit 1
fi

# In a source checkout the launcher is one directory below the server.
if [[ ! -f tools/server.mjs && -f ../tools/server.mjs ]]; then
  cd ..
fi
if [[ ! -f campus/dist/index.html ]]; then
  if [[ ! -f campus/tools/build.mjs || ! -f node_modules/esbuild/package.json ]]; then
    print "请完整解压漫游包。若从源码启动，请在 Campus-Plaza 目录先运行 npm ci。"
    exit 1
  fi
  node campus/tools/build.mjs
fi

print "请在游览期间保留此窗口，按 Control+C 停止本机服务。"
export PORT=0
exec node tools/server.mjs --campus --open
