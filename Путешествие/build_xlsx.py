# -*- coding: utf-8 -*-
"""Генерация Excel-таблицы анализа рынка для сервиса подготовки к походам.
Роль: @deep-research-agent."""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

wb = openpyxl.Workbook()

# ---- стили ----
HEAD_FILL = PatternFill("solid", fgColor="1F4E5F")
HEAD_FONT = Font(bold=True, color="FFFFFF", size=11)
SUB_FILL = PatternFill("solid", fgColor="D6E4EA")
TITLE_FONT = Font(bold=True, size=14, color="1F4E5F")
NOTE_FONT = Font(italic=True, color="555555", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
ASSUMP_FILL = PatternFill("solid", fgColor="FFF2CC")
RESULT_FILL = PatternFill("solid", fgColor="E2EFDA")
thin = Side(style="thin", color="BBBBBB")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)

def style_header(ws, row, ncols):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = HEAD_FILL
        cell.font = HEAD_FONT
        cell.alignment = CENTER
        cell.border = BORDER

def apply_grid(ws, r1, r2, c1, c2):
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            cell = ws.cell(row=r, column=c)
            cell.border = BORDER
            if cell.alignment is None or not cell.alignment.wrap_text:
                cell.alignment = WRAP

# =====================================================================
# Лист 1: Конкуренты — обзор
# =====================================================================
ws = wb.active
ws.title = "Конкуренты"
ws["A1"] = "Анализ конкурентов · сервисы для маршрутов и подготовки к походам"
ws["A1"].font = TITLE_FONT
ws["A2"] = "Источник данных: открытые источники (App Store/Google Play, RevenueCat, отраслевые обзоры), июнь 2026. Цифры — оценочные."
ws["A2"].font = NOTE_FONT

headers = ["Проект", "География / ниша", "Модель монетизации", "Цены (актуальные)",
           "Аудитория / загрузки", "Оценка выручки", "Киллер-фича", "Частотные сценарии использования"]
ws.append([])  # row3 spacer
hr = 4
for i, h in enumerate(headers, 1):
    ws.cell(row=hr, column=i, value=h)
style_header(ws, hr, len(headers))

