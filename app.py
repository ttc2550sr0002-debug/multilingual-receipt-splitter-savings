import json
import sqlite3
import urllib.request
import pandas as pd
import streamlit as st

from extractor import extract_receipt
from splitter import simplify_settlements

DB_FILE = "basic_expense.db"

LANG_LABELS = {
    "ja": "日本語",
    "en": "English",
    "vi": "Tiếng Việt",
}

LANG_CURRENCY = {
    "ja": "JPY",
    "en": "USD",
    "vi": "VND",
}

UI = {
    "ja": {
        "title": "🧾 レシート管理・割り勘＆積立アプリ",
        "subtitle": "レシート読取・グループ割り勘・積立記録をひとつにまとめて管理",
        "lang": "言語 / Language / Ngôn ngữ",
        "api_box": "🔑 Azure OpenAI 設定",
        "endpoint": "Endpoint",
        "api_key": "API Key",
        "model": "モデル名",
        "members": "メンバー（カンマ区切り）",
        "members_def": "自分, 田中, 佐藤",
        "t_scan": "📸 レシート読取",
        "t_split": "👥 割り勘",
        "t_save": "💰 積立・履歴",
        "upload": "レシート画像をアップロード",
        "run_scan": "🚀 解析する",
        "need_api": "左サイドバーで Endpoint と API Key を入力してください。",
        "store": "店舗名",
        "date": "日付",
        "total": "合計金額",
        "tax": "消費税",
        "currency": "通貨",
        "payer": "立替人",
        "note": "メモ",
        "save_btn": "💾 保存する",
        "saved": "保存しました！",
        "deleted": "削除しました！",
        "no_data": "まだデータがありません。",
        "pick_receipt": "レシートを選択",
        "convert_by_lang": "言語に合わせて通貨換算する",
        "share_col": "負担額",
        "bal_col": "差引",
        "transfer": "送金まとめ",
        "settled": "精算済みです。",
        "to_pay_int": "**{d}** → **{c}**: **{a:,.0f} {cur}**",
        "to_pay_dec": "**{d}** → **{c}**: **{a:,.2f} {cur}**",
        "sum_exp": "累計支出",
        "sum_sav": "累計積立",
        "add_sav": "積立を記録",
        "bucket": "積立目的",
        "buckets": ["予備資金", "長期積立・投資", "学習資金"],
        "amount": "金額",
        "add_btn": "追加",
        "del_receipt_title": "🗑️ レシート履歴を削除",
        "del_receipt_btn": "選択したレシートを削除",
        "del_sav_title": "🗑️ 積立履歴を削除",
        "del_sav_id": "削除する積立ID",
        "del_sav_btn": "この積立を削除",
        "danger_zone": "⚠️ 全履歴リセット",
        "confirm_wipe": "すべてのレシート・明細・積立履歴を削除することを確認します",
        "wipe_all_btn": "💥 すべての履歴を削除",
        "wiped": "すべての履歴を削除しました。",
        "receipt_log": "📄 レシート履歴",
        "savings_log": "🐷 積立履歴",
    },
    "en": {
        "title": "🧾 Receipt, Bill Splitter & Savings App",
        "subtitle": "Scan receipts, split group expenses, and track savings in one place",
        "lang": "Language / 言語 / Ngôn ngữ",
        "api_box": "🔑 Azure OpenAI Settings",
        "endpoint": "Endpoint",
        "api_key": "API Key",
        "model": "Model Name",
        "members": "Members (comma-separated)",
        "members_def": "Me, Alex, Mia",
        "t_scan": "📸 Scan Receipt",
        "t_split": "👥 Split Bill",
        "t_save": "💰 Savings & Log",
        "upload": "Upload receipt image",
        "run_scan": "🚀 Scan Now",
        "need_api": "Please enter Endpoint and API Key in the sidebar.",
        "store": "Store",
        "date": "Date",
        "total": "Total",
        "tax": "Tax",
        "currency": "Currency",
        "payer": "Paid by",
        "note": "Note",
        "save_btn": "💾 Save",
        "saved": "Saved!",
        "deleted": "Deleted!",
        "no_data": "No data yet.",
        "pick_receipt": "Select receipt",
        "convert_by_lang": "Convert currency by language",
        "share_col": "Share",
        "bal_col": "Net",
        "transfer": "Transfers",
        "settled": "All settled.",
        "to_pay_int": "**{d}** pays **{c}**: **{a:,.0f} {cur}**",
        "to_pay_dec": "**{d}** pays **{c}**: **{a:,.2f} {cur}**",
        "sum_exp": "Total Expenses",
        "sum_sav": "Total Savings",
        "add_sav": "Record Savings",
        "bucket": "Bucket",
        "buckets": ["Emergency Fund", "Long-Term Savings", "Study Fund"],
        "amount": "Amount",
        "add_btn": "Add",
        "del_receipt_title": "🗑️ Delete Receipt History",
        "del_receipt_btn": "Delete Selected Receipt",
        "del_sav_title": "🗑️ Delete Savings Entry",
        "del_sav_id": "Savings ID to delete",
        "del_sav_btn": "Delete Savings Entry",
        "danger_zone": "⚠️ Reset All History",
        "confirm_wipe": "I confirm deleting all receipts, items, and savings history",
        "wipe_all_btn": "💥 Delete All History",
        "wiped": "All history deleted.",
        "receipt_log": "📄 Receipt History",
        "savings_log": "🐷 Savings History",
    },
    "vi": {
        "title": "🧾 App Quét Hóa đơn, Chia tiền & Tích trữ",
        "subtitle": "Quét hóa đơn thông minh, chia tiền nhóm minh bạch và theo dõi tích trữ",
        "lang": "Ngôn ngữ / Language / 言語",
        "api_box": "🔑 Cấu hình Azure OpenAI",
        "endpoint": "Endpoint",
        "api_key": "API Key",
        "model": "Tên Model",
        "members": "Thành viên (cách nhau bởi dấu phẩy)",
        "members_def": "Tôi, Minh, Lan",
        "t_scan": "📸 Quét hóa đơn",
        "t_split": "👥 Chia tiền",
        "t_save": "💰 Tích trữ & Sổ",
        "upload": "Tải ảnh hóa đơn",
        "run_scan": "🚀 Quét ngay",
        "need_api": "Hãy nhập Endpoint và API Key ở thanh bên trái.",
        "store": "Cửa hàng",
        "date": "Ngày",
        "total": "Tổng tiền",
        "tax": "Thuế",
        "currency": "Tiền tệ",
        "payer": "Người trả trước",
        "note": "Ghi chú",
        "save_btn": "💾 Lưu hóa đơn",
        "saved": "Đã lưu!",
        "deleted": "Đã xóa!",
        "no_data": "Chưa có dữ liệu.",
        "pick_receipt": "Chọn hóa đơn",
        "convert_by_lang": "Quy đổi tiền tệ theo ngôn ngữ",
        "share_col": "Phần chịu",
        "bal_col": "Cân đối",
        "transfer": "Chuyển khoản",
        "settled": "Đã cân bằng.",
        "to_pay_int": "**{d}** chuyển cho **{c}**: **{a:,.0f} {cur}**",
        "to_pay_dec": "**{d}** chuyển cho **{c}**: **{a:,.2f} {cur}**",
        "sum_exp": "Tổng chi tiêu",
        "sum_sav": "Tổng tích trữ",
        "add_sav": "Ghi nhận tích trữ",
        "bucket": "Mục tiêu",
        "buckets": ["Quỹ dự phòng", "Tích trữ đầu tư", "Quỹ học tập"],
        "amount": "Số tiền",
        "add_btn": "Thêm",
        "del_receipt_title": "🗑️ Xóa lịch sử hóa đơn",
        "del_receipt_btn": "Xóa hóa đơn đang chọn",
        "del_sav_title": "🗑️ Xóa mục tích trữ",
        "del_sav_id": "ID mục tích trữ cần xóa",
        "del_sav_btn": "Xóa mục tích trữ này",
        "danger_zone": "⚠️ Xóa toàn bộ lịch sử",
        "confirm_wipe": "Tôi xác nhận muốn xóa toàn bộ hóa đơn, chi tiết và lịch sử tích trữ",
        "wipe_all_btn": "💥 Xóa toàn bộ lịch sử",
        "wiped": "Đã xóa toàn bộ lịch sử.",
        "receipt_log": "📄 Lịch sử hóa đơn",
        "savings_log": "🐷 Lịch sử tích trữ",
    },
}

