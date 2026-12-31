# Data Sources and Default Buffers

Use this reference to map corridors, query live fares and schedules, and apply realistic hidden costs across all transport modes. Pair with `references/alternative-modes.md` for routing mechanics and pitfalls.

## 0. Map & Corridor Pre-Check (Do This First)

- **Tools**: Amap / Gaode Maps (高德地图), Baidu Maps (百度地图), or live web search for geographic coordinates, highway corridors, coastlines, newly opened rail/metro links, and road distances.
- **What to Verify**:
  - Straight-line and road distance between A and B (sets the recommended transfer budget and fuel-surcharge bracket check).
  - Whether B sits on or near a provincial border or major highway linking a neighboring hub to a farther county seat.
  - Whether direct rail makes a **U/V-shaped detour**, pointing to a **chord-cutting hub** reachable by road/station bus.
  - **Directional bus terminals** in each candidate hub city (search `<hub city> 汽车站 发往 <B's province/direction>`—do not assume the station beside the train station handles cross-provincial routes).
  - **Regional custom-bus ecosystem, neighboring + secondary passenger airport clusters, and ferry ports** (if coastal/island).

## 1. Live Data Sources by Transport Tier

### Aviation (Flights, LCCs & Passes)

- **Manual / Web Search**: Qunar (去哪儿), Ctrip (携程), Fliggy (飞猪) for low-fare calendars, 1-stop flights (`经停`), and hub combos; Umetrip (航旅纵横) for on-time performance, actual flight distance, and terminal details; **official airline apps & live-stream mini-programs** for online baggage add-ons, member days, savings cards, and **single-use/seasonal flight passes (`单次卡 / 次卡 / 随心飞`)**.
- **API / Programmatic**: VariFlight (飞常准), Amadeus API, Skyscanner API.
- **Live Hidden Costs to Verify**:
  - Current domestic airport construction fee + **current effective monthly fuel surcharge** (never hardcode an outdated rate; watch double taxes on split non-interline tickets).
  - Carrier-specific LCC baggage policy (verify carry-on dimensions/weight—especially for bulky winter coats on cold-climate trips).
  - **Actual road distance and taxi fare** on maps between airport and rail station/city center.
  - **First/last metro or airport-bus operating hours** for flights departing `< 08:30` or arriving `> 22:30`.
  - Also scan **`~2h`-rail non-capital passenger secondary airports** (skip cargo-only hubs).

### Rail (High-Speed / EMU / Regular / Slow Trains & Air-Rail)

- **Manual / Web Search**: **Railway 12306 (`铁路12306`)** is the sole authoritative source for live post-adjustment train numbers, official fares, seat classes, dynamic discounts, `空铁联运` bundles, `计次票/定期票`, `兑` points, `敬` senior discounts, `公益性慢火车` (`6xxx/7xxx/8xxx`), and official waitlists. Secondary lookup apps (e.g., Zhixing / Tieyou) may be used for transfer discovery only—never buy third-party speed-up packs (`加速包`).
- **Backup & Shared-Station Rules**: If a small airport's adjacent rail station has sparse late departures, check the **nearest mainline city rail station**. For regular-to-HSR transfers, **prefer hubs where both tiers share a single station** to avoid cross-city transfers. Only trust active passenger train prefixes (`G/D/C/Z/T/K/S` and numeric slow trains).

### Traditional & App-Based Custom / Station Buses (传统班车 / 站点巴士 / 定制客运小程序)

