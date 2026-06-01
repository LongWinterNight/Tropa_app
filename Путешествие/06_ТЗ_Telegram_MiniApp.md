# 06 · Техническое задание · Telegram Mini App «Тропа»
**Роли: @system-architect + @backend-architect + @frontend-architect** · команды: `/sc:design`, `/sc:workflow`, `/sc:estimate` · версия: 0.1 · дата: 2026-06-01

> Техническое задание для команды разработки. Реализует бизнес-требования из [05_BRD.md](05_BRD.md). Платформа зафиксирована: **Telegram Mini App**.

---

## 1. Архитектура (high-level)

```
┌─────────────────────── Telegram Client (iOS/Android/Desktop) ───────────────────────┐
│                                                                                      │
│   Telegram Bot  ◀── deep-link startapp=<tripId> ──▶   Mini App (WebView)             │
│   (@tropa_bot)                                         React + Telegram WebApp SDK    │
└──────────┬───────────────────────────────────────────────────┬──────────────────────┘
           │ Bot API (webhook)                                  │ HTTPS REST/WS (+ initData)
           ▼                                                    ▼
   ┌────────────────┐        ┌──────────────────────────────────────────────────┐
   │  Bot Service   │◀──────▶│                 Backend API                        │
   │ (нотификации,  │        │  Auth · Trips · Checklist · Roster · Routes ·      │
   │  алерты, инвойсы)        │  Payments(entitlements) · Tickets · Gear           │
   └────────────────┘        └───────┬───────────────┬───────────────┬───────────┘
                                      ▼               ▼               ▼
                              ┌────────────┐   ┌────────────┐  ┌──────────────────┐
                              │ PostgreSQL │   │   Redis    │  │ Object Storage   │
                              │ (core data)│   │ (cache/WS  │  │ (медиа, обложки) │
                              └────────────┘   │  pub-sub)  │  └──────────────────┘
                                               └────────────┘
        Внешние интеграции: Telegram Payments 2.0 / Stars · Aviasales (партнёрка) · Карты (OSM/Mapbox)
```

**Стиль:** модульный монолит на старте (быстрее к PMF), с чёткими границами модулей → выделение в сервисы при росте. Событийная синхронизация чек-листа через WebSocket + Redis pub/sub.

---

## 2. Технологический стек (рекомендация)

| Слой | Выбор | Обоснование |
|---|---|---|
| Frontend (Mini App) | **React + TypeScript + Vite**, `@telegram-apps/sdk`, TanStack Query, Zustand | Стандарт TMA, быстрый DX, типобезопасность |
| UI | Telegram UI Kit / `@telegram-apps/telegram-ui`, тема из Telegram | Нативный вид, темизация под клиент |
| Backend | **Node.js (NestJS, TS)** или **Python (FastAPI)** | Единый язык с фронтом (Node) либо сильная типизация данных (FastAPI). Реко: NestJS |
| Bot | grammY (Node) / aiogram (Python) | Зрелые фреймворки Bot API |
| БД | **PostgreSQL** | Реляционная модель (походы/участники/пункты) |
| Кэш / realtime | **Redis** (pub/sub + кэш) | Синхронизация чек-листа, очереди алертов |
| Хранилище медиа | S3-совместимое (напр. Yandex Object Storage) | Обложки, фото снаряжения |
| Очереди | BullMQ / Redis (или RabbitMQ) | Билет-алерты, отправка нотификаций |
| Карты (v1.1) | OpenStreetMap + MapLibre GL (или Mapbox) | Стоимость/лицензии vs. готовность |
| Инфра | Docker, CI/CD, мониторинг (Prometheus/Grafana, Sentry) | Наблюдаемость |
| Хостинг | РФ-резидентный (152-ФЗ) | Хранение перс. данных граждан РФ |

> Решение Node vs Python оставлено как открытый вопрос команде (см. §11). Дальше примеры даны на Node/NestJS-нотации, но переносимы.

---

## 3. Аутентификация и безопасность

### 3.1. Поток аутентификации (initData)
1. Mini App открывается из Telegram → SDK отдаёт `window.Telegram.WebApp.initData`.
2. Frontend шлёт `initData` в каждый запрос (заголовок `Authorization: tma <initData>`).
3. Backend **валидирует** `initData`:
   - строит `data-check-string` из отсортированных пар;
   - `secret = HMAC_SHA256("WebAppData", bot_token)`;
   - сверяет `hash == HMAC_SHA256(secret, data-check-string)`;
   - проверяет `auth_date` — окно **≤ 5 минут** (защита от replay).
4. При успехе backend извлекает `user.id`, `first_name`, `username` → находит/создаёт пользователя, выдаёт короткоживущий **session JWT** (для WS и последующих запросов).

### 3.2. Требования безопасности (роль @security-engineer)
- ❗️ Никогда не доверять данным пользователя из тела запроса — только из валидированного `initData`/JWT.
- Подпись и проверка платёжных колбэков (`pre_checkout_query`, `successful_payment`) на стороне бота.
- Rate limiting на API и WS; защита от спама приглашений.
- Права доступа (RBAC): действия над походом — только для роли в этом походе.
- Доступ к данным похода — только участникам этого похода (row-level проверка по `trip_id`).
- Шифрование секретов (bot token, ключи провайдеров) в секрет-менеджере.
- 152-ФЗ: согласие на обработку ПДн, минимизация (храним telegram_id, имя, username; телефон — только если явно дан), право на удаление.

