## Internal MVP — Input Schema v0.1

已冻结第一版统一输入结构，后续 Requirement Gap、Reuse、License、Estimator、Profit、Decision 全部基于同一 schema，避免每个模块各自猜字段。

### 1. source
- source_type: brief | rfp | job_description | email | chat | meeting_notes | manual
- source_id/url: optional
- received_at
- raw_text
- evidence_refs[]

### 2. business_goal
- desired_outcome
- current_process
- pain_points[]
- success_metrics[]
- business_criticality: low | medium | high

### 3. scope
- in_scope[]
- out_of_scope[]
- trigger
- inputs[]
- outputs[]
- business_rules[]
- human_review_required: yes | no | unknown

### 4. systems
每个系统记录：
- name
- role
- api_available: yes | no | unknown
- official_connector_available: yes | no | unknown
- auth_type
- auth_status: ready | pending | unknown
- rate_limit_known: yes | no
- sandbox_available: yes | no | unknown

### 5. data
- volume_per_day/month
- payload_size
- data_format_stability: stable | mixed | unstable | unknown
- schema_known: yes | no
- sensitive_data: none | personal | financial | health | credentials | unknown
- historical_data_required: yes | no | unknown

### 6. reliability
- acceptable_failure_rate
- retry_required
- idempotency_required
- monitoring_required
- alerting_required
- sla
- business_hours_only | 24x7 | unknown

### 7. delivery
- preferred_stack[]
- hosting_owner: client | provider | unknown
- deployment_target
- environments: dev/staging/prod
- documentation_required
- handoff_required
- deadline
- maintenance_owner
- expected_maintenance_window

### 8. commercial
- client_budget
- currency
- pricing_model: fixed | hourly | retainer | unknown
- payment/platform_fee
- minimum_labor_rate
- target_margin
- risk_tolerance: conservative | balanced | aggressive

### 9. delivery_profile
- engineer_experience: beginner | intermediate | advanced
- stack_familiarity: low | medium | high
- ai_assistance: none | moderate | heavy
- reusable_internal_assets: none | some | extensive

### 10. unknowns
系统自动生成，不由用户手填：
- critical_unknowns[]
- noncritical_unknowns[]
- clarification_questions[]
- blocks_quote: true | false
- blocks_acceptance: true | false

### 自动 Gate
若以下任一关键项未知且会显著改变成本/可行性，则禁止直接给精确报价，Decision 至少 REVIEW：
- 核心 API/认证是否可用
- 关键数据量/按量计费规模
- 高风险系统权限
- 生产可靠性要求
- 敏感数据/合规边界
- Hosting/Maintenance 责任
- 需求范围边界

### 设计约束
- raw_text 永久保留，解析字段不能替代原始证据。
- unknown 必须显式存在，禁止用 0/false 代替未知。
- 每个关键推断后续应可关联 evidence_ref。
- schema 必须允许来自任何平台，不依赖 Upwork。
- 后续所有 deterministic math 只读取规范化字段，不直接从自然语言里“临时猜数字”。

状态：Input Schema v0.1 = FROZEN FOR INTERNAL TESTING。

Source: Linear AI-17 comment 7d5a20a3-500a-425c-b640-ab123a78fb72; retrieved 2026-10-07 (Asia/Shanghai).

