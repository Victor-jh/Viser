# Viser 아키텍처 설계서

## 능동적 인간 보조 시스템 (Proactive Human Support System)

---

## 1. 시스템 개요

Viser는 사용자의 명시적 요청을 기다리지 않고, 행동 패턴과 컨텍스트를 분석하여
**능동적으로 도움을 제안하는** 지능형 보조 시스템입니다.

### 핵심 원칙

- **능동성(Proactivity)**: 요청 전에 필요를 감지하고 제안
- **학습(Learning)**: 피드백을 통해 점진적으로 정확도 향상
- **확장성(Extensibility)**: 플러그인 시스템으로 도메인 무제한 확장
- **프라이버시(Privacy)**: 로컬 우선, 암호화, 사용자 통제

---

## 2. 고수준 아키텍처

```
┌─────────────────────────────────────────────────────────┐
│                    CLIENT LAYER                          │
│  Web UI  │  CLI Tool  │  Mobile API  │  Webhook Recv.   │
└────────────────────────┬────────────────────────────────┘
                         │  REST / WebSocket / SSE
┌────────────────────────▼────────────────────────────────┐
│              API GATEWAY (FastAPI)                       │
│  Auth/RBAC  │  Rate Limiter  │  Request Router          │
└──────┬──────────────┬──────────────────┬────────────────┘
       │              │                  │
┌──────▼──────┐ ┌─────▼──────┐ ┌────────▼────────────────┐
│   CONTEXT   │ │   ACTION   │ │    PLUGIN MANAGER       │
│   ENGINE    │ │   ENGINE   │ │                         │
│             │ │            │ │ Tasks│Health│Schedule│...│
│ Signal Coll.│ │ Suggestion │ │                         │
│ Pattern Rec.│ │ Generator  │ │  Plugin ABC + Isolation │
│ Need Detect.│ │ Notifier   │ │  Manifest (TOML)       │
│ User Profile│ │ Executor   │ │                         │
└──────┬──────┘ └─────┬──────┘ └─────────────────────────┘
       │              │
┌──────▼──────────────▼───────────────────────────────────┐
│            EVENT BUS (In-Process / Redis)                │
└──────┬──────────────────────────────────┬───────────────┘
       │                                  │
┌──────▼──────────────┐ ┌────────────────▼────────────────┐
│  BEHAVIOR MODEL     │ │  DATA LAYER                     │
│  패턴 벡터 / 학습   │ │  PostgreSQL / SQLite / Redis    │
│  피드백 가중치       │ │  PII 암호화 (AES-256-GCM)      │
└─────────────────────┘ └─────────────────────────────────┘
```

---

## 3. 핵심 모듈 상세

### 3.1 Context Engine (`viser.context`)

시스템의 **두뇌**. 신호를 수집하고 분석하여 사용자 필요를 감지합니다.

| 컴포넌트 | 책임 |
|----------|------|
| **Signal Collector** | 다양한 소스(사용자 행동, 캘린더, 시간 트리거)에서 신호 수집 및 정규화 |
| **Pattern Recognizer** | 반복 시퀀스 감지 (예: "매일 9시에 이메일 확인 후 작업 보드 열기") |
| **Need Detector** | 규칙 엔진 + 가중치 점수화로 "지금 개입해야 하는가?" 판단 |
| **User Profiler** | 사용자별 컨텍스트 상태 관리 (현재 활동, 최근 이력, 선호도) |

**핵심 흐름:**
```
Signal 수신 → Signal Collector (정규화)
  → Pattern Recognizer (패턴 매칭)
  → Need Detector (필요 판단)
  → Event Bus로 need.detected 발행
```

### 3.2 Action Engine (`viser.action`)

감지된 필요에 대응하여 **행동을 생성하고 전달**합니다.

| 컴포넌트 | 책임 |
|----------|------|
| **Suggestion Generator** | 감지된 필요로부터 순위화된 제안 생성 |
| **Action Executor** | 승인된 행동 실행 (리마인더 생성, 정보 조회, 일정 조정) |
| **Notification Dispatcher** | 적절한 채널(푸시, 인앱, 이메일)과 시점으로 전달 |
| **Feedback Collector** | 수락/거절/연기/수정 피드백 수집 |

### 3.3 Plugin System (`viser.plugins`)

도메인별 기능을 **캡슐화하고 격리**합니다.

```python
class Plugin(ABC):
    async def on_load(self, context: PluginContext) -> None: ...
    async def on_signal(self, signal: Signal) -> list[Suggestion] | None: ...
    async def on_action_request(self, action: ActionRequest) -> ActionResult: ...
    async def on_unload(self) -> None: ...
```

**내장 플러그인:**
- `tasks` - 작업 관리 및 우선순위 제안
- `health` - 수분 섭취, 휴식, 자세 알림
- `schedule` - 스마트 일정 관리 및 충돌 감지
- `search` - 컨텍스트 기반 정보 검색

### 3.4 Behavior Model (`viser.behavior`)

사용자 행동을 **학습하고 예측**합니다.

- **시간 패턴**: 시간대별/요일별 활동 벡터
- **피드백 루프**: 수락된 제안은 강화, 거절된 제안은 약화
- **프라이버시**: 모든 모델 로컬 저장, 차등 프라이버시 옵션

### 3.5 Event Bus (`viser.events`)

모듈 간 **비동기 통신 백본**.

```python
class EventBus(Protocol):
    async def publish(self, event: Event) -> None: ...
    async def subscribe(self, event_type: str, handler: EventHandler) -> None: ...
    async def unsubscribe(self, event_type: str, handler: EventHandler) -> None: ...
```