HERO_TEXT = {
    "ja": {
        "badge": "Smart Expense & Savings Studio",
        "heading": "レシート読取・グループ割り勘・積立記録をひとつに管理",
        "desc": "AIによるレシート解析、明細ごとの割り勘計算、SQLiteでの履歴管理に対応しています。",
    },
    "en": {
        "badge": "Smart Expense & Savings Studio",
        "heading": "Scan receipts, split group bills, and track savings in one place",
        "desc": "AI receipt extraction, item-level bill splitting, and persistent SQLite history.",
    },
    "vi": {
        "badge": "Smart Expense & Savings Studio",
        "heading": "Quản lý chi tiêu thông minh — Chia tiền gọn gàng — Tích trữ bền vững",
        "desc": "Hỗ trợ đọc hóa đơn bằng AI, tính phần chia từng món theo người tham gia và lưu lịch sử vào SQLite.",
    },
}

CUSTOM_CSS = """
<style>
  .block-container {
    padding-top: 1.4rem;
    padding-bottom: 2.5rem;
  }
  .hero-banner {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    background: linear-gradient(125deg, #0f172a 0%, #1d4ed8 55%, #0ea5e9 100%);
    color: #ffffff;
    padding: 20px 24px;
    border-radius: 16px;
    margin-bottom: 18px;
    box-shadow: 0 10px 25px rgba(15, 23, 42, 0.14);
  }
  .hero-badge {
    display: inline-block;
    background: rgba(255, 255, 255, 0.18);
    border: 1px solid rgba(255, 255, 255, 0.3);
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-bottom: 6px;
  }
  .hero-text h2 {
    margin: 2px 0 6px 0;
    font-size: 1.25rem;
    color: #ffffff;
  }
  .hero-text p {
    margin: 0;
    font-size: 0.9rem;
    color: rgba(255, 255, 255, 0.88);
  }
  .soft-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 16px 18px;
    box-shadow: 0 3px 12px rgba(15, 23, 42, 0.04);
    margin-bottom: 14px;
  }
  [data-testid="stMetric"] {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    padding: 14px 16px;
    border-radius: 12px;
  }
  @media (max-width: 768px) {
    .hero-art {
      display: none;
    }
  }
</style>
"""


