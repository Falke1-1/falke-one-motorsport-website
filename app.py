import base64
import io
import json
import streamlit as st
from PIL import Image
from data import BASE_DIR, IMAGE_DIR, PILOTS, SIMULATORS, SETUPS, SOCIAL_LINKS, TEAM_CREATED, ABOUT_TEXT, CARS, EVENTS

#  0. ФУНКЦИИ ДЛЯ КАРТИНОК
@st.cache_data
def get_image_path(image_name: str) -> str:
    """Возвращает путь к картинке из папки Images, если она существует."""
    img_path = IMAGE_DIR / image_name
    if img_path.exists():
        return str(img_path)
    return None

@st.cache_data(show_spinner=False)
def image_to_base64(image_name: str) -> str:
    """Кодирует картинку из Images в base64 data-URI; крупные растры сжимает до 1400px."""
    img_path = IMAGE_DIR / image_name
    if not img_path.exists():
        return ""
    with Image.open(img_path) as img:
        img.load()
        if max(img.size) > 1400:
            img.thumbnail((1400, 1400), Image.Resampling.LANCZOS)
            has_alpha = img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info)
            img = img.convert("RGBA" if has_alpha else "RGB")
            buffer = io.BytesIO()
            img.save(buffer, format="WEBP", quality=92, method=6)
            encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")
            return f"data:image/webp;base64,{encoded}"
    suffix = img_path.suffix.lower().lstrip(".")
    mime = "jpeg" if suffix in ("jpg", "jpeg") else suffix
    with open(img_path, "rb") as image_file:
        encoded = base64.b64encode(image_file.read()).decode("utf-8")
    return f"data:image/{mime};base64,{encoded}"

@st.cache_data(show_spinner=False)
def cropped_logo_base64(image_name: str) -> str:
    """Кодирует логотип в base64, предварительно обрезав прозрачные поля по getbbox."""
    img_path = IMAGE_DIR / image_name
    if not img_path.exists():
        return ""
    with Image.open(img_path) as img:
        img = img.convert("RGBA")
        bbox = img.getbbox()
        if bbox:
            img = img.crop(bbox)
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return f"data:image/png;base64,{encoded}"

#  Готовая миниатюра Porsche GT3 Cup (Images/porsche_btn.png) в base64 для кнопки сетапа
PORSCHE_BTN_IMG = f'<img class="porsche" src="{image_to_base64("porsche_btn.png")}" alt="" aria-hidden="true">'

#  Боковые колонны-баннеры F1Performance (обрезка прозрачных полей + base64)
F1_COLL_LOGO = cropped_logo_base64("F1Performance_coll.png")
SIDE_BANNERS_HTML = (
    f'<div class="side-banner side-banner-left"><div class="side-hatch">/////</div><div class="side-logo-wrap"><img class="side-logo" src="{F1_COLL_LOGO}" alt="F1Performance"></div><div class="side-hatch">/////</div></div>'
    f'<div class="side-banner side-banner-right"><div class="side-hatch">/////</div><div class="side-logo-wrap"><img class="side-logo" src="{F1_COLL_LOGO}" alt="F1Performance"></div><div class="side-hatch">/////</div></div>'
)

#  Единая разметка кнопки бесплатного сетапа с проезжающим Porsche GT3
SETUP_BUTTON_HTML = (
    '<div style="text-align:center;margin:30px 0;">'
    '<a href="{cm_link}" class="setup-btn" target="_blank" rel="noopener">'
    '<span class="trail"></span>'
    '{porsche}'
    '<span class="btn-label">Импортировать сетап через Content Manager</span>'
    '</a>'
    '</div>'
)

def setup_button(cm_link: str) -> str:
    """Возвращает HTML фирменной анимированной кнопки для бесплатного сетапа."""
    return SETUP_BUTTON_HTML.format(cm_link=cm_link, porsche=PORSCHE_BTN_IMG)

