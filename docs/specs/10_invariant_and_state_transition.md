# Bảng Invariant & State Transition — Mastery Gate, Monthly Quota, Payment Webhook

Tài liệu này định nghĩa các **invariant** (bất biến luôn đúng) và **state transition** (chuyển trạng thái) cho ba vùng kiểm soát cốt lõi của Easy Viet:

1. **Mastery Gate** — mở khóa node con.
2. **Monthly Node Quota** — giới hạn số node mới mỗi tháng (gói hạn mức).
3. **Payment Webhook (Creem)** — xác thực, idempotency, cập nhật entitlement atomic.

Nguồn tham chiếu: `01_system_architecture_and_tech_spec.md`, `02_database_schema.txt`, `03_node_graph_and_slide_schema.txt`, `content/sources/07_Master_Curriculum_Nodes_A1_to_C2.csv`.

---

## 1. Mastery Gate

### 1.1. Bất biến (Invariant)

| Mã | Invariant | Mô tả |
|----|-----------|-------|
| MG-01 | `MapNode.passThresholdPct ∈ [70, 80]` | Ngưỡng mastery chỉ được cấu hình từ 70 đến 80, mặc định 75. |
| MG-02 | `MapNode.passThresholdPct` là **single source of truth** | `VectorHotspot` KHÔNG được tự định nghĩa `requiredParentPassPct` khác với `passThresholdPct` của node cha. |
| MG-03 | `UserNodeProgress.bestScorePct = actualScore / MapNode.maxScore × 100` | `maxScore` = `SUM(slide.maxPoints)` của tất cả slide trong node (không tự ý thay đổi). |
| MG-04 | `UserNodeProgress.isPassed` là cached snapshot của `bestScorePct >= passThresholdPct` | Phải được recompute ngay khi `passThresholdPct` thay đổi hoặc khi `bestScorePct` cập nhật. |
| MG-05 | `UserNodeProgress.isPassed === true` ⇒ `bestScorePct >= node.passThresholdPct` | Không bao giờ cho `isPassed = true` khi điểm chưa đạt ngưỡng. |
| MG-06 | Mỗi `(userId, nodeId)` chỉ có duy nhất 1 bản ghi `UserNodeProgress` | Đảm bảo bởi `@@unique([userId, nodeId])` trong Prisma. |
| MG-07 | Chỉ được mở khóa `childNodes` khi `isPassed === true` của node cha | Không cho nhảy cóc bypass mastery gate. |

### 1.2. State Transition — UserNodeProgress (Mastery Gate)

```
                          +---------------------+
                          |   NEW (unlocked)    |
                          | attempts = 0        |
                          | bestScorePct = 0    |
                          | isPassed = false    |
                          +---------------------+
                                   |
                                   v (user làm bài, chấm điểm xong)
                          +---------------------+
                          |   IN_PROGRESS       |
                          | attempts += 1       |
                          | bestScorePct = max  |
                          |                     |
                          +---------------------+
                                   |
                                   v (bestScorePct >= passThresholdPct)
                          +---------------------+
                          |   PASSED            |
                          | isPassed = true     |
                          | completedAt = now   |
                          +---------------------+
                                   |
                                   v (passThresholdPct thay đổi sau này)
                          +---------------------+
                          |   REEVALUATE        |
                          | recompute isPassed  |
                          | từ bestScorePct mới |
                          +---------------------+
                                   |
                                   v (vẫn đạt ngưỡng)
                          +---------------------+
                          |   PASSED (giữ nguyên)|
                          +---------------------+
                                   |
                                   v (không còn đạt ngưỡng)
                          +---------------------+
                          |   FAILED_REEVAL     |
                          | isPassed = false    |
                          +---------------------+
```