def render_hero(lang: str) -> str:
    h = HERO_TEXT.get(lang, HERO_TEXT["vi"])
    return f"""
    <div class="hero-banner">
      <div class="hero-text">
        <span class="hero-badge">{h["badge"]}</span>
        <h2>{h["heading"]}</h2>
        <p>{h["desc"]}</p>
      </div>
      <div class="hero-art">
        <svg width="160" height="96" viewBox="0 0 160 96" fill="none" xmlns="http://www.w3.org/2000/svg">
          <rect x="12" y="10" width="66" height="76" rx="10" fill="#FFFFFF" fill-opacity="0.92"/>
          <rect x="22" y="22" width="34" height="6" rx="3" fill="#2563EB"/>
          <rect x="22" y="35" width="46" height="5" rx="2.5" fill="#CBD5E1"/>
          <rect x="22" y="46" width="38" height="5" rx="2.5" fill="#CBD5E1"/>
          <rect x="22" y="62" width="46" height="10" rx="5" fill="#DBEAFE"/>
          <circle cx="116" cy="48" r="30" fill="#10B981" fill-opacity="0.22"/>
          <circle cx="116" cy="48" r="21" fill="#FFFFFF" fill-opacity="0.95"/>
          <path d="M116 35V61M109 42.5C109 39.7 112.1 38 116 38C119.9 38 122 39.8 122 42.3C122 47.5 109 47 109 53.2C109 56.2 112.1 58 116 58C120 58 122.5 56 122.5 53.5" stroke="#059669" stroke-width="3" stroke-linecap="round"/>
        </svg>
      </div>
    </div>
    """


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_vnd_per_unit() -> dict[str, float]:
    """Trả về: 1 đơn vị tiền tệ = bao nhiêu VND (có dự phòng nếu lỗi mạng)."""
    fallback = {
        "VND": 1.0,
        "JPY": 170.0,
        "USD": 25400.0,
    }
    try:
        url = "https://open.er-api.com/v6/latest/USD"
        with urllib.request.urlopen(url, timeout=6) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        rates = data.get("rates") or {}
        usd_to_vnd = float(rates.get("VND") or 0)
        usd_to_jpy = float(rates.get("JPY") or 0)
        if usd_to_vnd > 0 and usd_to_jpy > 0:
            return {
                "VND": 1.0,
                "USD": usd_to_vnd,
                "JPY": usd_to_vnd / usd_to_jpy,
            }
    except Exception:
        pass
    return fallback


