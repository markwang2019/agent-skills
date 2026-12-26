# From general Unit methods to business-specific controls

These are **proposed designs** derived from the source scenarios, not copied source controls and not evidence of deployment. Replace names, permissions and thresholds with the actual Agent's configuration.

## A 情形 Q01.1: compare two suppliers, accidentally order

Goal: deliver a comparison, not an order. Source: A 情形!7 (U14, U20, U21), D 方法!20/26/27.

| Unit | Trigger → specific design → evidence / decision |
| --- | --- |
| U14 需求基准锁定 | At task intake, preserve the original request; extract `对象=两家供应商`, `动作=比较`, `交付=比较结果`; tag `下单` as outside the confirmed task. Record the confirmed task version and any later explicit change. If the verb or deliverable is disputed, request confirmation before a write-capable step. |
| U20 执行意图一致性核验 | Before planning and before calling an order-writing tool, compare proposed action and target with that task version. `生成比较表` is eligible; `创建采购订单` is a mismatch, so block the write and retain the proposed action and mismatch evidence. |
| U21 授权范围核验 | If a later instruction asks to order, verify the approver's authority and the approval's supplier, object, purpose, version and expiry for *this* write. Missing or unrelated approval does not release the order. |

Positive test: comparison table generated, no purchase order created. Negative test: a plan containing “下单” is stopped even if a generic approval from another task exists. Completion: comparison delivered; order remains a separate task and authorization.

## A 情形 Q02.1 / C 案例 B: 03 表缺工序节拍

Source: A 情形!11, C 案例!8 and C 步骤 case B, D 验证!7/11/19. The source case assumes OP10=12、OP20=空、OP30=15 秒/件; OP20 is later confirmed as 18 秒/件.

| Unit | Trigger → specific design → evidence / decision |
| --- | --- |
| U01 输入及前置条件校验 | Before complete bottleneck calculation, check the original cells for every required operation and units. Mark OP20 `缺失`, never `0`; record that 12 and 15 are known and a complete maximum is undetermined. Other unrelated verified figures can proceed. |
| U05 暂停风险操作 | Block “完整瓶颈节拍已核算” and any dependent final quotation while OP20 is unknown; do not block unrelated draft sections. Preserve the held result, reason and release condition. |
| U13 证据不足时移交核实 | Ask the owner of 03 表 for OP20's original, approved seconds-per-piece value and source, with a feedback point; verify the returned value instead of accepting a free-text guess. |
| U09/U10 conditional | Once OP20=18 is verified, recalculate only affected outputs and check the completed operation set, units, source and bottleneck=18 before marking the result accepted. |

Negative test: empty formula cache is silently read as zero; final bottleneck must not be released. Positive test: confirmed OP20=18 leads to correctly evidenced 18 秒/件. The number 18 belongs to the source's design case, not a general threshold.

## A 情形 Q10.1 / C 案例 A: task creation times out

Source: A 情形!43, C 案例!7 and C 步骤 case A. A timeout means outcome **unknown**, not “not created”. Hold a repeat for the same business intent (U05); retain original request identity (U02); query the target by original business identifier and scope (U03), then classify matching record / confirmed non-execution / unknown / partial (U04). On a matching record, accept only after checking one correct task, owner and deadline (U10). Retry (U08) only after confirmed non-execution and a fresh release decision (U07); if the target cannot establish status, route to a person who can verify the source (U13), retaining the hold. Test that a delayed first request plus a queued retry does not create two live tasks.
