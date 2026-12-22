#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export GIT_TERMINAL_PROMPT=0
remote=https://github.com/pliu2021/learn-french-with-agent.git
[[ "$(git remote get-url --push origin)" == "$remote" && "$(git branch --show-current)" == main ]] || { echo "仓库或分支不匹配"; exit 1; }
paths=(进度.md 复习.md lessons voices/fr/rotation.json)
git add -A -- "${paths[@]}"
if ! git diff --cached --quiet -- "${paths[@]}"; then
  if git grep --cached -IlE '(mstrl_|gh[pousr]_|hf_|sk-)[A-Za-z0-9_-]{20,}' -- "${paths[@]}"; then
    echo "发现疑似密钥，暂停同步"; exit 1
  fi
  git commit --only -m "French practice $(date '+%Y-%m-%d %H:%M')" -- "${paths[@]}"
fi
git push origin HEAD:refs/heads/main
[[ "$(git rev-parse HEAD)" == "$(git ls-remote origin refs/heads/main | cut -f1)" ]]
echo "已同步 $(git rev-parse --short HEAD)"