| Trạng thái | Điều kiện vào | Hành động | Điều kiện ra |
|----------|---------------|-----------|--------------|
| **NEW** | Tạo bản ghi sau khi unlock gate thành công | `attempts = 0`, `bestScorePct = 0`, `isPassed = false`, `unlockedAt = now()` | User nộp bài đầu tiên → `IN_PROGRESS` |
| **IN_PROGRESS** | Sau mỗi lần làm bài | `attempts += 1`; `bestScorePct = max(bestScorePct, actualPct)` | `bestScorePct >= passThresholdPct` → `PASSED` |
| **PASSED** | `bestScorePct >= passThresholdPct` | `isPassed = true`; `completedAt = now()` | `passThresholdPct` tăng lên vượt `bestScorePct` → `REEVALUATE` |
| **REEVALUATE** | `passThresholdPct` thay đổi | Tính lại `isPassed = (bestScorePct >= passThresholdPct)` | Vẫn đạt → `PASSED`; Không đạt → `FAILED_REEVAL` |
| **FAILED_REEVAL** | Sau reevaluate không đạt | `isPassed = false` | User làm bài lại đạt ngưỡng → `PASSED` |

### 1.3. Unlock Gate Algorithm (luồng gọi)

```
UnlockNode(user, node N):
  1. Mastery Gate:
     N.parent.isPassed == true  (bestScorePct >= N.parent.passThresholdPct)
     Nếu không → chặn, hiển thị % hiện tại, yêu cầu hoàn thành node cha.

  2. Entitlement:
     N.accessTier == 'FREE'
     OR user có ArcPurchase cho arc của N
     OR user có SubscriptionEntitlement.status == ACTIVE

  3. Monthly Quota (nếu gói hạn mức và N chưa từng mở):
     Chạy trong cùng transaction atomic (xem mục 2).

  4. Tạo UserNodeProgress (NEW), tăng nodesUnlockedThisCycle + 1 (nếu có quota).
```

---

## 2. Monthly Node Quota (legacy Creem contract)

### 2.1. Bất biến (Invariant)

| Mã | Invariant | Mô tả |
|----|-----------|-------|
| MQ-01 | `nodesUnlockedThisCycle <= monthlyNodeQuota` (hoặc `monthlyNodeQuota == -1` cho unlimited) | Không bao giờ vượt hạn mức tháng. |
| MQ-02 | Kiểm tra quota, tạo progress, tăng counter thực hiện trong **cùng transaction atomic** | Chống race condition: hai request đồng thời không cùng vượt qua. |
| MQ-03 | Một node chỉ tiêu thụ quota **một lần** | `UserNodeProgress` đã tồn tại cho `(userId, nodeId)` → không tăng counter nữa. |
| MQ-04 | Request retry không tiêu thụ thêm quota | Dùng idempotency key (nodeId + userId + cycle) hoặc kiểm tra tồn tại trước khi tăng. |
| MQ-05 | Transaction thất bại không làm thay đổi counter | Rollback toàn bộ nếu bất kỳ bước nào trong transaction lỗi. |
| MQ-06 | Arc Purchase **không** tiêu thụ subscription quota | Mua đứt tuyến không ảnh hưởng `nodesUnlockedThisCycle`. |
| MQ-07 | `nodesUnlockedThisCycle = 0` khi bắt đầu chu kỳ subscription mới | Reset chỉ khi `currentPeriodStart`/`currentPeriodEnd` thay đổi qua webhook `subscription.paid` đã xác thực. |

### 2.2. State Transition — SubscriptionEntitlement (Quota Cycle)

```
                          +-----------------------+
                          |   ACTIVE (Cycle N)    |
                          | nodesUnlocked = k     |
                          | currentPeriod = [S,E] |
                          +-----------------------+
                                   |
                                   v (user mở node mới, trong hạn mức)
                          +-----------------------+
                          |   ACTIVE (Cycle N)    |
                          | nodesUnlocked = k + 1 |
                          +-----------------------+
                                   |
                                   v (webhook subscription.paid, cycle mới)
                          +-----------------------+
                          |   ACTIVE (Cycle N+1)  |
                          | nodesUnlocked = 0     |
                          | currentPeriod = [S',E']|
                          +-----------------------+
                                   |
                                   v (subscription hết hạn / hủy)
                          +-----------------------+
                          |   PAST_DUE / CANCELED / EXPIRED |
                          +-----------------------+
```