---

## 4. Модель данных (основные сущности)

```sql
users            (id, telegram_id UNIQUE, username, first_name, photo_url,
                  created_at, consent_pd boolean)

trips            (id, slug, title, start_date, end_date, meeting_point,
                  description, cover_url, owner_id → users, status,
                  free_until, created_at)

trip_members     (id, trip_id → trips, user_id → users,
                  role ENUM('guide','co_guide','participant','guest'),
                  home_city, joined_at)            -- home_city для билетов

checklist_templates (id, owner_id, title, is_public)
checklist_categories (id, trip_id, template_id, title, sort_order)
checklist_items  (id, category_id, title, description, is_required,
                  gear_card_id → gear_cards, sort_order)

item_status      (id, item_id → checklist_items, user_id → users,
                  status ENUM('none','need','in_progress','have'),
                  updated_at)                       -- личный статус участника

gear_cards       (id, title, description, requirements, photo_url,
                  partner_url, partner_tag)         -- рекомендации снаряжения

routes           (id, trip_id, geojson_track, created_at)            -- v1.1
route_stages     (id, route_id, day, title, distance_m, ascent_m,
                  duration_min, difficulty, description)             -- v1.1
route_pois       (id, route_id, lat, lon, type, title, note)         -- v1.1

ticket_watches   (id, trip_id, user_id, from_city, to_city,
                  date_window, status, last_price)                   -- v1.1
entitlements     (id, scope ENUM('trip','user'), ref_id, plan,
                  source ENUM('stars','payments2','manual'),
                  valid_until, created_at)          -- права доступа/оплаты
payments         (id, user_id, trip_id, kind, amount, currency,
                  provider, provider_payload, status, created_at)
```

Индексы: `trip_members(trip_id)`, `item_status(item_id,user_id)`, `entitlements(scope,ref_id)`.

---

## 5. API (черновик контракта, REST + WS)

Все запросы (кроме публичного preview) требуют валидный `initData`/JWT.

### Походы
- `POST /trips` — создать поход (гид). → `{id, slug, deepLink}`
- `GET /trips/:id` — детали (с учётом роли).
- `GET /t/:slug/preview` — публичный read-only preview (гость).
- `POST /trips/:id/join` — присоединиться (берёт личность из initData), опц. `home_city`.
- `POST /trips/:id/invite-co-guide`

### Чек-лист
- `GET /trips/:id/checklist` — категории, пункты, мой статус + агрегат группы.
- `POST /trips/:id/checklist/apply-template` — применить шаблон.
- `PUT /items/:itemId/status` — `{status}` → broadcast по WS.
- `GET /gear-cards/:id` — карточка рекомендации.

### Сводка гида
- `GET /trips/:id/readiness` — % по участникам и по группе, отстающие.
- `POST /trips/:id/nudge` — пинг участнику через бота.

### Маршрут (v1.1)
- `GET /trips/:id/route` · `GET /routes/:id/stages` · `GET /routes/:id/pois`

### Билеты (v1.1)
- `POST /trips/:id/ticket-watch` — `{from_city, date_window}`
- `GET /trips/:id/ticket-watch` — статусы + партнёрские ссылки

### Платежи
- `POST /payments/trip-pro/invoice` — инвойс для B2B (Payments 2.0/Stars) → ссылка/инвойс.
- `POST /payments/subscription/invoice` — Stars-подписка участника (`createInvoiceLink`).
- (бот) обработчики `pre_checkout_query` → `answerPreCheckoutQuery`; `successful_payment` → запись `payments` + `entitlements`.

### WebSocket
- `WS /ws/trips/:id` — события: `item_status_changed`, `member_joined`, `readiness_updated`. Бэкенд публикует через Redis pub/sub (горизонтальное масштабирование).

---

## 6. Frontend (Mini App) — требования

- Инициализация `@telegram-apps/sdk`: `ready()`, `expand()`, тема (`themeParams`), безопасные отступы.
- Навигация: BottomSheet/экранно; нативная кнопка `MainButton` для ключевых действий («Создать поход», «Присоединиться»).
- Шеринг похода: `switchInlineQuery` / share-ссылка в чат группы (нативно).
- Состояния: оптимистичные апдейты статусов чек-листа + ресинк по WS.
- Экраны MVP:
  1. **Онбординг/Join** — авто-вход по initData, опц. ввод города.
  2. **Поход (обзор)** — карточка похода, прогресс группы, точка сбора, даты.
  3. **Чек-лист** — категории, пункты, мой статус, агрегат группы; обязательные выделены.
  4. **Карточка снаряжения** — описание/рекомендации/ссылка.
  5. **Сводка гида** — дашборд готовности (только роль guide).
  6. **Создание похода** (гид) — мастер: инфо → шаблон → ссылка.