- 기본: `asyncio.Queue` 기반 인프로세스 구현
- 확장: Redis Pub/Sub 어댑터 (멀티 워커)

---

## 4. 핵심 데이터 모델

### Signal (신호)
```python
class Signal:
    id: UUID
    user_id: UUID
    source: str           # "calendar", "manual", "plugin:tasks"
    signal_type: str      # "activity", "schedule_change", "time_trigger"
    payload: dict[str, Any]
    timestamp: datetime
```

### BehaviorPattern (행동 패턴)
```python
class BehaviorPattern:
    id: UUID
    user_id: UUID
    pattern_type: str     # "recurring_sequence", "time_habit"
    confidence: float     # 0.0 - 1.0
    feature_vector: list[float]
    last_observed: datetime
```

### Suggestion (제안)
```python
class Suggestion:
    id: UUID
    user_id: UUID
    plugin_id: str
    title: str
    priority: Literal["low", "medium", "high", "urgent"]
    action_type: str      # "reminder", "info", "schedule_change"
    action_payload: dict[str, Any]
    triggering_pattern_id: UUID | None
```

### SuggestionFeedback (피드백)
```python
class SuggestionFeedback:
    suggestion_id: UUID
    outcome: Literal["accepted", "dismissed", "snoozed", "modified"]
    modification: dict[str, Any] | None
```

---

## 5. 기술 스택

| 계층 | 기술 | 선정 사유 |
|------|------|----------|
| 프레임워크 | FastAPI 0.115+ | 비동기 네이티브, OpenAPI, DI |
| Python | 3.12+ | 성능 개선, 타입 문법 |
| 검증 | Pydantic v2 | 빠른 검증, FastAPI 통합 |
| ORM | SQLAlchemy 2.0 async | 비동기 지원, 타입 스텁 |
| 마이그레이션 | Alembic | SQLAlchemy 동반자 |
| DB | PostgreSQL 16 (prod) / SQLite (dev) | JSON 지원, 전문 검색 |
| 캐시/이벤트 | Redis 7 | Pub/Sub, 캐싱, 큐 |
| 인증 | PyJWT + bcrypt | 심플, 외부 의존성 없음 |
| 스케줄링 | APScheduler 4 | 비동기 주기 작업 |
| 테스트 | pytest + pytest-asyncio | 비동기 테스트 지원 |
| 린팅 | ruff | 올인원, 빠름 |
| 타입 체크 | mypy (strict) | 정적 분석 |

---

## 6. 구현 단계

### Phase 1: 기반 구축 (1-3주)
- 프로젝트 설정 (pyproject.toml, Docker, CI)
- DB 스키마 + 마이그레이션
- 이벤트 버스 (인프로세스)
- FastAPI 앱 + JWT 인증
- Signal 수집 엔드포인트

**산출물:** `POST /api/v1/signals` → 저장 → `signal.received` 이벤트 발행

### Phase 2: 컨텍스트 지능 (4-6주)
- User Profiler (실시간 컨텍스트)
- 시간 특성 추출
- 패턴 인식기 (슬라이딩 윈도우)
- 행동 모델 (패턴 저장 + 점수화)
- Need Detector (규칙 기반)
- Context Engine 오케스트레이터

**산출물:** "매일 아침 9시에 작업 확인" 같은 단순 패턴 감지

### Phase 3: 액션 & 플러그인 (7-9주)
- Plugin ABC + Manager + Registry
- 내장 플러그인: tasks
- Suggestion Generator
- WebSocket 실시간 푸시
- 피드백 API + 피드백 루프

**산출물:** WebSocket으로 능동적 제안 수신, 피드백으로 학습

### Phase 4: 프라이버시 & 프로덕션 (10-11주)
- 동의 관리, 보존 정책, GDPR 수출/삭제
- PII 필드 암호화
- Redis 이벤트 버스
- 나머지 내장 플러그인 (health, schedule, search)

### Phase 5: 고도화 (12주+)
- LLM 통합 (자연어 제안 생성)
- 서드파티 플러그인 SDK
- 메트릭/관찰 가능성 (Prometheus, 구조화 로깅)
- 관리 대시보드

---

## 7. 핵심 설계 결정

### 7.1 ML보다 휴리스틱 우선
MVP에서는 가중치 기반 점수화 사용. ML 모델은 동일 인터페이스 뒤에 나중에 추가.
- 콜드 스타트 문제 회피
- 완전한 설명 가능성
- 학습 인프라 불필요

### 7.2 인프로세스 이벤트 버스 우선
`EventBus`를 프로토콜로 정의. 기본은 `asyncio.Queue`, Redis는 동일 프로토콜의 어댑터.
개발/테스트 시 Python 외 인프라 불필요.

### 7.3 컨텍스트 기반 플러그인 격리
프로세스 분리 대신 `PluginContext`로 접근 제한. IPC 복잡성 회피하면서 경계 유지.

### 7.4 프라이버시 퍼스트
`privacy/` 모듈이 동의 상태 관리, 스토리지 레이어가 PII 쓰기 전 동의 확인.
사후 개조보다 처음부터 올바르게 구축하는 것이 비용 효율적.

### 7.5 능동성 수준 (Proactivity Level)
사용자 설정: `low` / `medium` / `high`
- **low**: 긴급하고 확신 높은 제안만
- **high**: 탐색적 제안도 포함

사용자가 내부를 이해할 필요 없이 통제권 유지.