#  HTML-шаблон интерактивной карусели болидов (картинки передаются в base64)
CAROUSEL_HTML = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<style>
@import url('https://fonts.googleapis.com/css2?family=Special+Gothic+Expanded+One&family=Unbounded:wght@400;500;600;700;800&display=swap');
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: transparent; }
body { font-family: 'Unbounded', sans-serif; color: #e0e0e0; }
.carousel {
    position: relative; max-width: 980px; margin: 0 auto; padding: 12px 64px 0;
    display: flex; flex-direction: column; align-items: center;
}
.stage {
    position: relative; width: 100%; display: flex; justify-content: center; align-items: center;
    min-height: 380px;
}
.car-img {
    max-width: 100%; max-height: 400px; border-radius: 18px;
    border: 1px solid rgba(255, 215, 0, 0.35);
    box-shadow: 0 0 24px rgba(255, 215, 0, 0.12), 0 18px 40px rgba(0, 0, 0, 0.55);
    object-fit: contain; background: #0a0a0a;
}
.car-img.fade { animation: fadeIn .45s ease; }
@keyframes fadeIn {
    from { opacity: 0; transform: scale(.985) translateY(4px); }
    to { opacity: 1; transform: scale(1) translateY(0); }
}
.nav {
    position: absolute; top: 50%; transform: translateY(-50%);
    width: 52px; height: 52px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    background: rgba(10, 10, 10, 0.6); color: #ffd700; font-size: 20px;
    border: 1px solid rgba(255, 215, 0, 0.55);
    backdrop-filter: blur(8px); cursor: pointer;
    transition: all .3s ease; z-index: 5; user-select: none;
}
.nav:hover {
    background: rgba(255, 215, 0, 0.15);
    box-shadow: 0 0 16px rgba(255, 215, 0, 0.75), 0 0 36px rgba(255, 215, 0, 0.35);
    transform: translateY(-50%) scale(1.08);
}
.nav:active { transform: translateY(-50%) scale(0.96); }
.nav.prev { left: 0; }
.nav.next { right: 0; }
.caption {
    margin-top: 18px; width: 100%; max-width: 640px; text-align: center;
    background: rgba(20, 20, 20, 0.55);
    border: 1px solid rgba(255, 215, 0, 0.3); border-radius: 18px;
    padding: 16px 22px 14px; backdrop-filter: blur(10px);
    box-shadow: inset 0 0 22px rgba(255, 215, 0, 0.05);
}
.caption-title {
    font-family: 'Special Gothic Expanded One', 'Unbounded', sans-serif;
    font-weight: 700; font-size: 1.25rem; letter-spacing: 1px; color: #ffd700;
    text-transform: uppercase; line-height: 1.25;
}
.caption-sub { margin-top: 6px; font-size: .82rem; font-weight: 400; color: #b9b9b9; letter-spacing: .5px; }
.dots { display: flex; justify-content: center; gap: 10px; margin-top: 14px; }
.dot {
    width: 10px; height: 10px; border-radius: 50%; cursor: pointer;
    border: 1px solid rgba(255, 215, 0, 0.65); background: transparent;
    transition: all .3s ease; padding: 0;
}
.dot:hover { background: rgba(255, 215, 0, 0.35); }
.dot.active { background: #ffd700; box-shadow: 0 0 10px rgba(255, 215, 0, 0.9); transform: scale(1.15); }
@media (max-width: 640px) {
    .carousel { padding: 8px 44px 0; }
    .nav { width: 40px; height: 40px; font-size: 16px; }
    .stage { min-height: 240px; }
    .car-img { max-height: 240px; }
}
</style>
</head>
<body>
<div class="carousel">
    <div class="stage">
        <button class="nav prev" id="prev" aria-label="Предыдущий болид">&#9664;</button>
        <img class="car-img" id="car-img" src="" alt="" loading="lazy">
        <button class="nav next" id="next" aria-label="Следующий болид">&#9654;</button>
    </div>
    <div class="caption">
        <div class="caption-title" id="car-title"></div>
        <div class="caption-sub" id="car-subtitle"></div>
        <div class="dots" id="dots"></div>
    </div>
</div>
<script>
const cars = __SLIDES__;
let index = 0;
const img = document.getElementById('car-img');
const titleEl = document.getElementById('car-title');
const subEl = document.getElementById('car-subtitle');
const dotsEl = document.getElementById('dots');
const dots = cars.map((_, i) => {
    const d = document.createElement('button');
    d.className = 'dot';
    d.setAttribute('aria-label', 'Слайд ' + (i + 1));
    d.addEventListener('click', () => { index = i; render(); });
    dotsEl.appendChild(d);
    return d;
});
function render() {
    const car = cars[index];
    img.classList.remove('fade');
    void img.offsetWidth;
    img.src = car.src;
    img.alt = car.title;
    img.classList.add('fade');
    titleEl.textContent = car.title;
    subEl.textContent = car.subtitle;
    dots.forEach((d, i) => d.classList.toggle('active', i === index));
}
function go(delta) {
    index = (index + delta + cars.length) % cars.length;
    render();
}
document.getElementById('prev').addEventListener('click', () => go(-1));
document.getElementById('next').addEventListener('click', () => go(1));
document.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowLeft') go(-1);
    if (e.key === 'ArrowRight') go(1);
});
render();
</script>
</body>
</html>
"""

def build_car_carousel(slides: list) -> str:
    """Подставляет слайды в HTML-шаблон карусели болидов."""
    return CAROUSEL_HTML.replace("__SLIDES__", json.dumps(slides, ensure_ascii=False))

def build_event_card(event: dict) -> str:
    """Собирает компактную HTML-карточку события в одну строку без отступов."""
    photo = image_to_base64(event["image"])
    logo = image_to_base64(event["sponsor_logo"])
    results = ""
    for i, result in enumerate(event["results"]):
        style_attr = "" if i == 0 else ' style="margin-left:135px;margin-top:6px;"'
        results += (
            f'<div class="event-result-block"{style_attr}>'
            f'<div>{result["category"]}</div>'
            f'<div>Quali - {result["quali"]}</div>'
            f'<div>Race - {result["race"]}</div>'
            '</div>'
        )
    return (
        '<div class="event-card">'
        f'<div class="event-photo"><img src="{photo}" alt="{event["title"]}" loading="lazy"></div>'
        '<div class="event-glass event-title-glass">'
        f'<div class="event-title">{event["date"]} {event["title"]}</div>'
        f'<div class="event-classes">{event["classes"]}</div>'
        '</div>'
        f'<div class="event-logo"><img src="{logo}" alt="F1Performance" loading="lazy"></div>'
        '<div class="event-glass event-results-glass">'
        f'<div class="event-results-text">{results}</div>'
        '</div>'
        '</div>'
    )

# 1. НАСТРОЙКИ СТРАНИЦЫ
st.set_page_config(
    page_title="FALKE ONE MOTORSPORT | Sim Racing Team & F1Performance Setups",
    page_icon=Image.open("miniem.png"),
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Стиль
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Special+Gothic+Expanded+One&family=Unbounded:wght@400;500;600;700;800&display=swap');

    .stApp { background-color: #0a0a0a; color: #ffffff; }

    /* Заголовки и крупные акценты: латиница -> Special Gothic Expanded One, кириллица -> Unbounded */
    h1, h2, h3, h4, .accent {
        color: #ffd700 !important; text-align: center;
        font-family: 'Special Gothic Expanded One', 'Unbounded', sans-serif !important;
        font-weight: 800 !important; text-transform: uppercase; letter-spacing: 1px;
        line-height: 1.25 !important;
    }
    h1 { font-size: clamp(1.6rem, 4.5vw, 2.75rem) !important; }
    h2 { font-size: clamp(1.35rem, 3.5vw, 2.2rem) !important; }
    h3 { font-size: clamp(1.15rem, 3vw, 1.8rem) !important; }

    /* Основной текст, карточки и описания */
    p, .pilot-card, .pilot-name, .link-btn, .setup-btn, .btn-label {
        font-family: 'Unbounded', sans-serif;
    }
    p { font-size: 1.02em; line-height: 1.75; font-weight: 400; color: #e0e0e0; }

    .pilot-card {
        background-color: rgba(30, 30, 30, 0.4); border: 1px solid rgba(255, 215, 0, 0.3);
        border-radius: 20px; padding: 20px; margin-bottom: 15px; text-align: center;
        backdrop-filter: blur(10px); transition: transform 0.3s ease;
    }
    .pilot-card:hover { transform: translateY(-5px); border-color: #ffd700; }
    .pilot-nick {
        color: #ffd700; font-weight: 700; font-size: 1.15em; letter-spacing: 0.5px;
        font-family: 'Special Gothic Expanded One', 'Unbounded', sans-serif; text-transform: uppercase;
    }
    .pilot-name { color: #aaaaaa; font-size: 0.85em; margin-top: 6px; font-weight: 400; line-height: 1.5; }

    .link-btn {
        display: block; width: 100%; padding: 15px; margin: 12px 0;
        background-color: rgba(255, 215, 0, 0.05); color: #ffd700 !important; text-align: center;
        border-radius: 50px; font-weight: 600; font-family: 'Unbounded', sans-serif;
        font-size: 1em; letter-spacing: 0.5px; border: 2px solid #ffd700; transition: all 0.3s ease;
    }
    .link-btn:hover {
        background-color: #ffd700; color: #000000 !important;
        box-shadow: 0 0 20px rgba(255, 215, 0, 0.6); transform: translateY(-2px);
    }

    /* Убираем подчёркивание у всех кнопок-ссылок во всех состояниях */
    .link-btn, .link-btn:hover, .link-btn:focus, .link-btn:active, .link-btn:visited,
    .setup-btn, .setup-btn:hover, .setup-btn:focus, .setup-btn:active, .setup-btn:visited {
        text-decoration: none !important;
        border-bottom: none !important;
    }

    /* Фирменная анимированная кнопка бесплатного сетапа */
    .setup-btn {
        position: relative; overflow: hidden; isolation: isolate;
        display: inline-flex; align-items: center; justify-content: center;
        max-width: 520px; width: 100%; padding: 18px 26px; margin: 10px auto;
        color: #ffd700 !important; text-align: center;
        font-family: 'Unbounded', sans-serif; font-weight: 600; font-size: 0.95em; letter-spacing: 0.5px;
        border: 2px solid #ffd700; border-radius: 50px;
        background: linear-gradient(120deg, rgba(255, 215, 0, 0.07), rgba(10, 10, 10, 0.95));
        transition: box-shadow 0.35s ease, background 0.35s ease, transform 0.25s ease;
    }
    .setup-btn:hover {
        box-shadow: 0 0 18px rgba(255, 215, 0, 0.75), 0 0 44px rgba(255, 215, 0, 0.45), inset 0 0 24px rgba(255, 215, 0, 0.25);
        background: linear-gradient(120deg, rgba(255, 215, 0, 0.22), rgba(10, 10, 10, 0.75));
        transform: translateY(-2px);
    }
    .setup-btn .btn-label { position: relative; z-index: 3; }
    .setup-btn .porsche {
        position: absolute; left: -180px; top: 50%; height: 52px; width: auto;
        transform: translateY(-50%); opacity: 0; z-index: 2; pointer-events: none;
        filter: drop-shadow(0 0 6px rgba(255, 215, 0, 0.9)) brightness(1.15);
    }
    .setup-btn .trail {
        position: absolute; top: 50%; left: -180px; width: 170px; height: 30px;
        transform: translateY(-50%); border-radius: 50%;
        background: linear-gradient(90deg, rgba(255, 215, 0, 0), rgba(255, 215, 0, 0.75));
        filter: blur(8px); opacity: 0; z-index: 1; pointer-events: none;
    }
    /* Наведение: Porsche GT3 плавно проезжает слева направо */
    .setup-btn:hover .porsche {
        animation: porsche-drive 1.35s ease-in-out forwards;
    }
    .setup-btn:hover .trail {
        animation: trail-drive 1.35s ease-in-out forwards;
    }
    /* Нажатие: яркое золотое неоновое свечение */
    .setup-btn:active {
        border-color: #fff3a0;
        background: linear-gradient(120deg, rgba(255, 215, 0, 0.55), rgba(255, 215, 0, 0.18) 55%, rgba(10, 10, 10, 0.85));
        box-shadow: 0 0 22px rgba(255, 215, 0, 1), 0 0 60px rgba(255, 215, 0, 0.8), 0 0 110px rgba(255, 215, 0, 0.5), inset 0 0 36px rgba(255, 215, 0, 0.55);
        transform: translateY(-2px) scale(0.99);
    }
    @keyframes porsche-drive {
        0% { left: -180px; opacity: 0; }
        10% { opacity: 1; }
        85% { opacity: 1; }
        100% { left: 105%; opacity: 0; }
    }
    @keyframes trail-drive {
        0% { left: -180px; opacity: 0; }
        10% { opacity: 1; }
        85% { opacity: 0.7; }
        100% { left: 105%; opacity: 0; }
    }

    /* Карточка события / достижения */
    .event-card {
        position: relative; width: 680px; max-width: 100%; height: 255px;
        margin: 10px auto 30px; border-radius: 25px; overflow: hidden;
        background: linear-gradient(90deg, #0a0a0a 0%, #0a0a0a 18%, #ffd700 18.2%, #ffd700 100%);
        box-shadow: 0 18px 40px rgba(0, 0, 0, 0.45);
    }
    .event-photo {
        position: absolute; left: -2px; top: -2px; width: calc(32% + 2px); height: calc(100% + 4px);
        clip-path: polygon(0 0, 86% 0, 100% 100%, 0 100%); overflow: hidden; display: block;
    }
    .event-photo img { width: 100%; height: 100%; object-fit: cover; object-position: center; display: block; border: none; }
    .event-glass {
        position: absolute;
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.42) 0%, rgba(255, 255, 255, 0.14) 100%);
        backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.45);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.08);
    }
    .event-title-glass {
        left: 205px; top: 14px; width: fit-content; min-width: 340px; height: auto;
        border-radius: 50px; display: flex; flex-direction: column; justify-content: center;
        padding: 10px 26px; box-sizing: border-box; z-index: 2; white-space: nowrap;
    }
    .event-title, .event-classes {
        font-family: 'Special Gothic Expanded One', 'Unbounded', sans-serif;
        background: linear-gradient(90deg, #000000 0%, #FF9D00 100%);
        -webkit-background-clip: text; background-clip: text;
        -webkit-text-fill-color: transparent;
        filter: drop-shadow(0 2px 3px rgba(0, 0, 0, 0.22));
        white-space: nowrap; line-height: 1.1;
    }
    .event-title { font-size: 22px; font-weight: 700; }
    .event-classes { font-size: 19px; font-weight: 700; letter-spacing: 0.5px; }
    .event-logo {
        position: absolute; right: 9px; top: -6px; width: 105px; height: 105px;
        z-index: 3; display: flex; align-items: center; justify-content: center;
    }
    .event-logo img { width: 100%; height: 100%; object-fit: contain; }
    .event-results-glass {
        left: 226px; top: 92px; width: 322px; height: 148px; border-radius: 45px;
        padding: 10px 24px; box-sizing: border-box; z-index: 2;
    }
    .event-results-text {
        font-family: 'Special Gothic Expanded One', 'Unbounded', sans-serif;
        font-size: 17px; line-height: 1.22;
        background: linear-gradient(180deg, #000000 5%, #727272 100%);
        -webkit-background-clip: text; background-clip: text;
        -webkit-text-fill-color: transparent;
        filter: drop-shadow(0 2px 3px rgba(0, 0, 0, 0.22));
    }
    .event-result-block { white-space: nowrap; }
    @media (max-width: 640px) {
        .event-card { height: 400px; }
        .event-photo { width: 100%; height: 40%; clip-path: polygon(0 0, 100% 0, 100% 80%, 0 100%); }
        .event-title-glass { left: 5%; top: 16px; width: 90%; min-width: 0; height: 58px; padding: 0 18px; }
        .event-title { font-size: 18px; }
        .event-classes { font-size: 15px; }
        .event-logo { width: 60px; height: 60px; right: 10px; top: 84px; }
        .event-results-glass { left: 6%; top: 156px; width: 88%; height: auto; min-height: 170px; padding: 16px 20px; }
        .event-results-text { font-size: 15px; }
    }

    /* Боковые фиксированные колонны-баннеры F1Performance */
    .side-banner {
        position: fixed; top: 50%; transform: translateY(-50%); z-index: 50;
        width: 135px; height: min(740px, 82vh); border-radius: 10px; overflow: hidden;
        background: #0a0a0a; border: 3px solid #ffd700;
        box-shadow: 0 12px 36px rgba(0, 0, 0, 0.65), 0 0 22px rgba(255, 215, 0, 0.22);
        display: flex; flex-direction: column; align-items: center; justify-content: space-between;
        padding: 26px 0; box-sizing: border-box;
    }
    .side-banner-left { left: 64px; }
    .side-banner-right { right: 64px; }
    .side-hatch {
        font-family: 'Special Gothic Expanded One', 'Unbounded', sans-serif;
        font-size: clamp(17px, 2.75vh, 33px); line-height: 1; letter-spacing: clamp(2px, 0.4vh, 4px);
        font-weight: 900; width: 100%;
        display: flex; justify-content: center; align-items: center; text-align: center;
        color: rgba(255, 215, 0, 0.38); user-select: none; white-space: nowrap;
    }
    .side-banner-left .side-hatch:first-child { transform: translateY(23px) rotate(-90deg); }
    .side-banner-left .side-hatch:last-child { transform: translateY(-23px) rotate(-90deg); }
    .side-banner-right .side-hatch:first-child { transform: translateY(23px) rotate(90deg); }
    .side-banner-right .side-hatch:last-child { transform: translateY(-23px) rotate(90deg); }
    .side-logo-wrap {
        position: relative; flex: 1; width: 100%;
        display: flex; align-items: center; justify-content: center;
    }
    .side-logo { width: clamp(260px, 50vh, 480px); max-width: none !important; height: auto; flex-shrink: 0; display: block; }
    .side-banner-left .side-logo { transform: rotate(-90deg); }
    .side-banner-right .side-logo { transform: rotate(90deg); }
    @media (max-width: 1460px) {
        .side-banner { display: none !important; }
    }

    iframe[height="1"] { display: none !important; height: 0 !important; margin: 0 !important; padding: 0 !important; }

    .block-container { max-width: 1150px !important; margin: 0 auto !important; }
    </style>
""", unsafe_allow_html=True)