competitors = [
 ["AllTrails", "США / глобально; пешие маршруты, масс-маркет",
  "Freemium-подписка (Base/Plus/Peak)",
  "Free; Plus ~$36/год; Peak $80/год",
  "80+ млн зарегистр., 1+ млн платящих",
  "~$38 млн (2023), рекорд в 2024",
  "Огромная база троп + отзывы сообщества + AI Smart Routes (генерация маршрута)",
  "Поиск/выбор тропы, навигация, оффлайн-карты, шеринг активности"],
 ["Komoot", "Европа (DACH); вело+пеший планировщик",
  "Раньше разовые покупки регионов, теперь подписка Premium",
  "Регион $3.99 / бандл $8.99 / мир $29.99 (закрыто для новых); Premium €59.99/год",
  "45 млн пользователей (на момент покупки)",
  "н/д; куплен Bending Spoons (2025)",
  "Мультиспорт-планировщик маршрутов + синк с Garmin/Wahoo + Highlights сообщества",
  "Планирование вело/пеших маршрутов, выгрузка на GPS-устройства"],
 ["FarOut (ex-Guthook)", "США; длинные треки (thru-hiking)",
  "Подписка + разовая пожизненная покупка гайдов/бандлов",
  "$15/мес; сезон $12/мес; $96/год; гайд — пожизненно",
  "250+ гайдов по маршрутам мира",
  "н/д (нишевый лидер сегмента)",
  "Краудсорс-комментарии к точкам (вода, стоянки, состояние тропы) на длинных маршрутах",
  "Навигация по длинному треку, планирование точек докупки/ночёвок"],
 ["Gaia GPS", "США; бэккантри-навигация",
  "Freemium-подписка; интеграция с Outside+",
  "Premium ~$40–60/год; с Outside+ ~$90–100/год",
  "часть экосистемы Outside Inc.",
  "н/д (входит в Outside)",
  "Слои топо-карт и спутника, оффлайн-навигация вне троп",
  "Бэккантри-навигация, оффлайн топо, планирование вне маршрутов"],
 ["Wikiloc", "Испания / глобально; UGC-маршруты",
  "Freemium; дешёвая годовая подписка",
  "Premium ~€9.99/год",
  "11+ млн участников, 40+ млн маршрутов",
  "н/д",
  "Гигантская база пользовательских маршрутов (UGC) с треками",
  "Поиск чужих треков, выгрузка GPX, навигация по записанному маршруту"],
 ["Outdooractive", "DACH/Альпы; туризм + офиц. контент",
  "Freemium-подписка Pro/Pro+",
  "Pro $34/год; Pro+ $68/год",
  "лидер DACH-региона",
  "н/д",
  "Официальный контент турбордов регионов + планировщик",
  "Планирование походов в Альпах, оффлайн-карты, гид по региону"],
 ["Buen Camino", "Испания; ниша Camino de Santiago",
  "Дешёвая подписка (сейчас временно free)",
  "€8/год (2 года бесплатно)",
  "1+ млн загрузок (≈780 тыс.), ~540 загр./день",
  "низкая (нишевый контент-проект)",
  "Глубочайший контент по одному маршруту: этапы, ночлеги, алерты + AI-ассистент",
  "Планирование этапов паломничества, бронь жилья, оповещения по пути"],
 ["Camino Ninja", "Испания; ниша Camino de Santiago",
  "Полностью бесплатно, без рекламы (донаты)",
  "Free",
  "100–210 тыс. загрузок",
  "нет (донаты)",
  "Бесплатная оффлайн-инфа по ночлегам и маршруту, анонимно",
  "Навигация по Camino, выбор этапа, сохранение ночлегов"],
 ["PeakVisor", "Глобально; идентификация вершин",
  "Подписка + lifetime",
  "$49.99/год или $199 пожизненно",
  "нишевый",
  "н/д",
  "AR-распознавание вершин и 3D-рельеф",
  "Определить вершины с камеры, изучить 3D-панораму гор"],
 ["Organic Maps", "Глобально; оффлайн OSM-карты",
  "Бесплатно (open-source, донаты)",
  "Free",
  "млн+ загрузок",
  "нет (донаты/гранты)",
  "Бесплатные приватные оффлайн-карты на OpenStreetMap",
  "Оффлайн-навигация без интернета, базовые тропы и POI"],
]
r = hr + 1
for row in competitors:
    for i, v in enumerate(row, 1):
        ws.cell(row=r, column=i, value=v)
    r += 1
apply_grid(ws, hr, r - 1, 1, len(headers))

widths = [20, 26, 30, 32, 26, 22, 40, 42]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = w
for rr in range(hr + 1, r):
    ws.row_dimensions[rr].height = 78

# =====================================================================
# Лист 2: Юнит-экономика (модель)
# =====================================================================
ue = wb.create_sheet("Юнит-экономика")
ue["A1"] = "Юнит-экономика · модель для сервиса подготовки к походам"
ue["A1"].font = TITLE_FONT
ue["A2"] = "Жёлтые ячейки — допущения (меняйте их). Зелёные — расчёт по формулам. Бенчмарки взяты из RevenueCat / отраслевых данных."
ue["A2"].font = NOTE_FONT

# Блок A: B2C freemium через app store
ue["A4"] = "A. B2C freemium (органические загрузки из стора)"
ue["A4"].font = Font(bold=True, size=12, color="1F4E5F")
rows_a = [
 ("Загрузки в месяц", 5000, "шт", "допущение (маркетинг + органика)"),
 ("Download → trial start", 0.067, "доля", "медиана Health&Fitness (RevenueCat) 6.7%"),
 ("Trial → paid", 0.40, "доля", "медиана H&F 39.9%"),
 ("Цена подписки (год)", 1490, "₽/год", "допущение (≈€10–15, RU-цена)"),
 ("Комиссия стора", 0.30, "доля", "App Store/Google Play (1-й год)"),
 ("Срок жизни платящего", 1.6, "лет", "сезонный продукт, допущение"),
 ("CAC платящего (платный трафик)", 900, "₽", "допущение"),
]
hr2 = 5
ue.cell(row=hr2, column=1, value="Параметр")
ue.cell(row=hr2, column=2, value="Значение")
ue.cell(row=hr2, column=3, value="Ед.")
ue.cell(row=hr2, column=4, value="Комментарий / источник")
style_header(ue, hr2, 4)
r = hr2 + 1
ref = {}
for name, val, unit, comm in rows_a:
    ue.cell(row=r, column=1, value=name)
    c = ue.cell(row=r, column=2, value=val)
    c.fill = ASSUMP_FILL
    if unit == "доля":
        c.number_format = "0.0%"
    ue.cell(row=r, column=3, value=unit)
    ue.cell(row=r, column=4, value=comm)
    ref[name] = f"B{r}"
    r += 1

