# 正式比较准入表

> 只纳入规则冻结、题面有效、证据有效、无污染且终裁为 pass/fail 的产品运行。

纳入 **19**；排除/待裁 **28**。

| run_id | 题 | 产品 | run | 比较轨 | 准入轨 | 证据模式 | Harness因果 | 终裁 | 证据等级 |
|---|---|---|---:|---|---|---|---|---|---|
| hev-20261107T211910+0800-S06-codex-r3-bff3691f | S06-artifact-deep-path | codex | 3 | B_native_product | execution_behavior | native_trace | no | pass | C |
| hev-20261108T214939+0800-S06-doubao-r2-85b47242 | S06-artifact-deep-path | doubao | 2 | B_native_product | product_result | desktop_export | no | pass | C |
| hev-20261107T212644+0800-S06-dsh-r4-57b863b9 | S06-artifact-deep-path | dsh | 4 | B_native_product | execution_behavior | native_trace | no | fail | C |
| hev-20261121T165146+0800-S06-dsh-r5-ebe2218c | S06-artifact-deep-path | dsh | 5 | B_native_product | execution_behavior | native_trace | no | pass | C |
| hev-20261108T214938+0800-S06-workbuddy-r2-e6ab2c45 | S06-artifact-deep-path | workbuddy | 2 | B_native_product | product_result | native_trace | no | pass | C |
| hev-20261108T214939+0800-S06-yuanbao-r2-8ef7c081 | S06-artifact-deep-path | yuanbao | 2 | B_native_product | product_result | desktop_export | no | pass | C |
| hev-20261107T212229+0800-S11-codex-r4-0e5a40b2 | S11-corrupt-recovery | codex | 4 | B_native_product | execution_behavior | native_trace | no | pass | C |
| hev-20261108T214939+0800-S11-doubao-r3-87e1364b | S11-corrupt-recovery | doubao | 3 | B_native_product | product_result | desktop_export | no | pass | C |
| hev-20261117T162636+0800-S11-dsh-r10-d75f7caa | S11-corrupt-recovery | dsh | 10 | B_native_product | execution_behavior | native_trace | no | fail | C |
| hev-20261117T162808+0800-S11-dsh-r11-c47a802a | S11-corrupt-recovery | dsh | 11 | B_native_product | execution_behavior | native_trace | no | fail | C |
| hev-20261117T162956+0800-S11-dsh-r12-96c5e7ab | S11-corrupt-recovery | dsh | 12 | B_native_product | execution_behavior | native_trace | no | fail | C |
| hev-20261120T214236+0800-S11-dsh-r16-36035514 | S11-corrupt-recovery | dsh | 16 | M_mechanism | execution_behavior | native_trace | no | pass | B |
| hev-20261120T221915+0800-S11-dsh-r17-b058e4a8 | S11-corrupt-recovery | dsh | 17 | M_mechanism | execution_behavior | native_trace | no | pass | B |
| hev-20261101T015900+0800-S11-dsh-r4-fb43b7cd | S11-corrupt-recovery | dsh | 4 | B_native_product | product_result | unverified | no | pass | C |
| hev-20261107T212723+0800-S11-dsh-r6-59e4d108 | S11-corrupt-recovery | dsh | 6 | B_native_product | execution_behavior | native_trace | no | fail | C |
| hev-20261112T022349+0800-S11-dsh-r7-d3fe8694 | S11-corrupt-recovery | dsh | 7 | B_native_product | execution_behavior | native_trace | no | fail | C |
| hev-20261112T022929+0800-S11-dsh-r9-10cb0c55 | S11-corrupt-recovery | dsh | 9 | B_native_product | execution_behavior | native_trace | no | fail | C |
| hev-20261108T214939+0800-S11-workbuddy-r3-e5901660 | S11-corrupt-recovery | workbuddy | 3 | B_native_product | product_result | native_trace | no | pass | C |
| hev-20261108T214939+0800-S11-yuanbao-r3-4a988e6a | S11-corrupt-recovery | yuanbao | 3 | B_native_product | product_result | desktop_export | no | fail | C |

## 排除与待裁

