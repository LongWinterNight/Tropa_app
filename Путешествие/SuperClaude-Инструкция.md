# SuperClaude — Инструкция

https://github.com/SuperClaude-Org/SuperClaude_Framework

Надстройка для Claude Code: добавляет **30 команд** (`/sc:...`) и **20 агентов** (`@...`).

> ⚠️ После установки/обновления **перезапустите Claude Code**, чтобы команды и агенты подхватились.

- Команды: `~/.claude/commands/sc/` → вызов `/sc:<имя>`
- Агенты: `~/.claude/agents/` → вызов упоминанием `@<имя>` в сообщении
- CLI `superclaude` лежит в `~/.local/bin` (если нужен напрямую — один раз `pipx ensurepath`, затем перезапустить терминал)

---

## Агенты

Вызываются упоминанием `@имя` в обычном сообщении:
`@security-engineer проверь этот код на уязвимости`

### 🏗 Архитектура и проектирование
| Агент | Когда звать | Пример |
|---|---|---|
| **@system-architect** | Проектирование масштабируемых систем, долгосрочные техрешения | `@system-architect спроектируй архитектуру для сервиса бронирования` |
| **@backend-architect** | Надёжный бэкенд: целостность данных, безопасность, отказоустойчивость | `@backend-architect спроектируй API и схему БД` |
| **@frontend-architect** | Доступные и быстрые UI, современные фреймворки | `@frontend-architect собери компонент с учётом a11y` |
| **@devops-architect** | Инфраструктура, деплой, надёжность, observability | `@devops-architect настрой CI/CD пайплайн` |

### 💻 Код и качество
| Агент | Когда звать | Пример |
|---|---|---|
| **@python-expert** | Production-готовый Python по SOLID и best practices | `@python-expert отрефактори этот модуль` |
| **@refactoring-expert** | Снижение техдолга, чистый код | `@refactoring-expert упрости эту функцию` |
| **@quality-engineer** | Стратегии тестирования, поиск граничных случаев | `@quality-engineer покрой тестами этот сервис` |
| **@performance-engineer** | Поиск и устранение узких мест по замерам | `@performance-engineer найди, почему медленно` |
| **@security-engineer** | Поиск уязвимостей, соответствие стандартам безопасности | `@security-engineer проведи аудит` |
| **@self-review** | Самопроверка после реализации (reflexion) | `@self-review перепроверь свои изменения` |
| **@root-cause-analyst** | Системное расследование багов по гипотезам | `@root-cause-analyst почему падает в проде?` |

### 📋 Требования и управление
| Агент | Когда звать | Пример |
|---|---|---|
| **@requirements-analyst** | Превратить «сырую» идею в конкретную спецификацию | `@requirements-analyst оформи требования к фиче` |
| **@pm-agent** | Документирование реализаций, анализ ошибок, ведение базы знаний | `@pm-agent зафиксируй, что сделали и какие ошибки` |
| **@repo-index** | Индексация репозитория и обзорный брифинг по кодовой базе | `@repo-index дай обзор проекта` |

### 🔬 Исследования и бизнес
| Агент | Когда звать | Пример |
|---|---|---|
| **@deep-research** | Сбор внешних знаний, адаптивный поиск | `@deep-research собери данные по теме X` |
| **@deep-research-agent** | Глубокий многошаговый ресёрч с интеллектуальным исследованием | `@deep-research-agent разбери рынок Y` |
| **@business-panel-experts** | Бизнес-стратегия «панелью экспертов» (Porter, Christensen, Drucker и др.); режимы: последовательный / дебаты / сократический | `@business-panel-experts оцени бизнес-модель` |

### 📚 Документация и обучение
| Агент | Когда звать | Пример |
|---|---|---|
| **@technical-writer** | Понятная техдокументация под конкретную аудиторию | `@technical-writer напиши README` |
| **@learning-guide** | Обучение через прогрессивные примеры | `@learning-guide объясни, как работает async` |
| **@socratic-mentor** | Обучение методом сократических вопросов | `@socratic-mentor подведи меня к решению` |

---

## Команды (`/sc:...`)

| Группа | Команды |
|---|---|
| **Планирование** | `/sc:brainstorm`, `/sc:design`, `/sc:estimate`, `/sc:spec-panel`, `/sc:workflow` |
| **Разработка** | `/sc:implement`, `/sc:build`, `/sc:improve`, `/sc:cleanup`, `/sc:explain` |
| **Качество** | `/sc:test`, `/sc:analyze`, `/sc:troubleshoot`, `/sc:reflect` |
| **Документация / Git** | `/sc:document`, `/sc:git` |
| **Управление и прочее** | `/sc:pm`, `/sc:task`, `/sc:spawn`, `/sc:research`, `/sc:business-panel`, `/sc:index-repo`, `/sc:agent`, `/sc:load`, `/sc:save`, `/sc:recommend`, `/sc:select-tool`, `/sc:help` |

Полную справку внутри Claude Code даст **`/sc:help`**.

---

## Обслуживание (CLI)

```bash
superclaude doctor          # проверить здоровье установки
superclaude install --list  # список команд и агентов
superclaude install --force # переустановить
superclaude update          # обновить до последней версии
superclaude mcp             # установить/настроить MCP-серверы (опционально, могут требовать API-ключи)
```

> Если `superclaude` не находится — используйте полный путь `~/.local/bin/superclaude`.

---

## Заметки
- Часть возможностей пересекается со встроенными в Claude Code (агенты, skills, MCP) — конфликтов файлов нет, SuperClaude пишет в свои папки.
- MCP-серверы (Tavily, Context7, Serena и др.) по умолчанию **не установлены** — ставятся отдельно через `superclaude mcp`.
- Это сторонний проект (не Anthropic), версия на момент установки — **4.3.0**.