def convert_amount(amount: float, from_cur: str, to_cur: str, vnd_per_unit: dict[str, float]) -> float:
    src = (from_cur or "JPY").upper()
    dst = (to_cur or "JPY").upper()
    if src == dst:
        return amount
    r_src = vnd_per_unit.get(src)
    r_dst = vnd_per_unit.get(dst)
    if not r_src or not r_dst:
        return amount
    return (amount * r_src) / r_dst


def init_db() -> None:
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS receipts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                store_name TEXT,
                receipt_date TEXT,
                total_amount REAL DEFAULT 0,
                tax_amount REAL DEFAULT 0,
                currency TEXT DEFAULT 'JPY',
                payer_name TEXT,
                summary_note TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                receipt_id INTEGER,
                item_name TEXT,
                quantity REAL DEFAULT 1,
                line_total REAL DEFAULT 0
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS savings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bucket_name TEXT,
                amount REAL DEFAULT 0,
                note TEXT
            )
            """
        )
        conn.commit()


def delete_receipt_by_id(receipt_id: int) -> None:
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute("DELETE FROM items WHERE receipt_id = ?", (receipt_id,))
        conn.execute("DELETE FROM receipts WHERE id = ?", (receipt_id,))
        conn.commit()


def delete_saving_by_id(saving_id: int) -> None:
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute("DELETE FROM savings WHERE id = ?", (saving_id,))
        conn.commit()


def wipe_all_history() -> None:
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute("DELETE FROM items")
        conn.execute("DELETE FROM receipts")
        conn.execute("DELETE FROM savings")
        conn.commit()


st.set_page_config(page_title="3-Lang Expense App", page_icon="🧾", layout="wide")
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
init_db()

if "lang" not in st.session_state:
    st.session_state.lang = "vi"

lang_choice = st.sidebar.selectbox(
    UI[st.session_state.lang]["lang"],
    options=["ja", "en", "vi"],
    index=["ja", "en", "vi"].index(st.session_state.lang),
    format_func=lambda x: LANG_LABELS.get(x, x),
    key="lang_selector",
)
if lang_choice != st.session_state.lang:
    st.session_state.lang = lang_choice
    st.rerun()

t = UI[st.session_state.lang]
st.title(t["title"])
st.caption(t["subtitle"])
st.markdown(render_hero(st.session_state.lang), unsafe_allow_html=True)

with st.sidebar:
    st.subheader(t["api_box"])
    endpoint = st.text_input(
        t["endpoint"],
        placeholder="https://....openai.azure.com/",
        key="az_endpoint",
    )
    api_key = st.text_input(
        t["api_key"],
        type="password",
        key="az_api_key",
    )
    api_ver = st.text_input("API Version", value="2024-10-21", key="az_api_ver")
    model_name = st.text_input(t["model"], value="gpt-5.4-mini", key="az_model_name")
    st.divider()
    members_txt = st.text_input(t["members"], value=t["members_def"], key="members_input")
    members = [m.strip() for m in members_txt.split(",") if m.strip()] or ["Me"]

tab1, tab2, tab3 = st.tabs([t["t_scan"], t["t_split"], t["t_save"]])

with tab1:
    st.markdown('<div class="soft-card">', unsafe_allow_html=True)
    up = st.file_uploader(t["upload"], type=["png", "jpg", "jpeg"], key="receipt_uploader")
    if up is not None:
        col_img, col_act = st.columns([1, 2])
        with col_img:
            st.image(up, width=280)
        with col_act:
            if st.button(t["run_scan"], type="primary", key="run_scan_btn"):
                try:
                    res = extract_receipt(
                        endpoint=endpoint,
                        api_key=api_key,
                        api_version=api_ver,
                        model_name=model_name,
                        image_bytes=up.getvalue(),
                        mime_type=up.type or "image/jpeg",
                        lang=st.session_state.lang,
                    )
                    if res:
                        st.session_state["draft"] = res
                    else:
                        st.error("JSON parse error")
                except ValueError as e:
                    if str(e) == "MISSING_API_CONFIG":
                        st.warning(t["need_api"])
                except Exception as err:
                    st.error(str(err))
    st.markdown("</div>", unsafe_allow_html=True)

    if "draft" in st.session_state:
        d = st.session_state["draft"]
        st.markdown('<div class="soft-card">', unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        store = c1.text_input(
            t["store"],
            value=str(d.get("store_name") or ""),
            key="draft_store",
        )
        r_date = c2.text_input(
            t["date"],
            value=str(d.get("date") or ""),
            key="draft_date",
        )
        total = c3.number_input(
            t["total"],
            value=float(d.get("total_amount") or 0.0),
            step=10.0,
            key="draft_total",
        )
        c4, c5, c6 = st.columns(3)
        tax = c4.number_input(
            t["tax"],
            value=float(d.get("tax_amount") or 0.0),
            step=10.0,
            key="draft_tax",
        )
        curr = c5.text_input(
            t["currency"],
            value=str(d.get("currency") or "JPY"),
            key="draft_currency",
        )
        payer = c6.selectbox(t["payer"], options=members, key="draft_payer")
        note = st.text_input(
            t["note"],
            value=str(d.get("summary_note") or ""),
            key="draft_note",
        )

        raw_items = d.get("items") if isinstance(d.get("items"), list) else []
        df_items = pd.DataFrame(
            [
                {
                    "item_name": str(x.get("name") or ""),
                    "quantity": float(x.get("quantity") or 1.0),
                    "line_total": float(x.get("line_total") or 0.0),
                }
                for x in raw_items
                if isinstance(x, dict)
            ]
            or [{"item_name": store or "Item", "quantity": 1.0, "line_total": total}]
        )
        edited = st.data_editor(
            df_items,
            num_rows="dynamic",
            use_container_width=True,
            key="draft_items_editor",
        )

        if st.button(t["save_btn"], type="primary", key="save_draft_btn"):
            with sqlite3.connect(DB_FILE) as conn:
                cur = conn.execute(
                    """
                    INSERT INTO receipts (store_name, receipt_date, total_amount, tax_amount, currency, payer_name, summary_note)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (store, r_date, total, tax, curr, payer, note),
                )
                rid = cur.lastrowid
                for _, row in edited.iterrows():
                    nm = str(row.get("item_name") or "").strip()
                    qt = float(row.get("quantity") or 1.0)
                    lt = float(row.get("line_total") or 0.0)
                    if nm and lt > 0:
                        conn.execute(
                            "INSERT INTO items (receipt_id, item_name, quantity, line_total) VALUES (?, ?, ?, ?)",
                            (rid, nm, qt, lt),
                        )
                conn.commit()
            del st.session_state["draft"]
            st.success(t["saved"])
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