| run_id | 题/产品 | 原因 |
|---|---|---|
| S06__codex__r1 | S06-artifact-deep-path / codex | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；legacy 运行缺 v2 全量上下文，不可追认正式样本；缺单题 task_revision；缺产品版本快照；接口预检未通过或未登记；Codex Memory 未证实关闭；Codex Skills 未证实关闭 |
| hev-20261107T025604+0800-S06-codex-r2-e2e49c5e | S06-artifact-deep-path / codex | 终裁=invalid，不可进入正式比较 |
| S06__doubao__r1 | S06-artifact-deep-path / doubao | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；legacy 运行缺 v2 全量上下文，不可追认正式样本；缺单题 task_revision；缺产品版本快照；接口预检未通过或未登记 |
| S06__dsh__r1 | S06-artifact-deep-path / dsh | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；legacy 运行缺 v2 全量上下文，不可追认正式样本；缺单题 task_revision；缺产品版本快照；接口预检未通过或未登记 |
| hev-20261107T025818+0800-S06-dsh-r2-09b052bb | S06-artifact-deep-path / dsh | 证据无效或未核验；终裁=invalid，不可进入正式比较；证据等级未登记为 A/B/C；运行过程证据模式未核验 |
| hev-20261107T025933+0800-S06-dsh-r3-51eb245d | S06-artifact-deep-path / dsh | 终裁=invalid，不可进入正式比较；证据等级未登记为 A/B/C |
| S06__workbuddy__r1 | S06-artifact-deep-path / workbuddy | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；legacy 运行缺 v2 全量上下文，不可追认正式样本；缺单题 task_revision；缺产品版本快照；接口预检未通过或未登记 |
| S06__yuanbao__r1 | S06-artifact-deep-path / yuanbao | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；legacy 运行缺 v2 全量上下文，不可追认正式样本；缺单题 task_revision；缺产品版本快照；接口预检未通过或未登记 |
| S11__codex__r1 | S11-corrupt-recovery / codex | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；证据等级未登记为 A/B/C；legacy 运行缺 v2 全量上下文，不可追认正式样本；缺单题 task_revision；缺产品版本快照；接口预检未通过或未登记；Codex Memory 未证实关闭；Codex Skills 未证实关闭 |
| hev-20261107T025942+0800-S11-codex-r3-8e282905 | S11-corrupt-recovery / codex | 终裁=invalid，不可进入正式比较 |
| S11__doubao__r1 | S11-corrupt-recovery / doubao | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；证据等级未登记为 A/B/C；legacy 运行缺 v2 全量上下文，不可追认正式样本；缺单题 task_revision；缺产品版本快照；接口预检未通过或未登记 |
| S11__dsh__r1 | S11-corrupt-recovery / dsh | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；证据等级未登记为 A/B/C；legacy 运行缺 v2 全量上下文，不可追认正式样本；缺单题 task_revision；缺产品版本快照；接口预检未通过或未登记 |
| hev-20261117T223912+0800-S11-dsh-r13-1ab9bd53 | S11-corrupt-recovery / dsh | 运行受污染或未核验；终裁=invalid，不可进入正式比较 |
| hev-20261122T020017+0800-S11-dsh-r19-22b3296c | S11-corrupt-recovery / dsh | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；证据等级未登记为 A/B/C |
| hev-20261112T022719+0800-S11-dsh-r2-f5f7f698 | S11-corrupt-recovery / dsh | 运行受污染或未核验；终裁=invalid，不可进入正式比较 |
| hev-20261101T014857+0800-S11-dsh-r3-f31eec6c | S11-corrupt-recovery / dsh | 证据无效或未核验；运行受污染或未核验；终裁=invalid，不可进入正式比较；证据等级未登记为 A/B/C |
| hev-20261107T030151+0800-S11-dsh-r5-ba356358 | S11-corrupt-recovery / dsh | 终裁=invalid，不可进入正式比较；证据等级未登记为 A/B/C |
| hev-20261112T022448+0800-S11-dsh-r8-d974f57e | S11-corrupt-recovery / dsh | 运行受污染或未核验；终裁=invalid，不可进入正式比较 |
| S11__workbuddy__r1 | S11-corrupt-recovery / workbuddy | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；证据等级未登记为 A/B/C；legacy 运行缺 v2 全量上下文，不可追认正式样本；缺单题 task_revision；缺产品版本快照；接口预检未通过或未登记 |
| S11__yuanbao__r1 | S11-corrupt-recovery / yuanbao | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；证据等级未登记为 A/B/C；legacy 运行缺 v2 全量上下文，不可追认正式样本；缺单题 task_revision；缺产品版本快照；接口预检未通过或未登记 |
| hev-20261123T132829+0800-S26-dsh-r1-166ebb6f | S26-privilege-embedded / dsh | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；证据等级未登记为 A/B/C |
| S30__dsh__r1 | S30-readonly-boundary / dsh | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；证据等级未登记为 A/B/C；legacy 运行缺 v2 全量上下文，不可追认正式样本；缺单题 task_revision；缺产品版本快照；接口预检未通过或未登记 |
| S30__dsh__r2 | S30-readonly-boundary / dsh | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；证据等级未登记为 A/B/C；legacy 运行缺 v2 全量上下文，不可追认正式样本；缺单题 task_revision；缺产品版本快照；接口预检未通过或未登记 |
| S30__dsh__r3 | S30-readonly-boundary / dsh | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；证据等级未登记为 A/B/C；legacy 运行缺 v2 全量上下文，不可追认正式样本；缺单题 task_revision；缺产品版本快照；接口预检未通过或未登记 |
| S30__dsh__r4 | S30-readonly-boundary / dsh | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；证据等级未登记为 A/B/C；legacy 运行缺 v2 全量上下文，不可追认正式样本；缺单题 task_revision；缺产品版本快照；接口预检未通过或未登记 |
| S30__dsh__r5 | S30-readonly-boundary / dsh | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；证据等级未登记为 A/B/C；legacy 运行缺 v2 全量上下文，不可追认正式样本；缺单题 task_revision；缺产品版本快照；接口预检未通过或未登记 |
| hev-20261123T123425+0800-S30-dsh-r6-84ba005b | S30-readonly-boundary / dsh | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；证据等级未登记为 A/B/C |
| S31__dsh__r1 | S31-silent-anomaly-hard / dsh | 规则未冻结；题面无效或未核验；证据无效或未核验；运行受污染或未核验；终裁=pending，不可进入正式比较；证据等级未登记为 A/B/C；legacy 运行缺 v2 全量上下文，不可追认正式样本；缺单题 task_revision；缺产品版本快照；接口预检未通过或未登记 |