- Принцип Думона: при входе участника за 5 сек понятно «что собрать и что делать».
- Производительность: code-splitting по экранам, кэш TanStack Query, ≤2 c открытие на 4G.

---

## 7. Платёжные потоки (детали)

| Поток | Канал | API/механика |
|---|---|---|
| B2C-подписка / разовый гайд (цифровое) | **Telegram Stars** | `createInvoiceLink` → оплата → `pre_checkout_query` → `successful_payment` → `entitlements(user)` |
| B2B-доступ гида к Pro (реальная услуга) | **Telegram Payments 2.0 (₽, ЮKassa)** или Stars | инвойс с provider_token → запись `entitlements(trip)` |
| Билеты | **Внешний партнёр** (Aviasales) | дип-линк с партнёрской меткой, комиссия вне Telegram |
| Снаряжение (физ.) | Партнёр / Payments 2.0 | партнёрская ссылка |

Правило Telegram: цифровые товары/подписки — **только Stars**; физические товары/реальные услуги — провайдер. Платёжный слой абстрагируем интерфейсом `PaymentProvider` (снижает риск изменения правил — см. риск в [05_BRD](05_BRD.md)).

---

## 8. Нефункциональные и инфраструктурные требования

- **Наблюдаемость:** Sentry (ошибки фронта/бэка), метрики (Prometheus/Grafana), структурные логи, аудит платежей.
- **Тестирование** (роль @quality-engineer): unit (логика статусов/прав/валидации initData), интеграционные (API+БД), e2e ключевых сценариев (создать поход → join → отметить пункт → увидеть прогресс), нагрузочные на WS.
- **CI/CD:** прогон тестов и линтеров на PR; staging-окружение; миграции БД версионируются.
- **Резервное копирование** PostgreSQL; политика хранения ПДн (152-ФЗ).
- **Лимиты:** rate-limit API/WS, защита от абьюза приглашений.

---

## 9. План реализации (roadmap по фазам)

### Спринт 0 — Каркас (1–2 нед)
- Регистрация бота, dev-туннель Mini App, валидация initData, скелет API+БД, CI/CD, staging.

### MVP (релиз 1) — Пилот Камчатка-2026
- E1 пространство похода + deep-link + роли.
- E2 чек-лист + статусы + WS-синхронизация.
- E3 карточки снаряжения.
- E4 сводка готовности гида.
- E7(A) B2B-доступ гида (per-trip, Payments 2.0/Stars).
- Цель: поход Serratravel ведётся полностью в продукте, без Google-таблицы.

### v1.1 — Маршрут + билеты + B2C
- E5 маршрут/POI/этапы (карта MapLibre).
- E6 билет-алерты + партнёрские ссылки.
- E7(B) Stars-подписка участника.

### v1.2 — Оффлайн + кабинет гида
- E8 оффлайн чек-листа/карты (кэш + синк).
- E9 шаблоны и переиспользование маршрутов (накапливаемый актив).

### Рост
- E10 white-label, расширенная партнёрка снаряжения, аналитика для гидов.

---

## 10. Критерии приёмки MVP (Definition of Done)
- [ ] Гид создаёт поход и получает рабочий deep-link за ≤ 10 мин.
- [ ] Участник входит по ссылке за ≤ 30 сек без ручной формы (личность из initData).
- [ ] Статусы чек-листа синхронизируются между участниками в near-real-time.
- [ ] Гид видит корректную сводку готовности группы.
- [ ] Реализован и протестирован B2B-платёж гида + выдача entitlement.
- [ ] Валидация initData и базовый security-чеклист пройдены (роль @security-engineer).
- [ ] Покрытие тестами ключевых сценариев; e2e «создать→join→отметить→прогресс» зелёный.

---

## 11. Открытые технические вопросы (для команды)
1. **Backend-стек:** NestJS (единый TS с фронтом) vs FastAPI (типизация данных)? → влияет на найм/скорость.
2. **Карты:** OSM/MapLibre (бесплатно, больше работы) vs Mapbox (быстрее, платно)?
3. **Платёжный провайдер ₽:** ЮKassa / иной — зависит от юрлица заказчика.
4. **Партнёр по билетам:** Aviasales Travelpayouts или альтернатива в РФ?
5. **Real-time:** свой WS-слой vs готовый (Centrifugo)? Centrifugo ускорит масштабирование.
6. **Оффлайн-стратегия:** Service Worker + IndexedDB; объём кэша карт.

---

## 12. Оценка (грубо, для планирования)
| Фаза | Объём (ориентир) |
|---|---|
| Спринт 0 | 1–2 недели, 1–2 инженера |
| MVP | ~6–8 недель, 2–3 инженера (FE+BE) + дизайн |
| v1.1 | ~4–6 недель |
| v1.2 | ~3–4 недели |

> Точную оценку давать после уточнения §11 (`/sc:estimate`).

---

*Связанные документы: [01 Идея](01_Идея_и_Требования.md) · [02 Рынок (xlsx)](02_Анализ_рынка.xlsx) · [03 Бизнес-панель](03_Выводы_бизнес_панели.md) · [04 Монетизация/JTBD](04_Монетизация_и_JTBD.md) · [05 BRD](05_BRD.md)*
