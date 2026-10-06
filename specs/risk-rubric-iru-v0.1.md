## Internal MVP — Risk Rubric + Integration Risk Units v0.1

本轮已将自动推进任务完成但未能持久化的设计补写为可执行规格，供后续 Estimator / Benchmark 使用。

### 1. Decision precedence
任何项目最终 Decision 只允许：PASS / REVIEW / SKIP，优先级固定为：

SKIP > REVIEW > PASS

只要存在硬性 blocker，不允许被较低 IRU 分数“平均掉”。

### 2. Risk levels

- **R0 — Routine**：接口、权限、数据、运行责任均明确；成熟连接方式已验证。默认可 PASS。
- **R1 — Manageable friction**：存在已知但可控的集成/部署工作；成本可估，通常仍可 PASS。
- **R2 — Material uncertainty**：核心未知会显著改变可行性、工时或持续成本。必须 REVIEW，先补信息/Discovery。
- **R3 — Hard blocker / negative delivery economics**：当前条件下不可可靠交付、法律/许可证不允许、流程/数据本身不适合自动化、或 downside cost 已明显高于预算。默认 SKIP；只有存在明确可解除 blocker 的前置 Discovery 时才降为 REVIEW。

### 3. REVIEW triggers
以下任一项未知或未验证，且会显著影响成本/可行性时，Decision 至少 REVIEW：

- 核心 API/官方 connector 是否真实可用
- OAuth / 审批 / 权限状态
- 按量计费所需 volume
- 关键数据 schema / 稳定性
- 24x7 / SLA / retry / idempotency 要求
- hosting / maintenance owner
- 商业使用 / license / embed/hosting 限制
- AI 在关键业务决策中的容错与 human review
- 敏感数据与合规边界

### 4. SKIP triggers
以下条件默认直接 SKIP：

- 无可用 API / 合理替代路径，且需要脆弱 UI 自动化才能完成核心链路
- 客户业务流程本身持续变化、尚未稳定
- 输入数据长期不可控且自动化维护成本高于节省价值
- 明确 license / ToS 禁止预期商业交付方式
- 项目预算低于 Downside delivery cost，且无法缩 scope
- 高业务关键性的非确定性 AI 决策无人工复核、无可接受降级路径

### 5. Per-system Integration Risk Units (IRU)
对每个外部系统分别计分，每项 0–3：

1. **API / connector maturity**
   - 0 官方稳定 connector/API
   - 1 API 成熟但需自定义
   - 2 文档/能力存在明显不确定
   - 3 无稳定 API / 关键能力缺失

2. **Auth / permission friction**
   - 0 凭证 ready
   - 1 常规 OAuth/API key
   - 2 审批、管理员授权、环境限制
   - 3 权限路径未知或高失败风险

3. **Data / schema friction**
   - 0 schema 稳定
   - 1 少量 mapping/normalization
   - 2 mixed/脏数据/历史兼容
   - 3 schema 不稳定或未知且业务依赖强

4. **Business-logic coupling**
   - 0 标准 CRUD / 事件转发
   - 1 少量规则
   - 2 多分支/跨系统状态同步
   - 3 高耦合、补偿事务、复杂异常路径

5. **Reliability / production burden**
   - 0 可容忍失败、低频
   - 1 retry/alert 即可
   - 2 24x7 / 高量 / 强监控
   - 3 SLA、高关键性、强一致性/幂等要求

6. **License / compliance / vendor restriction**
   - 0 无额外约束
   - 1 已知可控约束
   - 2 需进一步核验
   - 3 明确或高度疑似商业阻断

单系统 IRU = 六项之和，范围 0–18。

### 6. Project-level modifiers
在去重后的系统风险之外，只添加一次项目级 modifier：

- +0 / +1 / +2：系统拓扑复杂度（1–2 / 3–4 / 5+ systems）
- +0 / +2：24x7 / production-critical
- +0 / +2：非确定性 AI 位于关键路径
- +0 / +2：需要第三方审批 / 外部组织协作
- +0 / +1：跨区域/高敏感数据合规核验
- -1：官方成熟模板已验证覆盖主要 connector path（只允许一次；不得抵消 R3 blocker）

项目 IRU = max(单系统 IRU) + modifiers。

### 7. IRU tiers
- **0–4 Low**：PASS candidate
- **5–8 Moderate**：PASS / REVIEW，取决于 critical unknowns
- **9–12 High**：REVIEW
- **13+ Critical**：默认 REVIEW；若同时命中 R3 blocker 则 SKIP

IRU 只用于估算集成摩擦，不能覆盖显式 R3 Gate。

### 8. De-duplication rules
- 同一根因只计一次，取最高严重度。
- OAuth/审批等 project-wide dependency 不在多个 endpoint 重复叠加。
- project modifier 不按系统重复。
- License / compliance hard blocker 独立于数字分数。
- Reuse 主要降低 build work，不等价于消除 auth/data/production risk。

### 9. Sanity vectors
用于后续 benchmark 检查方向性：

1. Google Sheets → Slack 日报，官方 connector、权限 ready、schema 稳定 → Low / PASS。
2. Stripe + HubSpot + QuickBooks，成熟模板覆盖 connector、存在 dashboard/custom mapping → Moderate / PASS-REVIEW。
3. Meta Ads → CRM → WhatsApp，模板审批/auth/schema 未确认 → High / REVIEW。
4. Legacy system 无 API + 流程每周变化 → R3 / SKIP。
5. AI Agent 自动做不可逆退款决策且无人审 → R3 / SKIP；加入 human approval 后可降为 REVIEW。
6. 高敏感数据 + hosting/compliance 未确认 → REVIEW，直到边界明确。

### 10. Next step
下一自动推进模块：

**Reuse / License Search & Evidence Rules v0.1**

状态：
- Input Schema v0.1 = FROZEN
- Risk Rubric + IRU v0.1 = FROZEN FOR INTERNAL TESTING
- Public release = BLOCKED，继续受 Benchmark Gate 约束

备注：scheduled runtime 的 Linear 写入目前会被系统安全策略拦截；因此后续自动推进不能再把 Linear 写成功当作继续执行的必要条件。

Source: Linear AI-17 comment 001304c4-e376-4d1f-8d00-acf8f5ffc9e3; retrieved 2026-10-07 (Asia/Shanghai).