#  Боковые колонны-баннеры (фиксированные, скрываются на экранах < 1480px)
st.markdown(SIDE_BANNERS_HTML, unsafe_allow_html=True)

#  2. ГЛАВНЫЙ ЭКРАН
st.markdown("<h1>FALKE ONE MOTORSPORT</h1>", unsafe_allow_html=True)

emblem_path = get_image_path("emblem.png")
if emblem_path:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.image(emblem_path, width="stretch")
else:
    st.info("📸 Положи файл emblem.png в папку Images, чтобы увидеть эмблему!")

#  3. О КОМАНДЕ
st.markdown("---")
st.subheader("О КОМАНДЕ")
st.markdown(f"<p style='text-align: center; color: #888; margin-top: -10px; margin-bottom: 20px;'>{TEAM_CREATED}</p>", unsafe_allow_html=True)
st.markdown(ABOUT_TEXT)

#  4. НАШИ СИМУЛЯТОРЫ
st.markdown("---")
st.markdown("<h2>НАШИ СИМУЛЯТОРЫ</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #888; margin-top: -20px; margin-bottom: 20px;'>Объединяет пилотов всех популярных платформ</p>", unsafe_allow_html=True)

st.markdown("""
<div style="background-color: rgba(30, 30, 30, 0.4); border: 1px solid rgba(255, 215, 0, 0.3); border-radius: 20px; padding: 20px; text-align: center; margin-bottom: 20px;">
    <p style="font-size: 1.15em; color: #e0e0e0; margin: 0;">
        Мы не ограничиваем себя одной игрой. <b style="color: #ffd700;">FALKE ONE MOTORSPORT</b> - это сообщество пилотов, которые катают на всех топовых симуляторах:
    </p>
</div>
""", unsafe_allow_html=True)

