import html

import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

DISPLAY_NAMES = {
    "Banh beo": "Bánh bèo",
    "Banh bot loc": "Bánh bột lọc",
    "Banh can": "Bánh căn",
    "Banh canh": "Bánh canh",
    "Banh chung": "Bánh chưng",
    "Banh cuon": "Bánh cuốn",
    "Banh duc": "Bánh đúc",
    "Banh gio": "Bánh giò",
    "Banh khot": "Bánh khọt",
    "Banh mi": "Bánh mì",
    "Banh pia": "Bánh pía",
    "Banh tet": "Bánh tét",
    "Banh trang nuong": "Bánh tráng nướng",
    "Banh xeo": "Bánh xèo",
    "Bun bo Hue": "Bún bò Huế",
    "Bun dau mam tom": "Bún đậu mắm tôm",
    "Bun mam": "Bún mắm",
    "Bun rieu": "Bún riêu",
    "Bun thit nuong": "Bún thịt nướng",
    "Ca kho to": "Cá kho tộ",
    "Canh chua": "Canh chua",
    "Cao lau": "Cao lầu",
    "Chao long": "Cháo lòng",
    "Com tam": "Cơm tấm",
    "Goi cuon": "Gỏi cuốn",
    "Hu tieu": "Hủ tiếu",
    "Mi quang": "Mì Quảng",
    "Nem chua": "Nem chua",
    "Pho": "Phở",
    "Xoi xeo": "Xôi xéo",
}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp, .stMarkdown, button, input {
    font-family: 'Be Vietnam Pro', sans-serif;
}
.stApp {
    background:
        radial-gradient(1200px 500px at 10% -10%, #FFE8D6 0%, rgba(255,232,214,0) 60%),
        radial-gradient(900px 500px at 110% 10%, #FFF3BF 0%, rgba(255,243,191,0) 55%),
        #FFFBF6;
}
#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }
.block-container { padding-top: 2.2rem; max-width: 1150px; }

.hero { text-align: center; margin-bottom: 1.6rem; }
.hero .chip {
    display: inline-block; padding: 6px 14px; border-radius: 999px;
    background: #FFFFFF; border: 1px solid #F3D9C4; color: #B4501A;
    font-size: 0.82rem; font-weight: 600; letter-spacing: 0.02em;
}
.hero h1 {
    font-size: 3.1rem; font-weight: 800; line-height: 1.1; margin: 0.7rem 0 0.4rem 0;
    background: linear-gradient(90deg, #C2410C 0%, #E8590C 45%, #F59F00 100%);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.hero p { color: #6B5B4E; font-size: 1.05rem; margin: 0; }

.status { display: inline-flex; align-items: center; gap: 8px; margin-top: 0.9rem;
    font-size: 0.85rem; font-weight: 500; color: #5C4B3E; }
.dot { width: 9px; height: 9px; border-radius: 50%; display: inline-block; }
.dot.on { background: #2F9E44; box-shadow: 0 0 0 4px rgba(47,158,68,0.15); }
.dot.off { background: #E03131; box-shadow: 0 0 0 4px rgba(224,49,49,0.15); }

.card {
    background: #FFFFFF; border: 1px solid #F1E3D6; border-radius: 22px;
    padding: 1.6rem 1.7rem; box-shadow: 0 18px 40px -24px rgba(120, 60, 20, 0.35);
}
.eyebrow { font-size: 0.78rem; font-weight: 700; color: #B4501A;
    text-transform: uppercase; letter-spacing: 0.12em; }
.dish { font-size: 2.6rem; font-weight: 800; color: #2B1D14; margin: 0.3rem 0 0.6rem 0; line-height: 1.15; }
.row { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.badge { padding: 5px 12px; border-radius: 999px; font-size: 0.82rem; font-weight: 600; }
.badge.ok { background: #EBFBEE; color: #2B8A3E; border: 1px solid #B2F2BB; }
.badge.warn { background: #FFF4E6; color: #D9480F; border: 1px solid #FFD8A8; }
.big-conf { font-size: 1.05rem; color: #6B5B4E; }
.big-conf b { color: #2B1D14; font-size: 1.25rem; }
.hint { margin-top: 0.9rem; padding: 0.8rem 1rem; border-radius: 14px;
    background: #FFF9DB; color: #7A5B00; font-size: 0.9rem; }

.divider { height: 1px; background: #F1E3D6; margin: 1.3rem 0 1.1rem 0; }
.top-title { font-size: 0.9rem; font-weight: 600; color: #5C4B3E; margin-bottom: 0.7rem; }
.bar-item { margin-bottom: 0.85rem; }
.bar-label { display: flex; justify-content: space-between; font-size: 0.95rem; color: #3D2C20; margin-bottom: 6px; }
.bar-label .rank { color: #B9A79A; font-weight: 600; margin-right: 8px; }
.bar-track { height: 10px; border-radius: 999px; background: #F6EEE7; overflow: hidden; }
.bar-fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #F59F00, #E8590C); }
.bar-fill.second { background: linear-gradient(90deg, #FFD8A8, #FFA94D); }

.empty { text-align: center; padding: 3.2rem 1.5rem; border: 2px dashed #F1D3BC;
    border-radius: 22px; background: rgba(255,255,255,0.6); color: #8C7A6B; }
.empty .icon { font-size: 2.6rem; }
.empty h3 { color: #3D2C20; margin: 0.6rem 0 0.3rem 0; font-weight: 700; }

[data-testid="stImage"] img { border-radius: 20px; box-shadow: 0 18px 40px -24px rgba(120,60,20,0.45); }
[data-testid="stFileUploaderDropzone"] { border-radius: 18px; background: #FFFFFF; border: 1.5px dashed #F1C9A8; }
.stTabs [role="tablist"] { gap: 8px; border-bottom: none !important; box-shadow: none !important; }
.stTabs [role="tab"] { border-radius: 999px; padding: 8px 18px !important; background: #FFF1E6; border: none; }
.stTabs [role="tab"] p { color: #8A3B12; font-weight: 600; }
.stTabs [role="tab"][aria-selected="true"] { background: #E8590C; }
.stTabs [role="tab"][aria-selected="true"] p { color: #FFFFFF; }
.stTabs .react-aria-SelectionIndicator { display: none; }

.footer { text-align: center; color: #A8968A; font-size: 0.82rem; margin-top: 2.4rem; }
</style>
"""


def vn_name(label):
    return DISPLAY_NAMES.get(label, label)


def percent_text(value):
    return f"{value:.1f}".replace(".", ",") + "%"


def server_online():
    try:
        r = requests.get(API_URL + "/health", timeout=1)
        return r.status_code == 200
    except requests.exceptions.RequestException:
        return False


def call_predict(name, data, mime):
    files = {"file": (name, data, mime)}
    try:
        r = requests.post(API_URL + "/predict", files=files, timeout=60)
    except requests.exceptions.ConnectionError:
        return None, "Không kết nối được server ở cổng 8000. Hãy chạy uvicorn trước."
    if r.status_code != 200:
        return None, "Server trả mã " + str(r.status_code) + ": " + r.text
    return r.json(), None


def result_html(data):
    name = html.escape(vn_name(data["label"]))
    conf = percent_text(data["confidence"])
    if data["sure"]:
        badge = '<span class="badge ok">Chắc chắn</span>'
        hint = ""
    else:
        badge = '<span class="badge warn">Chưa chắc chắn</span>'
        hint = (
            '<div class="hint">Mô hình chưa tự tin. Thử chụp gần hơn, đủ sáng '
            "và chỉ để một món trong khung hình.</div>"
        )

    bars = ""
    rank = 1
    for item in data["top3"]:
        width = max(item["confidence"], 1.5)
        fill_class = "bar-fill" if rank == 1 else "bar-fill second"
        bars += (
            '<div class="bar-item">'
            '<div class="bar-label"><span><span class="rank">'
            + str(rank)
            + "</span>"
            + html.escape(vn_name(item["label"]))
            + "</span><span>"
            + percent_text(item["confidence"])
            + "</span></div>"
            '<div class="bar-track"><div class="'
            + fill_class
            + '" style="width:'
            + str(width)
            + '%"></div></div></div>'
        )
        rank += 1

    return (
        '<div class="card">'
        '<div class="eyebrow">Kết quả nhận diện</div>'
        '<div class="dish">' + name + "</div>"
        '<div class="row">'
        + badge
        + '<span class="big-conf">Độ tự tin <b>'
        + conf
        + "</b></span></div>"
        + hint
        + '<div class="divider"></div>'
        '<div class="top-title">3 món có khả năng cao nhất</div>' + bars + "</div>"
    )


EMPTY_HTML = """
<div class="empty">
  <div class="icon">🍜</div>
  <h3>Chọn một ảnh để bắt đầu</h3>
  <div>Tải ảnh lên hoặc chụp trực tiếp. Mô hình nhận diện 30 món:<br>
  Phở, Bún bò Huế, Bánh xèo, Cơm tấm, Gỏi cuốn…</div>
</div>
"""


st.set_page_config(page_title="VNFood AI", page_icon="🍜", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)

if server_online():
    status = '<span class="dot on"></span>Mô hình đã sẵn sàng'
else:
    status = '<span class="dot off"></span>Server chưa chạy ở cổng 8000'

st.markdown(
    '<div class="hero"><span class="chip">VNFood AI · 30 món ăn Việt</span>'
    "<h1>Món này là món gì?</h1>"
    "<p>Đưa một tấm ảnh, mô hình sẽ đoán tên món trong vài giây.</p>"
    '<div class="status">' + status + "</div></div>",
    unsafe_allow_html=True,
)

left, right = st.columns([1, 1.1], gap="large")

with left:
    tab_upload, tab_camera = st.tabs(["Tải ảnh lên", "Chụp ảnh"])
    with tab_upload:
        uploaded = st.file_uploader(
            "Chọn ảnh món ăn",
            type=["jpg", "jpeg", "png", "webp"],
            label_visibility="collapsed",
        )
    with tab_camera:
        captured = st.camera_input("Chụp ảnh món ăn", label_visibility="collapsed")

    image_file = captured if captured is not None else uploaded
    if image_file is not None:
        st.image(image_file, width="stretch")

with right:
    if image_file is None:
        st.markdown(EMPTY_HTML, unsafe_allow_html=True)
    else:
        image_bytes = image_file.getvalue()
        key = image_file.name + "-" + str(len(image_bytes))
        if st.session_state.get("key") != key:
            with st.spinner("Đang nhận diện món ăn..."):
                result, error = call_predict(
                    image_file.name, image_bytes, image_file.type
                )
            st.session_state["key"] = key
            st.session_state["result"] = result
            st.session_state["error"] = error

        if st.session_state.get("error"):
            st.error(st.session_state["error"])
        elif st.session_state.get("result"):
            st.markdown(result_html(st.session_state["result"]), unsafe_allow_html=True)

st.markdown(
    '<div class="footer">ConvNeXt-Tiny · Val Acc 86,6% · FastAPI + Streamlit</div>',
    unsafe_allow_html=True,
)