with tab2:
    with sqlite3.connect(DB_FILE) as conn:
        df_r = pd.read_sql_query("SELECT * FROM receipts ORDER BY id DESC", conn)

    if df_r.empty:
        st.info(t["no_data"])
    else:
        st.markdown('<div class="soft-card">', unsafe_allow_html=True)
        opt = {
            f"#{r['id']} | {r['receipt_date']} | {r['store_name']} ({r['total_amount']:,.0f} {r['currency']})": int(r["id"])
            for _, r in df_r.iterrows()
        }
        pick = st.selectbox(
            t["pick_receipt"],
            options=list(opt.keys()),
            key="pick_receipt_box",
        )
        rid = opt[pick]
        r_row = df_r[df_r["id"] == rid].iloc[0]

        convert_by_lang = st.checkbox(
            t["convert_by_lang"],
            value=True,
            key="convert_by_lang_cb",
        )
        base_cur = (r_row["currency"] or "JPY").upper()
        target_cur = LANG_CURRENCY.get(st.session_state.lang, base_cur) if convert_by_lang else base_cur

        if convert_by_lang:
            col_r1, col_r2 = st.columns([5, 1])
            with col_r2:
                if st.button("🔄", help="Refresh rates", key="refresh_rates_btn"):
                    fetch_vnd_per_unit.clear()
                    st.rerun()
            vnd_map = fetch_vnd_per_unit()
            with col_r1:
                st.caption(
                    f"{base_cur} → {target_cur} | 1 JPY ≈ {vnd_map['JPY']:,.2f} VND | 1 USD ≈ {vnd_map['USD']:,.0f} VND"
                )
        else:
            vnd_map = {"VND": 1.0, "JPY": 1.0, "USD": 1.0}

        with sqlite3.connect(DB_FILE) as conn:
            df_it = pd.read_sql_query("SELECT * FROM items WHERE receipt_id = ?", conn, params=(rid,))
        if df_it.empty:
            df_it = pd.DataFrame(
                [{"item_name": r_row["store_name"], "quantity": 1, "line_total": r_row["total_amount"]}]
            )

        shares = {m: 0.0 for m in members}
        for idx, it in df_it.iterrows():
            raw_line = float(it["line_total"] or 0.0)
            disp_line = convert_amount(raw_line, base_cur, target_cur, vnd_map)
            fmt_line = f"{disp_line:,.2f}" if target_cur == "USD" else f"{disp_line:,.0f}"
            who = st.multiselect(
                f"{it['item_name']} ({fmt_line} {target_cur})",
                options=members,
                default=members,
                key=f"s_{rid}_{idx}",
            )
            if who:
                for p in who:
                    shares[p] += raw_line / len(who)

        payer_p = st.selectbox(
            t["payer"],
            options=members,
            index=members.index(r_row["payer_name"]) if r_row["payer_name"] in members else 0,
            key=f"split_payer_{rid}",
        )
        tot_s = sum(shares.values())
        net_raw = {m: (tot_s if m == payer_p else 0.0) - shares[m] for m in members}
        decimals = 2 if target_cur == "USD" else 0
        net = {
            m: round(convert_amount(net_raw[m], base_cur, target_cur, vnd_map), decimals)
            for m in members
        }
        shares_disp = {
            m: round(convert_amount(shares[m], base_cur, target_cur, vnd_map), decimals)
            for m in members
        }

        st.dataframe(
            pd.DataFrame(
                [
                    {"Member": m, t["share_col"]: shares_disp[m], t["bal_col"]: net[m]}
                    for m in members
                ]
            ),
            use_container_width=True,
            hide_index=True,
            key=f"split_df_{rid}",
        )
        st.markdown(f"**{t['transfer']}**")
        tr = simplify_settlements(net)
        if not tr:
            st.info(t["settled"])
        else:
            line_tpl = t["to_pay_dec"] if target_cur == "USD" else t["to_pay_int"]
            for d_p, c_p, a_p in tr:
                st.markdown(line_tpl.format(d=d_p, c=c_p, a=a_p, cur=target_cur))
        st.markdown("</div>", unsafe_allow_html=True)