#  Вывод симуляторов из data.py
cols_sim = st.columns(len(SIMULATORS))
for i, sim in enumerate(SIMULATORS):
    with cols_sim[i]:
        st.markdown(f"""
        <div class="pilot-card">
            <div class="pilot-nick">{sim['title']}</div>
        </div>
        """, unsafe_allow_html=True)
        img_path = get_image_path(sim["image"])
        if img_path:
            st.image(img_path, width="stretch")

st.markdown("""
<div style="background-color: rgba(30, 30, 30, 0.4); border: 1px solid rgba(255, 215, 0, 0.3); border-radius: 20px; padding: 20px; text-align: center; margin-top: 20px;">
    <p style="font-size: 1.1em; color: #e0e0e0; margin: 0;">Каждый пилот выбирает свой симулятор, но все мы - одна команда.</p>
</div>
""", unsafe_allow_html=True)

#  5. СОСТАВ (ПИЛОТЫ)
st.markdown("---")
st.markdown("<h2>Состав</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #888;'>Те, кто пишет историю команды</p>", unsafe_allow_html=True)

#  Вывод пилотов из data.py
cols = st.columns(2)
for i, pilot in enumerate(PILOTS):
    with cols[i % 2]: # Магически раскидывает: 0->col1, 1->col2, 2->col1, 3->col2
        st.markdown(f"""
        <div class="pilot-card">
            <div class="pilot-nick">{pilot['nick']}</div>
            <div class="pilot-name">{pilot['name']}</div>
            <div style="color: #ffd700; font-size: 0.8em; margin-top: 5px;">{pilot['role']}</div>
        </div>
        """, unsafe_allow_html=True)