| Sự kiện | Điều kiện trước | Hành động atomic | Trạng thái sau |
|---------|-----------------|------------------|----------------|
| **Mở node** | `nodesUnlockedThisCycle < monthlyNodeQuota` (hoặc unlimited) | Tạo `UserNodeProgress`; `nodesUnlockedThisCycle += 1` | `nodesUnlockedThisCycle` tăng 1 |
| **Mở node (retry)** | `UserNodeProgress` đã tồn tại cho node này | Không tăng counter | Không đổi |
| **Mở node (vượt quota)** | `nodesUnlockedThisCycle >= monthlyNodeQuota` | Từ chối, không tạo progress | Lỗi quota |
| **Webhook subscription.paid** | `evt_id` chưa xử lý; signature hợp lệ | Ghi `PaymentEvent`; reset `nodesUnlockedThisCycle = 0`; cập nhật `currentPeriodStart/End` | Cycle mới |
| **Webhook retry** | `evt_id` đã xử lý | Bỏ qua, không reset lại | Không đổi |
| **Subscription hết hạn/hủy** | `status` sang PAST_DUE/CANCELED/EXPIRED | Không reset counter (giữ lịch sử) | Trạng thái mới |

---

## 3. Payment Webhook (Creem)

### 3.1. Bất biến (Invariant)

| Mã | Invariant | Mô tả |
|----|-----------|-------|
| PW-01 | Xác thực `creem-signature` (HMAC-SHA256 trên raw body) **trước** xử lý nghiệp vụ | Từ chối request chưa verify signature. |
| PW-02 | `evt_id` chống xử lý trùng đồng thời | Mỗi sự kiện chỉ xử lý một lần; `PaymentEvent.id = evt_id` là unique. |
| PW-03 | Ghi `PaymentEvent` và mọi cập nhật entitlement/quota hợp lệ trong **cùng transaction atomic** | Không cập nhật một phần khi transaction lỗi; sự kiện trùng hoặc cũ không được cấp lại quyền. |
| PW-04 | Sự kiện cũ không được ghi đè trạng thái mới hơn | So sánh kỳ hiệu lực/phiên bản đã xác minh từ nhà cung cấp với trạng thái hiện hành; `processedAt` chỉ là thời điểm hệ thống xử lý, không dùng làm thứ tự sự kiện. |
| PW-05 | Webhook retry không được reset quota nhiều lần | Dùng idempotency theo `evt_id`; chỉ reset `nodesUnlockedThisCycle` khi xác nhận cycle mới thực sự thay đổi. |
| PW-06 | Không bao giờ tin trạng thái subscription từ client | Chỉ tin webhook từ Creem đã verify signature. |

### 3.2. State Transition — PaymentEvent Processing

`PROCESS`, cycle check and conditional quota reset below all occur before the same transaction commits.

```
                          +---------------------+
                          |   RECEIVED          |
                          | Raw body + signature|
                          +---------------------+
                                   |
                                   v (verify HMAC-SHA256)
                          +---------------------+
                          |   VERIFIED          |
                          | Signature hợp lệ    |
                          +---------------------+
                                   |
                                   v (check idempotency evt_id)
                          +---------------------+
                          |   DUPLICATE?        |
                          | evt_id đã xử lý?    |
                          +---------------------+
                         /                    \
                        Yes                  No
                        |                    |
                        v                    v
                  +-------------+      +---------------------+
                  |   SKIP      |      |   PROCESS (atomic)  |
                  |   (không    |      | Kiểm kỳ hiệu lực;   |
                  |    làm gì)  |      | ghi PaymentEvent +  |
                  +-------------+      | cập nhật entitlement|
                                       | và reset quota nếu  |
                                       | có kỳ mới; commit   |
                                       +---------------------+
```