# расчётные строки
calc_start = r
def add_calc(name, formula, unit, fmt="#,##0"):
    global r
    ue.cell(row=r, column=1, value=name)
    c = ue.cell(row=r, column=2, value=formula)
    c.fill = RESULT_FILL
    c.number_format = fmt
    ue.cell(row=r, column=3, value=unit)
    r += 1
    return f"B{r-1}"

trials = add_calc("Trial-старты / мес", f"={ref['Загрузки в месяц']}*{ref['Download → trial start']}", "шт")
newpaid = add_calc("Новые платящие / мес", f"={trials}*{ref['Trial → paid']}", "шт")
arppu_net = add_calc("Чистый ARPPU (год)", f"={ref['Цена подписки (год)']}*(1-{ref['Комиссия стора']})", "₽", "#,##0")
ltv = add_calc("LTV платящего", f"={arppu_net}*{ref['Срок жизни платящего']}", "₽", "#,##0")
ltvcac = add_calc("LTV / CAC", f"={ltv}/{ref['CAC платящего (платный трафик)']}", "x", "0.00")
mrr_add = add_calc("Прирост выручки/мес (net)", f"={newpaid}*{arppu_net}/12", "₽/мес", "#,##0")
ue.cell(row=r, column=1, value="Download → paid (итог)")
cc = ue.cell(row=r, column=2, value=f"={ref['Download → trial start']}*{ref['Trial → paid']}")
cc.fill = RESULT_FILL; cc.number_format = "0.0%"
ue.cell(row=r, column=3, value="доля")
ue.cell(row=r, column=4, value="бенчмарк EMEA ~4.4%, NA ~9.4%")
r += 1

apply_grid(ue, hr2, r - 1, 1, 4)

# Блок B: модель «приглашён гидом» (высокий intent)
r += 1
ue.cell(row=r, column=1, value="B. Сценарий «участник приглашён гидом по ссылке» (высокий intent)")
ue.cell(row=r, column=1).font = Font(bold=True, size=12, color="1F4E5F")
r += 1
hb = r
ue.cell(row=hb, column=1, value="Параметр"); ue.cell(row=hb, column=2, value="Значение")
ue.cell(row=hb, column=3, value="Ед."); ue.cell(row=hb, column=4, value="Комментарий")
style_header(ue, hb, 4)
r += 1
rows_b = [
 ("Походов в месяц (B2B-гиды)", 30, "шт", "допущение"),
 ("Средний размер группы", 10, "чел", "из вводных (Камчатка)"),
 ("Доля участников → актив. в приложении", 0.7, "доля", "высокий intent (приглашение гида)"),
 ("Конверсия актив. → платящий", 0.25, "доля", "выше стора: продукт релевантен здесь и сейчас"),
 ("Цена подписки (год)", 1490, "₽/год", "= как в блоке A"),
 ("B2B-плата с гида за поход", 3000, "₽/поход", "допущение (доступ к про-функциям группы)"),
]
refb = {}
for name, val, unit, comm in rows_b:
    ue.cell(row=r, column=1, value=name)
    c = ue.cell(row=r, column=2, value=val); c.fill = ASSUMP_FILL
    if unit == "доля": c.number_format = "0.0%"
    ue.cell(row=r, column=3, value=unit); ue.cell(row=r, column=4, value=comm)
    refb[name] = f"B{r}"; r += 1
participants = add_calc("Участников / мес", f"={refb['Походов в месяц (B2B-гиды)']}*{refb['Средний размер группы']}", "чел")
active = add_calc("Активных участников / мес", f"={participants}*{refb['Доля участников → актив. в приложении']}", "чел")
paidb = add_calc("Новые платящие B2C / мес", f"={active}*{refb['Конверсия актив. → платящий']}", "чел")
b2c_rev = add_calc("Выручка B2C/мес (net 70%)", f"={paidb}*{refb['Цена подписки (год)']}*0.7/12", "₽/мес")
b2b_rev = add_calc("Выручка B2B/мес", f"={refb['Походов в месяц (B2B-гиди)'] if False else refb['Походов в месяц (B2B-гиды)']}*{refb['B2B-плата с гида за поход']}", "₽/мес")
total_rev = add_calc("Итого выручка/мес (B2B+B2C)", f"={b2c_rev}+{b2b_rev}", "₽/мес")
apply_grid(ue, hb, r - 1, 1, 4)