#  6. НАША МАШИНА
st.markdown("---")
st.markdown("<h2>БОЛИДЫ</h2>", unsafe_allow_html=True)

#  Карусель болидов: картинки кодируются в base64, переключение мгновенное
car_slides = []
for car in CARS:
    src = image_to_base64(car["image"])
    if src:
        car_slides.append({"title": car["title"], "subtitle": car["subtitle"], "src": src})

if car_slides:
    st.iframe(build_car_carousel(car_slides), height=650)
else:
    st.info("📸 Положи фото болида в папку Images, чтобы увидеть карусель!")

#  7. НАШИ ДОСТИЖЕНИЯ / СОБЫТИЯ
st.markdown("---")
st.markdown("<h2>НАШИ ДОСТИЖЕНИЯ / СОБЫТИЯ</h2>", unsafe_allow_html=True)
for event in EVENTS:
    st.markdown(build_event_card(event), unsafe_allow_html=True)

#  8. F1PERFORMANCE
st.markdown("---")
st.markdown("<h2>F1PERFORMANCE</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #888; margin-top: -20px; margin-bottom: 20px;'>Инженерное бюро и техническая аналитика FALKE ONE MOTORSPORT</p>", unsafe_allow_html=True)

f1_path = get_image_path("f1performance.png")
if f1_path:
    st.image(f1_path, width="stretch")