| Bước | Đầu vào | Điều kiện | Hành động | Đầu ra |
|------|---------|-----------|-----------|--------|
| **1. Verify** | Webhook request + `creem-signature` | HMAC-SHA256 hợp lệ | Tiếp tục | `VERIFIED` |
| | | Sai signature | Từ chối (401) | Lỗi |
| **2. Idempotency** | `evt_id` | Đã tồn tại trong `PaymentEvent` | Bỏ qua | `DUPLICATE` → SKIP |
| | | Chưa tồn tại | Tiếp tục | `PROCESS` |
| **3. Atomic TX** | Payload sự kiện | Transaction mở | Kiểm tra kỳ hiệu lực, ghi `PaymentEvent(id=evt_id, …)`, cập nhật entitlement và reset quota nếu có kỳ mới trong cùng TX | Thành công hoặc rollback |
| **4. Cycle check** | `subscription.paid` | Kỳ mới được xác minh và `currentPeriodStart/End` thay đổi trong TX | `nodesUnlockedThisCycle = 0` trong cùng TX | Cycle mới |
| | | Cycle không đổi | Không reset | Không đổi |

---

## 4. Tổng hợp: Luồng gọi khi người dùng mở 1 Node

```
UnlockNode(user, node N):
  Tx Begin (atomic)

  1. Mastery Gate:
     assert N.parent.isPassed == true
     (bestScorePct >= N.parent.passThresholdPct)

  2. Entitlement:
     assert N.accessTier == 'FREE'
        OR ArcPurchase(user, arc(N)) exists
        OR SubscriptionEntitlement(user).status == ACTIVE

  3. Monthly Quota (nếu gói hạn mức và UserNodeProgress chưa tồn tại):
     assert SubscriptionEntitlement.nodesUnlockedThisCycle < monthlyNodeQuota
     Create UserNodeProgress (user, N, NEW)
     SubscriptionEntitlement.nodesUnlockedThisCycle += 1

  Tx Commit

  Trả về kết quả mở khóa
```

Nếu bất kỳ bước nào trong transaction thất bại → rollback toàn bộ, không ảnh hưởng trạng thái trước đó.

---

## 5. Danh sách kiểm tra trước khi triển khai (Implementation Checklist)

- [ ] `MapNode.passThresholdPct` có constraint DB kiểm tra `>= 70 AND <= 80`.
- [ ] `VectorHotspot` loại bỏ trường `requiredParentPassPct` (hoặc đánh dấu deprecated, không dùng).
- [ ] `UserNodeProgress.isPassed` được recompute trong trigger/ứng dụng khi `passThresholdPct` thay đổi.
- [ ] Unlock gate chạy trong `prisma.$transaction()` bao gồm: kiểm tra quota + tạo progress + tăng counter.
- [ ] Webhook handler verify HMAC-SHA256 trước khi parse business logic.
- [ ] `PaymentEvent.id = evt_id` có `@unique` để chống xử lý trùng.
- [ ] Webhook retry nhận diện được `evt_id` đã xử lý và bỏ qua.
- [ ] Arc Purchase path không gọi logic tăng `nodesUnlockedThisCycle`.
- [ ] `releasePhase` trên `MapNode` đồng bộ với cột `release_phase` trong `content/sources/07_Master_Curriculum_Nodes_A1_to_C2.csv`.

---

*Tài liệu này được sinh từ báo cáo audit GitHub (F-01 → F-10) và đồng bộ với các tệp đặc tả tại `docs/specs/`. Nếu bản mã nguồn triển khai thay đổi, cần cập nhật lại bảng invariant này để giữ tính nhất quán.*

## Cross-platform documentation draft — audited for merge; implementation gates open

Target multi-provider invariants (I1–I6, L1–L3): sections 2–3 and the existing Creem diagrams describe the legacy web adapter, not all providers. Verify provider events before business effects; unique (provider,eventId), atomic event + entitlement + conditional quota update, reject stale events by verified provider period/version rather than local processing time. Backend selects one effective subscription: retain current while valid, otherwise highest-benefit active plan with stable ID tie-break; no quota stacking. Provider switch alone never resets consumption; reset only on backend-confirmed valid new effective cycle. Restore requires verified purchase and account binding; reject automatic grant if bound elsewhere, require reconciliation. Refund/revoke reconciles entitlement without deleting progress. Plan benefit ordering, ID ordering and exact cycle boundaries remain blocking specifications; do not implement multi-provider billing until resolved. Existing mastery and unlock invariants unchanged.