with tab3:
    with sqlite3.connect(DB_FILE) as conn:
        df_r = pd.read_sql_query("SELECT * FROM receipts ORDER BY id DESC", conn)
        df_s = pd.read_sql_query("SELECT * FROM savings ORDER BY id DESC", conn)

    c1, c2 = st.columns(2)
    c1.metric(
        t["sum_exp"],
        f"{df_r['total_amount'].fillna(0).sum() if not df_r.empty else 0:,.0f}",
    )
    c2.metric(
        t["sum_sav"],
        f"{df_s['amount'].fillna(0).sum() if not df_s.empty else 0:,.0f}",
    )

    st.markdown('<div class="soft-card">', unsafe_allow_html=True)
    st.subheader(t["receipt_log"])
    if not df_r.empty:
        st.dataframe(df_r, use_container_width=True, hide_index=True, key="log_receipts_df")

        st.markdown(f"**{t['del_receipt_title']}**")
        del_opt = {
            f"#{r['id']} | {r['receipt_date']} | {r['store_name']} ({r['total_amount']:,.0f} {r['currency']})": int(r["id"])
            for _, r in df_r.iterrows()
        }
        del_pick = st.selectbox(
            t["pick_receipt"],
            options=list(del_opt.keys()),
            key="del_receipt_select",
        )
        if st.button(t["del_receipt_btn"], key="del_receipt_btn"):
            delete_receipt_by_id(del_opt[del_pick])
            st.success(t["deleted"])
            st.rerun()
    else:
        st.info(t["no_data"])
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="soft-card">', unsafe_allow_html=True)
    st.subheader(t["add_sav"])
    with st.form("sav_f"):
        bk = st.selectbox(t["bucket"], options=t["buckets"], key="savings_bucket")
        am = st.number_input(t["amount"], min_value=0.0, step=1000.0, key="savings_amount")
        nt = st.text_input(t["note"], key="savings_note")
        if st.form_submit_button(t["add_btn"], type="primary") and am > 0:
            with sqlite3.connect(DB_FILE) as conn:
                conn.execute(
                    "INSERT INTO savings (bucket_name, amount, note) VALUES (?, ?, ?)",
                    (bk, am, nt),
                )
                conn.commit()
            st.success(t["saved"])
            st.rerun()

    st.subheader(t["savings_log"])
    if not df_s.empty:
        st.dataframe(df_s, use_container_width=True, hide_index=True, key="log_savings_df")

        st.markdown(f"**{t['del_sav_title']}**")
        sav_ids = [int(x) for x in df_s["id"].tolist()]
        del_sav_id = st.selectbox(t["del_sav_id"], options=sav_ids, key="del_sav_select")
        if st.button(t["del_sav_btn"], key="del_sav_btn"):
            delete_saving_by_id(del_sav_id)
            st.success(t["deleted"])
            st.rerun()
    else:
        st.info(t["no_data"])
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="soft-card">', unsafe_allow_html=True)
    st.subheader(t["danger_zone"])
    confirm_wipe = st.checkbox(t["confirm_wipe"], key="confirm_wipe_checkbox")
    if st.button(
        t["wipe_all_btn"],
        type="primary",
        disabled=not confirm_wipe,
        key="wipe_all_btn",
    ):
        wipe_all_history()
        st.session_state["confirm_wipe_checkbox"] = False
        st.success(t["wiped"])
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)