- **National & Aggregators**: `滴滴出行（站点巴士）`, `高德地图` (regional compliant coach/networked-passenger aggregators), `巴士管家 (Bus365)`, `畅途网 (Changtu)`, `携程/同程汽车票`, `巴巴快巴`, `帮邦行`, and `铁路 12306` custom-coach entries.
- **Regional Mini-Programs**: Dynamically search `<province/city> 定制客运 / 城际巴士 / 交运 / 站点巴士` on WeChat/Alipay to uncover local carriers serving A and B (do not restrict searches to previously seen brand names).
- **Dual-Tier Fare Check (Critical)**: Always record **both** the lowest promo/off-peak/advance-purchase tier with its trigger condition **and** the regular/walk-up/peak fare—never collapse them into a single station average.
- **Township Drop-off & Through-Bus Fallback (Critical)**: Online ticketing sites rarely list standalone township pages. When `<hub> -> <township>` returns empty:
  1. Search **`<hub city> <directional bus station> 到 <parent or farther county seat> 大巴`**.
  2. Search **`<hub city> 到 <county seat> 途经 OR 经过 <township>`** to confirm corridor pass-through.
  3. Intercity and cross-provincial coaches commonly allow drop-off at townships or highway exits along the route—use the parent-county fare as an upper-bound reference (label clearly) and advise confirming the stop with the ticket window or driver before boarding.
- **Chord-Cutting Fallback**: When direct rail loops around a provincial capital, search `<chord-cutting rail hub> 到 <B or target scenic area> 站点巴士 / 定制客运`.

### Carpools & One-Way / Repositioning Car Rentals (顺风车 / 顺风租车)

- **Carpools**: `滴滴顺风车`, `哈啰顺风车`, `嘀嗒出行`, `高德顺风车`. Verify seat-share vs. private fare, highway toll split, holiday surge/tipping fees, and luggage rules.
- **Rentals & Repositioning**: `一嗨租车`, `神州租车`, `哈啰租车`. Compare final checkout total (base + insurance + prep + drop-off fee) plus fuel/EV charging and tolls, divided by `passengers`.

### Ferries, Ro-Pax Ships & Train Ferries (轮渡 / 夜航客滚船)

- **Sources**: Official operator mini-programs (e.g., `渤海轮渡`, `来游吧官网`, `嗯噢哇`, `琼州海峡轮渡管家`), `12306 (汽车·船票)`, and major OTAs.
- **What to Verify Live**: Berth tier prices, **12306 linked rail+ferry discounts**, **offline ticket-window round-trip or seasonal promos** (may differ from online prices), **exact designated railway station for any free port shuttle** (do not mix up North/South/East/West stations), weather cancellation notices, and whether the sailing genuinely replaces a night of paid lodging.

### Last-Mile, Cross-City Transit & Non-Standard Transport

- **Standard Urban / Cross-City**: Amap / Gaode Maps (高德地图) and Baidu Maps (百度地图) for newly opened cross-province metros/suburban rail, inter-station city buses, **real road-distance taxi estimates**, and **first/last-train schedules**.
- **Non-Standard (Motorcycles, Local Tricycles, Scenic Carpools & Mandatory Park Shuttles)**: No centralized booking API exists for local rides. Search Xiaohongshu (小红书), Mafengwo (马蜂窝), or local travel Q&A for empirical reference rates; when B is a closed major scenic area, verify mandatory park-gate shuttle/transfer fees separately from city rail/bus fares and label estimates clearly.

## 2. Default Hidden Time Buffers

Use these defaults whenever exact transfer or check-in times are not provided:

- **Domestic Flight**: +120 min (check-in, security, boarding, luggage claim)
- **Ro-Pax Ferry / Overnight Ship**: +60 min (boarding, baggage/vehicle check, port exit)
- **High-Speed Rail / EMU**: +30 min (security check and platform entry)
- **Regular / Slow Train (K/T/Z/6xxx)**: +30 min
- **One-Way / Repositioning Car Rental**: +30 min (pickup inspection & return refueling check)
- **Intercity / County Bus**: +20 min
- **App-Based Station Bus / Carpool**: +15 to 20 min (multi-stop pickup variance)
- **Same-Station Rail Transfer**: +25 to 40 min
- **Cross-Station / Airport-to-Rail / Rail-to-Directional-Bus-Terminal Transfer**: +60 to 120 min (or actual city transit time + buffer; plus local transit fare)
- **Last-Mile Motorcycle / Rural Minibus**: +15 min wait buffer
- **Early-Morning (`< 08:30` Flight) / Late-Night (`> 22:30` Arrival) Transit Rule**: Confirm public transit operating hours before assigning a daytime metro/bus fare; if outside operating hours, switch to night taxi (real road distance) or add an overnight stay near the terminal.