### MG-03 — lưu phần trăm trong PostgreSQL cục bộ (2026-12-28)

Giữ kiểu Int theo 02. Với điểm hợp lệ từ 0 đến maxScore và maxScore dương,
lưu floor(bestScore × 100 / maxScore). Nhân ở độ rộng bigint trước khi chia.
59/80 lưu 73, không đạt ngưỡng 74. So sánh số nguyên này với passThresholdPct
không làm thay đổi kết quả đạt so với tỷ lệ thực vì ngưỡng là số nguyên.
Cơ sở dữ liệu tính lại snapshot khi đổi điểm, ngưỡng hoặc điểm tối đa.
Đây không phải là quyền cho client nộp điểm hay tự mở khóa node.

### B2 · 2026-12-29 · web FREE

Approved scoring unit is one tenth of a source point. Project maxPoints and
maxScore to this same integer scale at publication. For a scored item, every
distinct wrong submission subtracts one unit down to zero. A correct choice
advances the cursor and credits the remainder. A transport replay does neither.
Unscored content stays at zero. Only the final slide of the final session
closes an attempt. Keep the best raw result across whole-node attempts. Apply
MG-03 integer division only to the final aggregate. Never infer access to a
paid node from mastery alone.

## B3/B4 · approved local web decisions · 2026-12-29

Review runtime vocabulary only. Again maps to Again and Got it maps to Good.
Each (card, prior reps) has one verdict. Duplicate delivery returns the prior
due date. A conflicting choice or a not-yet-due review has no effects.
One bookmark per learner/node. Calendar and reminders derive from recorded
activity and due dates in an IANA zone. No estimated minutes, XP or streak.

For the signed local Creem simulation, keep the current verified active
subscription while valid. Otherwise rank unlimited above six, then compare
provider and external subscription IDs ascending in binary ASCII order.
The effective cycle is half-open. Start the first paid cycle on verification.
Only a verified paid period beginning at or beyond the recorded end resets
consumption. Switching providers, cancellation and refunds never clear usage.
A purchased arc bypasses subscription consumption but still requires parent
mastery. Unlimited does not deny at six. Previously opened nodes never debit
twice. Revalidate access on every protected open and submission.

A server-issued reference binds a product and account. Bind provider customer
and purchase IDs uniquely. Use verified provider update time and period,
never local arrival time. Deduplicate by provider and event ID. Hold conflicts
for reconciliation. Payment, effective selection, usage and receipt commit
atomically. No grants from redirects. Full verified refunds revoke the matched
transaction, preserving learning history. Unknown or ambiguous reversals are
held for reconciliation. No live charges, native provider or automatic
account reassignment in this scope.

## Study metrics · 2026-12-29

Use dated committed LearningSubmission and CardReview records as the only
activity ledger. The dashboard derives metrics at read time. User.xpTotal,
streakDays and lastActiveAt are reserved legacy fields and are neither read
nor maintained. No client awards, device clocks or backfill of undated events.

- Award 10 XP once per learner/node/session on its first successful S06
  (first attempt). Award 2 XP for the first due review of each card (revision
  zero), regardless of rating. Repeated practice still counts as activity.
- A local date qualifies for a streak with at least one completed session or
  accepted review. Count consecutive dates ending today or yesterday. An
  entire missed date breaks the streak. Use the dashboard IANA zone across
  the full history. Changing the display zone never writes user state.
- Estimated study time sums consecutive accepted submission/review gaps of
  at most 120 seconds on one merged timeline per learner. Drop longer gaps
  entirely. Exclude due dates, reads, retries, intervals before the first or
  after the last action. Split elapsed time at local midnight. Floor minutes
  only after summing milliseconds for the requested day, month or lifetime.
  This measures interaction intervals. Background visibility is unavailable.