ue.column_dimensions["A"].width = 34
ue.column_dimensions["B"].width = 14
ue.column_dimensions["C"].width = 10
ue.column_dimensions["D"].width = 46

# =====================================================================
# Лист 3: Способы монетизации
# =====================================================================
mz = wb.create_sheet("Монетизация")
mz["A1"] = "Способы монетизации · сравнение и применимость к нашему продукту"
mz["A1"].font = TITLE_FONT
heads = ["Способ", "Кто использует (пример)", "Как работает", "Плюсы", "Минусы / риски", "Применимость к нам (1-5)"]
hr3 = 3
for i, h in enumerate(heads, 1):
    mz.cell(row=hr3, column=i, value=h)
style_header(mz, hr3, len(heads))
mon = [
 ["Freemium-подписка B2C", "AllTrails, Komoot, Gaia", "Бесплатное ядро, платные про-функции (оффлайн, карты, алерты)", "Предсказуемый MRR, масштабируется", "Нужен большой трафик и низкий churn", "5 — ядро модели"],
 ["B2B / SaaS для гидов и тур-команд", "(пробел на рынке)", "Гид платит за поход/место/подписку за про-инструменты группы", "Высокий intent, B2B-чеки, низкий CAC через гида", "Нужны продажи, мало гидов на рынке", "5 — наш дифференциатор"],
 ["Партнёрка по билетам", "тревел-агрегаторы", "Дип-линки/комиссия с Aviasales и т.п. при покупке билета", "Монетизация без своей подписки, попадает в боль из вводных", "Зависимость от партнёра, низкая ставка", "4"],
 ["Разовая покупка гайда/маршрута", "FarOut, Komoot (регионы)", "Платный доступ к конкретному маршруту навсегда", "Нет порога подписки, импульсная покупка", "Не даёт recurring-выручки", "3"],
 ["Маркетплейс / комиссия со снаряжения", "—", "Рекомендации снаряжения из чек-листа → партнёрские ссылки/магазин", "Прямо из киллер-фичи (рекомендации экипировки)", "Логистика, низкая маржа, доверие", "4"],
 ["White-label для тур-операторов", "Outdooractive (B2B)", "Брендированная версия для тур-компании", "Крупные чеки, удержание B2B", "Долгий цикл сделки, кастом", "3"],
 ["Реклама", "бесплатные апсы", "Баннеры/промо брендов снаряжения", "Монетизация бесплатных юзеров", "Портит UX, мало трафика на старте", "2"],
 ["Донаты / freemium-добрая воля", "Camino Ninja, Organic Maps", "Добровольные платежи", "Лояльность, дешёвый старт", "Не бизнес-модель для роста", "1"],
]
r = hr3 + 1
for row in mon:
    for i, v in enumerate(row, 1):
        mz.cell(row=r, column=i, value=v)
    r += 1
apply_grid(mz, hr3, r - 1, 1, len(heads))
wmz = [28, 24, 40, 30, 32, 22]
for i, w in enumerate(wmz, 1):
    mz.column_dimensions[get_column_letter(i)].width = w
for rr in range(hr3 + 1, r):
    mz.row_dimensions[rr].height = 60

# =====================================================================
# Лист 4: Киллер-фичи и сценарии (свод)
# =====================================================================
kf = wb.create_sheet("Киллер-фичи и сценарии")
kf["A1"] = "Свод: киллер-фичи и частотные сценарии → что брать нам"
kf["A1"].font = TITLE_FONT
heads = ["Проект", "Киллер-фича", "Частотный сценарий", "Забираем себе?"]
hr4 = 3
for i, h in enumerate(heads, 1):
    kf.cell(row=hr4, column=i, value=h)
