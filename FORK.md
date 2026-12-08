# FORK.md — 如何 fork 出你自己的账本

目的：让你能证明"这套东西不是他的，是协议本身的"。

```bash
# 1. 取协议（不含账本）
git clone <protocol-repo-url> my-ledger-protocol
cd my-ledger-protocol

# 2. 建你自己的账本仓库
git init ../my-ledger && cd ../my-ledger
mkdir -p entries errata artifacts

# 3. 写第一条（抄 schema v0，先填全字段再填内容）
cp ../my-ledger-protocol/schema/entry.v0.yaml entries/L-0001.yaml
$EDITOR entries/L-0001.yaml

# 4. 校验
python3 ../my-ledger-protocol/runner/validate.py entries/L-0001.yaml

# 5. 打外部时间戳（可选但推荐）
ots stamp entries/L-0001.yaml

# 6. 发布（人签 commit）
git add -A && git commit -S -m "L-0001: first entry"
```

三条说明：

1. 你不必认同本项目：协议可改，改了就发你自己的版本号，说明改了什么。
2. 账本之间可以互相引用：不同实现给出不同判级时，引用对方的物料与结论，公开分歧即可——分歧本身是账本生态健康的证据。
3. 本项目不会因为你 fork 而反对：如果维护者开始阻止复制，即证明它已不配当基础设施，应当被抛弃。