else:
    st.info("📸 Положи файл f1performance.png в папку Images!")

st.markdown("""
<div style="background-color: rgba(30, 30, 30, 0.4); border: 1px solid rgba(255, 215, 0, 0.3); border-radius: 20px; padding: 30px; backdrop-filter: blur(10px); margin-bottom: 20px;">
    <p style="font-size: 1.15em; line-height: 1.8; margin-bottom: 15px; color: #e0e0e0;">
        <b style="color: #ffd700;">F1Performance</b> - это техническое ядро/Суббренд FALKE ONE MOTORSPORT. 
        Здесь мы не просто «настраиваем машины», мы деконструируем физику симулятора.
    </p>
    <p style="font-size: 1.15em; line-height: 1.8; margin-bottom: 15px; color: #e0e0e0;">
        Глубокий анализ телеметрии, поиск идеальных сетапов, работа с давлением в шинах, 
        аэродинамическим балансом, работа подвески, термодинамикой мотора. Мы превращаем сырые данные в секунды на круге.
    </p>
    <p style="font-size: 1.2em; line-height: 1.6; color: #ffd700; text-align: center; margin-top: 25px; font-family: 'Special Gothic Expanded One', 'Unbounded', sans-serif; font-weight: 700; letter-spacing: 1px;">
        "Мы не боремся с машиной. Мы адаптируем её под нас."
    </p>
</div>
""", unsafe_allow_html=True)