style_header(kf, hr4, len(heads))
kfd = [
 ["AllTrails", "AI Smart Routes + отзывы сообщества", "Найти и выбрать тропу по фильтрам", "Частично (генерация/описание маршрута гидом)"],
 ["Komoot", "Синк маршрута на GPS-устройства, мультиспорт", "Спланировал → выгрузил на часы/навигатор", "Позже (экспорт GPX)"],
 ["FarOut", "Краудсорс-комментарии к точкам маршрута (вода/стоянки)", "Идёт по треку, читает заметки на точках", "ДА — точки интереса с заметками = наш п.3"],
 ["Gaia GPS", "Оффлайн топо-слои", "Навигация вне зоны связи", "ДА — оффлайн-карта маршрута"],
 ["Wikiloc", "Гигантская база UGC-треков", "Скачать чужой GPX-трек", "Позже (UGC-маршруты)"],
 ["Buen Camino", "Глубокий контент по одному маршруту + AI", "Планирование этапов и ночлегов", "ДА — модель «глубоко по одному походу» = наш кейс"],
 ["Camino Ninja", "Бесплатная оффлайн-инфа, низкий порог", "Зашёл без регистрации, всё работает", "ДА — доступ по ссылке, низкий порог (из вводных)"],
 ["—", "Совместный чек-лист снаряжения с прогрессом группы", "Группа собирается, гид видит готовность", "ДА — это НАШ дифференциатор (нет у конкурентов)"],
 ["—", "Подбор билетов из города участника к точке сбора", "Поймать дешёвые билеты по алерту", "ДА — боль из вводных, нет у трекинг-апсов"],
]
r = hr4 + 1
for row in kfd:
    for i, v in enumerate(row, 1):
        kf.cell(row=r, column=i, value=v)
    # подсветить наши строки
    if row[3].startswith("ДА"):
        for i in range(1, 5):
            kf.cell(row=r, column=i).fill = RESULT_FILL
    r += 1
apply_grid(kf, hr4, r - 1, 1, len(heads))
for i, w in enumerate([18, 42, 38, 40], 1):
    kf.column_dimensions[get_column_letter(i)].width = w
for rr in range(hr4 + 1, r):
    kf.row_dimensions[rr].height = 42

# =====================================================================
# Лист 5: Источники
# =====================================================================
src = wb.create_sheet("Источники")
src["A1"] = "Источники (открытые данные, июнь 2026)"
src["A1"].font = TITLE_FONT
sources = [
 "AllTrails Peak $80/год, AI Smart Routes — TechCrunch, 2025-05-12",
 "AllTrails 80M+ юзеров, 1M+ платящих, ARR — RevenueCat / GetLatka / Appfigures",
 "Komoot регионы $3.99/$8.99/$29.99, Premium €59.99, 45M юзеров, покупка Bending Spoons — DC Rainmaker, the5krunner, 2025",
 "FarOut $15/мес, $12 сезон, $96/год, 250+ гайдов — The Trek, faroutguides.com",
 "Gaia GPS Premium ~$40–60, Outside+ ~$90–100 — help.gaiagps.com",
 "Wikiloc Premium €9.99/год, 11M+ участников, 40M+ маршрутов — открытые источники",
 "Outdooractive Pro $34 / Pro+ $68 — открытые источники",
 "Buen Camino €8/год, 1M+ загрузок, AI — Google Play / appbrain",
 "Camino Ninja бесплатно, 100–210K загрузок — Google Play / App Store",
 "PeakVisor $49.99/год или $199 lifetime — отраслевой обзор",
 "Бенчмарки конверсий: RevenueCat State of Subscription Apps 2024 (H&F: trial→paid 39.9%, download→trial 6.7%, download→paid NA 9.4% / EMEA 4.4%)",
 "Рынок hiking apps: $1.8 млрд (2025) → $4.9 млрд (2034), CAGR 11.7% — Dataintelo",
 "Рынок туризма РФ: внутренний турпоток рекорд 2024 (лето 917 млрд ₽, +24% г/г), 44–46 млн орг. поездок — ATOR/РБК/BusinesStat",
]
for i, s in enumerate(sources, 3):
    src.cell(row=i, column=1, value="• " + s).alignment = WRAP
src.column_dimensions["A"].width = 120

wb.save("/Users/mikekitaev/Путешествие/02_Анализ_рынка.xlsx")
print("OK saved 02_Анализ_рынка.xlsx, sheets:", wb.sheetnames)
