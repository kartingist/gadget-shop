"""Seed catalog with 25 hardware & peripheral products across 5 categories."""

from __future__ import annotations

PRODUCTS: list[dict] = [
    # --- KEYBOARDS (5) ---
    {
        "id": "kb-01",
        "sku": "MDL-KB-7501",
        "name": "MODUL K75 CNC Mechanical",
        "category": "keyboards",
        "category_label": "Клавиатуры",
        "price_rub": 18900,
        "stock": 14,
        "short_description": "75% фрезерованный алюминий, gasket-mount, QMK/VIA.",
        "description": (
            "Компактная механическая клавиатура в корпусе из анодированного алюминия 6063. "
            "Многослойное шумопоглощение из силикона и поролона, горячая замена переключателей (Hot-Swap), "
            "поддержка открытой прошивки QMK/VIA и трёх режимов подключения."
        ),
        "image_url": "/images/products/kb-01.jpg",
        "specs": [
            {"key": "Формат", "value": "75% (84 клавиши)"},
            {"key": "Свитчи", "value": "Gateron Oil King Linear"},
            {"key": "Корпус", "value": "CNC Алюминий 6063"},
            {"key": "Интерфейс", "value": "USB-C / 2.4 GHz / BT 5.1"},
        ],
        "badge": "SERIES 01",
    },
    {
        "id": "kb-02",
        "sku": "MDL-KB-6002",
        "name": "KRON 60 Low-Profile",
        "category": "keyboards",
        "category_label": "Клавиатуры",
        "price_rub": 12400,
        "stock": 22,
        "short_description": "Ультратонкая 60% механика на свитчах Kailh Choc V2.",
        "description": (
            "Дорожная низкопрофильная клавиатура толщиной 14.5 мм. "
            "Магнитная подставка с углом наклона 4° и 8°, PBT-кейкапы двойного литья "
            "и до 140 часов работы без подсветки."
        ),
        "image_url": "/images/products/kb-02.jpg",
        "specs": [
            {"key": "Формат", "value": "60% Low-Profile"},
            {"key": "Свитчи", "value": "Kailh Choc V2 Brown"},
            {"key": "Толщина", "value": "14.5 мм"},
            {"key": "АКБ", "value": "2500 мАч"},
        ],
        "badge": "",
    },
    {
        "id": "kb-03",
        "sku": "MDL-KB-4003",
        "name": "MONO Ortho Split 48",
        "category": "keyboards",
        "category_label": "Клавиатуры",
        "price_rub": 21500,
        "stock": 7,
        "short_description": "Раздельная ортолинейная клавиатура для эргономичной печати.",
        "description": (
            "Две независимые половинки, соединённые витым TRRS-кабелем, с двумя энкодерами ALPS "
            "и OLED-дисплеями состояния слоёв. Позволяет настроить угол разведения рук под плечи."
        ),
        "image_url": "/images/products/kb-03.jpg",
        "specs": [
            {"key": "Раскладка", "value": "Ortholinear Split 48"},
            {"key": "Энкодеры", "value": "2x ALPS EC11"},
            {"key": "Прошивка", "value": "ZMK / QMK"},
            {"key": "Дисплеи", "value": "2x OLED 128x32"},
        ],
        "badge": "LIMITED",
    },
    {
        "id": "kb-04",
        "sku": "MDL-KB-0904",
        "name": "DIAL-9 Macro Pad",
        "category": "keyboards",
        "category_label": "Клавиатуры",
        "price_rub": 6800,
        "stock": 31,
        "short_description": "Программируемый макропад с 9 клавишами и тяжёлой ручкой.",
        "description": (
            "Латунное утяжелённое основание весом 480 г, 40-мм алюминиевый энкодер для таймлайна "
            "и громкости, 9 клавиш с Hot-Swap и мгновенным переключением профилей под Figma, DaVinci и IDE."
        ),
        "image_url": "/images/products/kb-04.jpg",
        "specs": [
            {"key": "Клавиши", "value": "9x Hot-Swap MX"},
            {"key": "Ручка", "value": "40 мм CNC Алюминий"},
            {"key": "Вес", "value": "480 г"},
            {"key": "Подключение", "value": "USB-C"},
        ],
        "badge": "",
    },
    {
        "id": "kb-05",
        "sku": "MDL-KC-1325",
        "name": "RAMS PBT Keycap Set",
        "category": "keyboards",
        "category_label": "Клавиатуры",
        "price_rub": 4900,
        "stock": 19,
        "short_description": "Набор 132 PBT-кейкапов в индустриальной палитре (Кириллица).",
        "description": (
            "Толстостенные клавиши 1.6 мм из матового PBT-пластика с сублимационной печатью "
            "(dye-sub). Совместимы с раскладками 60%, 65%, 75%, TKL и 100%. "
            "Сдержанная серо-бежевая база и акцентные оранжевые модификаторы."
        ),
        "image_url": "/images/products/kb-05.jpg",
        "specs": [
            {"key": "Профиль", "value": "Cherry"},
            {"key": "Материал", "value": "PBT 1.6 мм"},
            {"key": "Легенды", "value": "EN + RU (Dye-Sub)"},
            {"key": "Количество", "value": "132 клавиши"},
        ],
        "badge": "",
    },
    # --- AUDIO (5) ---
    {
        "id": "au-01",
        "sku": "MDL-AU-3001",
        "name": "REF-300 Studio Open-Back",
        "category": "audio",
        "category_label": "Аудио",
        "price_rub": 24900,
        "stock": 9,
        "short_description": "Открытые планарно-магнитные наушники для сведения и мастеринга.",
        "description": (
            "Ультратонкая диафрагма 2 мкм с неодимовыми магнитами N52 обеспечивает линейную АЧХ "
            "от 10 Гц до 45 кГц. Съёмный балансный кабель 4.4 мм и велюровые амбушюры с памятью формы."
        ),
        "image_url": "/images/products/au-01.jpg",
        "specs": [
            {"key": "Излучатель", "value": "Планарный 100 мм"},
            {"key": "Импеданс", "value": "32 Ом"},
            {"key": "Частоты", "value": "10 Гц – 45 кГц"},
            {"key": "Кабель", "value": "3.5 мм + 4.4 мм Pentaconn"},
        ],
        "badge": "STUDIO",
    },
    {
        "id": "au-02",
        "sku": "MDL-AU-0202",
        "name": "DAC-02 Desktop Amp",
        "category": "audio",
        "category_label": "Аудио",
        "price_rub": 16200,
        "stock": 12,
        "short_description": "Настольный ЦАП и усилитель класса A на чипе ESS Sabre.",
        "description": (
            "Балансный настольный ЦАП/усилитель с дискретным ступенчатым регулятором громкости, "
            "поддержкой PCM 32-bit/768kHz и DSD512. Мощность до 2100 мВт на 32 Ом раскачает любые наушники."
        ),
        "image_url": "/images/products/au-02.jpg",
        "specs": [
            {"key": "ЦАП", "value": "ESS ES9039Q2M"},
            {"key": "Выходы", "value": "6.35 мм + 4.4 мм Bal"},
            {"key": "Мощность", "value": "2100 мВт @ 32 Ом"},
            {"key": "Входы", "value": "USB-C / Coax / Optical"},
        ],
        "badge": "",
    },
    {
        "id": "au-03",
        "sku": "MDL-AU-0703",
        "name": "POD-7 Dynamic Mic",
        "category": "audio",
        "category_label": "Аудио",
        "price_rub": 11800,
        "stock": 17,
        "short_description": "Кардиоидный динамический микрофон с выходом XLR и USB-C.",
        "description": (
            "Вещательный динамический микрофон с встроенным поп-фильтром и предусилителем +28 дБ "
            "при подключении по USB-C. Отсекает шум клавиатуры и реверберацию неподготовленной комнаты."
        ),
        "image_url": "/images/products/au-03.jpg",
        "specs": [
            {"key": "Капсюль", "value": "Динамический, кардиоида"},
            {"key": "Интерфейс", "value": "XLR + USB-C (24/96)"},
            {"key": "Мониторинг", "value": "Zero-latency 3.5 мм"},
            {"key": "Корпус", "value": "Литой цинковый сплав"},
        ],
        "badge": "",
    },
    {
        "id": "au-04",
        "sku": "MDL-AU-1104",
        "name": "IEM-2 Dual Driver Monitor",
        "category": "audio",
        "category_label": "Аудио",
        "price_rub": 8900,
        "stock": 25,
        "short_description": "Внутриканальные мониторы с гибридной схемой 1DD + 1BA.",
        "description": (
            "Корпуса из матированной смолы с металлической лицевой панелью и заушной посадкой. "
            "Разъём 2-pin 0.78 мм, посеребрённый плетёный кабель и 6 пар силиконовых и пенных насадок."
        ),
        "image_url": "/images/products/au-04.jpg",
        "specs": [
            {"key": "Драйверы", "value": "10 мм DD + Knowles BA"},
            {"key": "Коннектор", "value": "2-pin 0.78 мм"},
            {"key": "Чувствительность", "value": "108 дБ/мВт"},
            {"key": "Изоляция", "value": "до -26 дБ"},
        ],
        "badge": "",
    },
    {
        "id": "au-05",
        "sku": "MDL-AU-0405",
        "name": "NEAR-4 Active Monitors (Pair)",
        "category": "audio",
        "category_label": "Аудио",
        "price_rub": 29500,
        "stock": 6,
        "short_description": "Пара компактных студийных мониторов ближнего поля 2x45 Вт.",
        "description": (
            "4-дюймовые кевларовые вуферы и шёлковые твитеры с рупором, DSP-коррекция помещения "
            "на задней панели и балансные входы TRS + RCA. Идеальный масштаб для рабочего стола."
        ),
        "image_url": "/images/products/au-05.jpg",
        "specs": [
            {"key": "Мощность", "value": "90 Вт RMS (Class D)"},
            {"key": "Вуфер", "value": "4\" Kevlar"},
            {"key": "Частоты", "value": "52 Гц – 24 кГц"},
            {"key": "Входы", "value": "TRS Bal / RCA / BT 5.3"},
        ],
        "badge": "PAIR",
    },
    # --- INPUT (5) ---
    {
        "id": "in-01",
        "sku": "MDL-IN-4901",
        "name": "VEKTOR-49 Ultralight Mouse",
        "category": "input",
        "category_label": "Мыши и ввод",
        "price_rub": 8400,
        "stock": 28,
        "short_description": "Симметричная беспроводная мышь весом 49 г на сенсоре PAW3950.",
        "description": (
            "Корпус без перфорации с цепким матовым покрытием, оптические микрики Omron "
            "и ресивер 4000 Гц в комплекте. Глайды из чистого PTFE для минимального трения."
        ),
        "image_url": "/images/products/in-01.jpg",
        "specs": [
            {"key": "Сенсор", "value": "PixArt PAW3950 (30K DPI)"},
            {"key": "Вес", "value": "49 г"},
            {"key": "Опрос", "value": "до 4000 Гц (Dongle)"},
            {"key": "Автономность", "value": "до 75 ч"},
        ],
        "badge": "4K HZ",
    },
    {
        "id": "in-02",
        "sku": "MDL-IN-5502",
        "name": "ORBIT Precision Trackball",
        "category": "input",
        "category_label": "Мыши и ввод",
        "price_rub": 10900,
        "stock": 11,
        "short_description": "Настольный трекбол с 55-мм шаром на керамических подшипниках.",
        "description": (
            "Снимает нагрузку с запястья при длительной работе с кодом и CAD. "
            "Кольцо скролла вокруг шара, 6 переназначаемых кнопок и переключатель DPI 400/800/1600/3200."
        ),
        "image_url": "/images/products/in-02.jpg",
        "specs": [
            {"key": "Шар", "value": "55 мм, рубиновые опоры"},
            {"key": "Кнопки", "value": "6 программируемых"},
            {"key": "Питание", "value": "USB-C / 2.4 GHz / BT"},
            {"key": "Хват", "value": "Амбидекстр"},
        ],
        "badge": "",
    },
    {
        "id": "in-03",
        "sku": "MDL-IN-9003",
        "name": "GRID-900 Cordura Deskmat",
        "category": "input",
        "category_label": "Мыши и ввод",
        "price_rub": 3200,
        "stock": 40,
        "short_description": "Износостойкий коврик 900x400 мм из ткани Cordura с прошивкой.",
        "description": (
            "Водоотталкивающая поверхность Cordura обеспечивает быстрое и предсказуемое скольжение, "
            "а низкопрофильный шов ниже уровня ткани не натирает предплечье."
        ),
        "image_url": "/images/products/in-03.jpg",
        "specs": [
            {"key": "Размер", "value": "900 × 400 × 4 мм"},
            {"key": "Покрытие", "value": "Cordura Speed"},
            {"key": "Основа", "value": "Poron Slim"},
            {"key": "Край", "value": "Sub-surface stitch"},
        ],
        "badge": "",
    },
    {
        "id": "in-04",
        "sku": "MDL-IN-0604",
        "name": "AXIS Pen Tablet M",
        "category": "input",
        "category_label": "Мыши и ввод",
        "price_rub": 13600,
        "stock": 8,
        "short_description": "Графический планшет 10x6\" с пассивным пером (16K уровней).",
        "description": (
            "Алюминиевая задняя крышка, текстура рабочей поверхности под матовую бумагу "
            "и поддержка наклона пера до 60°. Совместим с Linux, macOS и Windows без проприетарного мусора."
        ),
        "image_url": "/images/products/in-04.jpg",
        "specs": [
            {"key": "Рабочая зона", "value": "254 × 159 мм"},
            {"key": "Нажатие", "value": "16 384 уровня"},
            {"key": "Опрос", "value": "300 PPS"},
            {"key": "Подключение", "value": "USB-C / BT 5.0"},
        ],
        "badge": "",
    },
    {
        "id": "in-05",
        "sku": "MDL-IN-0105",
        "name": "CAD-3D Space Controller",
        "category": "input",
        "category_label": "Мыши и ввод",
        "price_rub": 15400,
        "stock": 5,
        "short_description": "6-осевой контроллер навигации для Blender, Fusion 360 и Unreal.",
        "description": (
            "Тяжёлое стальное основание и оптический 6DoF-джойстик: вращение, панорамирование "
            "и зум одним движением пальцев левой руки."
        ),
        "image_url": "/images/products/in-05.jpg",
        "specs": [
            {"key": "Степени свободы", "value": "6DoF оптический"},
            {"key": "Вес", "value": "540 г"},
            {"key": "Кнопки", "value": "2 боковые функциональные"},
            {"key": "Подключение", "value": "USB-C"},
        ],
        "badge": "PRO",
    },
    # --- DISPLAY & DOCK (5) ---
    {
        "id": "dp-01",
        "sku": "MDL-DP-2701",
        "name": "FRAME 27\" 4K IPS-Black",
        "category": "display",
        "category_label": "Дисплеи и доки",
        "price_rub": 46900,
        "stock": 4,
        "short_description": "27-дюймовый 4K монитор с контрастом 2000:1 и хабом USB-C 90 Вт.",
        "description": (
            "Матрица IPS-Black с охватом 98% DCI-P3, заводской калибровкой Delta E < 1.5, "
            "встроенным KVM-переключателем и одним кабелем USB-C для видео и питания ноутбука."
        ),
        "image_url": "/images/products/dp-01.jpg",
        "specs": [
            {"key": "Диагональ", "value": "27\" 3840×2160 @ 60Hz"},
            {"key": "Матрица", "value": "IPS-Black 2000:1"},
            {"key": "Power Delivery", "value": "USB-C 90 Вт + KVM"},
            {"key": "Порты", "value": "DP 1.4, HDMI 2.1, RJ45"},
        ],
        "badge": "DELTA E <1.5",
    },
    {
        "id": "dp-02",
        "sku": "MDL-DP-1402",
        "name": "FIELD 14\" Portable OLED",
        "category": "display",
        "category_label": "Дисплеи и доки",
        "price_rub": 22900,
        "stock": 10,
        "short_description": "Мобильный 14-дюймовый 2.8K OLED-монитор 120 Гц в магниевом корпусе.",
        "description": (
            "Весит 590 г, питается от одного кабеля USB-C и раскрывается на встроенной металлической опоре. "
            "Идеальный второй экран для терминала, логов или монтажа в поездках."
        ),
        "image_url": "/images/products/dp-02.jpg",
        "specs": [
            {"key": "Панель", "value": "14\" OLED 2880×1800"},
            {"key": "Частота", "value": "120 Гц"},
            {"key": "Яркость", "value": "450 нит HDR"},
            {"key": "Вес", "value": "590 г"},
        ],
        "badge": "",
    },
    {
        "id": "dp-03",
        "sku": "MDL-DK-1803",
        "name": "TB4-18 Thunderbolt Dock",
        "category": "display",
        "category_label": "Дисплеи и доки",
        "price_rub": 19800,
        "stock": 13,
        "short_description": "Док-станция Thunderbolt 4 на 18 портов с 2.5G Ethernet.",
        "description": (
            "Оребрённый алюминиевый корпус с пассивным охлаждением, поддержка двух 4K60 мониторов "
            "или одного 8K30, слоты SD/microSD UHS-II и зарядка хоста до 98 Вт."
        ),
        "image_url": "/images/products/dp-03.jpg",
        "specs": [
            {"key": "Протокол", "value": "Thunderbolt 4 (40 Гбит/с)"},
            {"key": "Сеть", "value": "2.5GbE RJ45"},
            {"key": "Зарядка хоста", "value": "98 Вт PD"},
            {"key": "Кардридер", "value": "SD 4.0 UHS-II"},
        ],
        "badge": "",
    },
    {
        "id": "dp-04",
        "sku": "MDL-DK-0204",
        "name": "LIGHTBAR Desk Lamp Pro",
        "category": "display",
        "category_label": "Дисплеи и доки",
        "price_rub": 6400,
        "stock": 21,
        "short_description": "Асимметричная лампа на монитор с беспроводной шайбой.",
        "description": (
            "Освещает стол без бликов на экране (CRI > 97). "
            "Плавная регулировка температуры 2700K–6500K и яркости через тяжёлую настольную шайбу."
        ),
        "image_url": "/images/products/dp-04.jpg",
        "specs": [
            {"key": "Индекс CRI", "value": "Ra 97+"},
            {"key": "Температура", "value": "2700K – 6500K"},
            {"key": "Ширина", "value": "500 мм"},
            {"key": "Управление", "value": "2.4 GHz шайба"},
        ],
        "badge": "",
    },
    {
        "id": "dp-05",
        "sku": "MDL-DK-0105",
        "name": "COIL Braided USB4 Cable 1.2m",
        "category": "display",
        "category_label": "Дисплеи и доки",
        "price_rub": 2400,
        "stock": 54,
        "short_description": "Кабель USB4 Gen3 40 Гбит/с, PD 240 Вт в нейлоновой оплётке.",
        "description": (
            "Сертифицированный кабель с e-marker чипом для подключения 4K/8K мониторов, "
            "внешних NVMe-накопителей и быстрой зарядки до 240 Вт (EPR 48V/5A)."
        ),
        "image_url": "/images/products/dp-05.jpg",
        "specs": [
            {"key": "Скорость", "value": "40 Гбит/с (USB4 / TB4)"},
            {"key": "Мощность", "value": "240 Вт PD 3.1"},
            {"key": "Длина", "value": "1.2 м"},
            {"key": "Коннекторы", "value": "Алюминиевые корпуса"},
        ],
        "badge": "",
    },
    # --- POWER & TOOLS (5) ---
    {
        "id": "pw-01",
        "sku": "MDL-PW-1401",
        "name": "GAN-140 Matrix Charger",
        "category": "power",
        "category_label": "Питание и сервис",
        "price_rub": 7900,
        "stock": 26,
        "short_description": "Блок питания GaN 140 Вт с 3×USB-C, 1×USB-A и OLED-ваттметром.",
        "description": (
            "Встроенный экран показывает реальную мощность по каждому порту в ваттах. "
            "Динамическое распределение нагрузки без перегрева, поддержка PD 3.1 и PPS."
        ),
        "image_url": "/images/products/pw-01.jpg",
        "specs": [
            {"key": "Мощность", "value": "140 Вт суммарно"},
            {"key": "Порты", "value": "3×USB-C + 1×USB-A"},
            {"key": "Телеметрия", "value": "OLED Ваттметр"},
            {"key": "Вилка", "value": "EU съемная"},
        ],
        "badge": "GAN 3.1",
    },
    {
        "id": "pw-02",
        "sku": "MDL-PW-2702",
        "name": "CELL-27K Power Bank 100W",
        "category": "power",
        "category_label": "Питание и сервис",
        "price_rub": 9600,
        "stock": 18,
        "short_description": "Внешний аккумулятор 27 000 мАч (99.9 Вт·ч) с выходом 100 Вт.",
        "description": (
            "Проходит в ручную кладь любого самолёта. Заряжает MacBook Pro или ThinkPad на полной скорости, "
            "умеет работать в режиме сквозной зарядки (pass-through) как мини-ИБП для роутера."
        ),
        "image_url": "/images/products/pw-02.jpg",
        "specs": [
            {"key": "Ёмкость", "value": "27 000 мАч / 99.9 Вт·ч"},
            {"key": "Выход", "value": "100 Вт + 45 Вт USB-C"},
            {"key": "Зарядка", "value": "65 Вт за 1.7 ч"},
            {"key": "Корпус", "value": "Поликарбонат + Алюминий"},
        ],
        "badge": "FLIGHT SAFE",
    },
    {
        "id": "pw-03",
        "sku": "MDL-TL-1003",
        "name": "SOLDER-100 USB-C Iron",
        "category": "power",
        "category_label": "Питание и сервис",
        "price_rub": 5400,
        "stock": 15,
        "short_description": "Умный паяльник USB-C 100 Вт с PID-контролем и жалами T12/TS.",
        "description": (
            "Разогрев до 350°C за 6 секунд от любого PD-зарядника или повербанка. "
            "Датчик движения переводит жало в спящий режим, яркий OLED-экран, калибровка по 3 точкам."
        ),
        "image_url": "/images/products/pw-03.jpg",
        "specs": [
            {"key": "Мощность", "value": "до 100 Вт (PD 28V)"},
            {"key": "Температура", "value": "100°C – 450°C"},
            {"key": "Разогрев", "value": "6 сек до 350°C"},
            {"key": "Комплект", "value": "3 жала + подставка"},
        ],
        "badge": "",
    },
    {
        "id": "pw-04",
        "sku": "MDL-TL-0644",
        "name": "BIT-64 Precision Driver Kit",
        "category": "power",
        "category_label": "Питание и сервис",
        "price_rub": 3900,
        "stock": 34,
        "short_description": "Набор из 64 прецизионных бит из стали S2 и алюминиевой отвёртки.",
        "description": (
            "Магнитный пенал с подпружиненным лотком, вращающийся упор на подшипнике, "
            "биты Torx, Pentalobe, Tri-point и Hex для ремонта ноутбуков, клавиатур и смартфонов."
        ),
        "image_url": "/images/products/pw-04.jpg",
        "specs": [
            {"key": "Биты", "value": "64 шт, сталь S2 (60 HRC)"},
            {"key": "Рукоятка", "value": "Анодированный алюминий"},
            {"key": "Подшипник", "value": "Керамический упор"},
            {"key": "Кейс", "value": "Магнитный ALU"},
        ],
        "badge": "",
    },
    {
        "id": "pw-05",
        "sku": "MDL-PW-0205",
        "name": "NVME-20G Enclosure",
        "category": "power",
        "category_label": "Питание и сервис",
        "price_rub": 4200,
        "stock": 23,
        "short_description": "Внешний бокс для M.2 NVMe SSD 20 Гбит/с с радиатором.",
        "description": (
            "Безинструментальная установка накопителей 2230/2242/2260/2280. "
            "Контроллер ASM2364 выдает до 2100 МБ/с, термопрокладка отводит тепло на ребристый корпус."
        ),
        "image_url": "/images/products/pw-05.jpg",
        "specs": [
            {"key": "Интерфейс", "value": "USB 3.2 Gen2x2 (20 Gbps)"},
            {"key": "Форм-фактор", "value": "M.2 NVMe 2230–2280"},
            {"key": "Чипсет", "value": "ASMedia ASM2364"},
            {"key": "Охлаждение", "value": "CNC радиатор + термопад"},
        ],
        "badge": "",
    },
]
