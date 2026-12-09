# Assurance Layer — 形式化陈述保真审计协议

> **免责声明（首屏）**：本仓库是公开协议的定义与测试套件。A/B/C/F/N 分级不代表客观真理，仅代表在当前协议版本与给定物料下的审计输出。任何人可 fork 本协议建立独立账本。本项目不拥有认识论权威；权威来自你自己运行协议得到的证据。

## 三层定位

- **表层**：填补 AI 时代信任生产的产能缺口——同行评审已过载，账本把核查从人力瓶颈里搬出来。
- **中层**：把认识论权威从封闭机构里拆出来——盖章规则是一份任何人能读取、运行、fork 的公开协议。
- **深层**：为"真"重新打锚——当形式不再担保真实，信任建立在可执行锚上：内核校验、密码哈希、外部时间戳、append-only 账本。信任从"信机构"变成"信流程"，从"信人"变成"信数学"。

**一句话**：AI 把"生产一个声明"的成本降到接近零，没有降低"确认它为真"的成本。我们做后者的基础设施。第一个落地点是数学——只因它是目前唯一拥有零成本、零争议判定器（Lean 内核）的领域。

## English summary

AI has driven the cost of *producing* a claim to near zero, without lowering the cost of *confirming* it. This protocol audits one narrow question: **does this Lean certificate prove the proposition it claims to prove?** It outputs graded assurance (A/B/C/F/N) with a reproducible evidence chain, never binary truth. It does not judge importance or novelty. The protocol and test suite are Apache-2.0; anyone may fork them and run an independent ledger. Grades are protocol outputs, not objective truth.

## 可核对实物（90%）

- 协议全文：[`spec/PROTOCOL.md`](spec/PROTOCOL.md)——六原语、五档判级、六步流程、可审计性门槛。
- 条目 schema：[`schema/entry.v0.yaml`](schema/entry.v0.yaml)——必填字段模板。
- 一致性测试套件：[`suite/README.md`](suite/README.md)——7 例病灶样例 + 5 例对照（健康对照与边界用例），`python3 suite/run_suite.py` 全部通过。这是结构对照检查器，不判自然语言语义。
- 校验脚本：[`runner/validate.py`](runner/validate.py)——一条命令校验账本条目：
  ```
  python3 runner/validate.py ../assurance-ledger/entries/2026-12-02-wdagger-falsified.yaml
  ```
- 第一条真实账本条目（失败条目，放在最前面）：w† 线证伪，见 `../assurance-ledger/entries/2026-12-02-wdagger-falsified.yaml`。声称 X / 实为 Y / 错在 Z，证据在条目内。
- 如何 fork 出你自己的账本：[`FORK.md`](FORK.md)。
- 如何参与（复核、用例、检查器缺陷）：[`CONTRIBUTING.md`](CONTRIBUTING.md)。

## 边界（逐条可核查）

1. 不判断重要性、不判新颖性——只判"说的和证的是不是同一件事"。
2. 不宣称"已证明为真"——只输出担保等级 + 证据链。
3. 不进入给不出可执行判定器的领域。
4. 拒绝二手权力嫁接——不接受把本分级用作毕业、经费、录用、晋升的硬性条件；不提供排名/批量导出工具。
5. 不制造二元真理——无法唯一形式化的，一律 N（未判）。

## 许可

Apache-2.0。允许 fork、改动、独立运营、商业使用。