#  9. БЛОК БЕСПЛАТНЫХ СЕТАПОВ
st.markdown("---")
st.markdown("<h2>SETUPS BY F1PERFORMANCE</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;color:#888;'>Эксклюзивные настройки для доминирования на трассе</p>", unsafe_allow_html=True)

#  Вывод сетапов из data.py
for setup in SETUPS:
    st.markdown(f"<h3 style='color:#ffd700;text-align:center;margin-top:30px;'>{setup['car']}</h3>", unsafe_allow_html=True)

    st.markdown(f"""
    <div class="pilot-card" style="padding:25px;border-color:rgba(255,215,0,0.5);margin:20px 0;">
        <h4 style="color:#ffd700;font-size:1.1em;margin-bottom:15px;">Характеристика сетапа:</h4>
        <p style="color:#e0e0e0;line-height:1.8;">{setup['description']}</p>
        <p style="color:#ffd700;font-weight:600;margin-top:20px;font-size:1em;">Автор: {setup['author']}</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<p style='text-align:center;color:#888;margin:20px 0;'>Showroom Preview</p>", unsafe_allow_html=True)
    setup_img_path = get_image_path(setup['image'])
    if setup_img_path:
        st.image(setup_img_path, width="stretch")
    else:
        st.info(f"📸 Положи скриншот машины под именем {setup['image']} в папку Images!")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(setup_button(setup["cm_link"]), unsafe_allow_html=True)

#  10. ССЫЛКИ И КОНТАКТЫ
st.markdown("---")
st.markdown("<h2>ПРИСОЕДИНЯЙСЯ к нам!</h2>", unsafe_allow_html=True)

#  Ссылки из data.py
st.markdown(f'<a href="{SOCIAL_LINKS["discord"]}" class="link-btn" target="_blank">💬 Вступить в Discord FALKE ONE MOTORSPORT</a>', unsafe_allow_html=True)
st.markdown(f'<a href="{SOCIAL_LINKS["tiktok"]}" class="link-btn" target="_blank">🎵 Мы в TikTok</a>', unsafe_allow_html=True)
st.markdown(f'<a href="{SOCIAL_LINKS["lfm"]}" class="link-btn" target="_blank">🏆 Мы на Low Fuel Motorsport</a>', unsafe_allow_html=True)

#  11. ФУТЕР
st.markdown("---")
st.markdown("<p style='text-align: center; color: rgba(255, 215, 0, 0.45); font-size: 12px; margin-bottom: 4px;'>© 2026 FALKE ONE MOTORSPORT (FOM) &amp; F1Performance · Разработка сайта и авторские проекты: Арсений Семёнов (FALKE1_1). Все права защищены.</p><p style='text-align: center; color: rgba(255, 215, 0, 0.30); font-size: 11px; margin-top: 0;'>Сайт носит исключительно информационный характер и не осуществляет сбор и хранение персональных данных посетителей.</p>", unsafe_allow_html=True)

#  12. SEO-МЕТАТЕГИ И СЕМАНТИЧЕСКИЙ БЛОК
SEO_HEAD_HTML = """
<script>
(function () {
  var head = window.parent.document.head;
  function setMeta(attr, key, content) {
    if (head.querySelector('meta[' + attr + '="' + key + '"]')) return;
    var el = window.parent.document.createElement('meta');
    el.setAttribute(attr, key);
    el.setAttribute('content', content);
    head.appendChild(el);
  }
  setMeta('name', 'google-site-verification', 'BE5bEKIgxVxSf7CPjMpo2QSNQOHhBZcgJ3R4ZhDwi7w');
  setMeta('name', 'description', 'FALKE ONE MOTORSPORT (FOM) — официальный портал симрейсинг-команды в Assetto Corsa на платформе Low Fuel Motorsport (LFM). Состав пилотов, болиды GT3, Cup и TCR, результаты эндурансов и бесплатные гоночные сетапы от инженерного бюро F1Performance.');
  setMeta('name', 'keywords', 'FALKE ONE MOTORSPORT, FOM, F1Performance, Assetto Corsa, Low Fuel Motorsport, LFM, симрейсинг, sim racing, сетапы Assetto Corsa, бесплатные сетапы, GT3, Porsche GT3 Cup, BMW M4 GT3, Cupra TCR');
  setMeta('name', 'author', 'Arseniy Semenov (FALKE1_1)');
  setMeta('name', 'robots', 'index, follow');
  setMeta('property', 'og:type', 'website');
  setMeta('property', 'og:title', 'FALKE ONE MOTORSPORT × F1Performance');
  setMeta('property', 'og:description', 'Официальный сайт симрейсинг-команды FALKE ONE MOTORSPORT и инженерного бюро F1Performance. Бесплатные сетапы, телеметрия и состав пилотов LFM.');
  setMeta('property', 'og:url', 'https://falke-one-motorsport.streamlit.app/');
  if (!head.querySelector('link[rel="canonical"]')) {
    var canonical = window.parent.document.createElement('link');
    canonical.setAttribute('rel', 'canonical');
    canonical.setAttribute('href', 'https://falke-one-motorsport.streamlit.app/');
    head.appendChild(canonical);
  }
})();
</script>
"""
st.iframe(SEO_HEAD_HTML, height=1)
st.markdown("<div style='position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0;'><h2>FALKE ONE MOTORSPORT (FOM) и F1Performance</h2><p>FALKE ONE MOTORSPORT (FOM) — симрейсинг-команда и инженерное бюро F1Performance. Пилоты выступают в Assetto Corsa на платформе Low Fuel Motorsport (LFM), а F1Performance публикует бесплатные гоночные сетапы, телеметрию и настройки для GT3, Porsche GT3 Cup, BMW M4 GT3 и Cupra TCR.</p></div>", unsafe_allow_html=True)