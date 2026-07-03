import os
from datetime import date, datetime

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ----------------------------------------------------------------
# বেসিক সেটআপ
# ----------------------------------------------------------------
st.set_page_config(page_title="আমার হিসাব", page_icon="📒", layout="centered")

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tracker_data.csv")
COLUMNS = ["date", "type", "category", "amount", "note"]

STUDY_SUBJECTS = ["ফ্লুইড মেকানিক্স", "স্ট্রাকচারাল অ্যানালাইসিস",
                   "নিউমেরিক্যাল অ্যানালাইসিস", "WRE", "গণিত", "অন্যান্য"]
INCOME_SOURCES = ["টিউশন", "ফ্রিল্যান্সিং", "ইউটিউব", "পরিবার", "অন্যান্য"]
EXPENSE_CATEGORIES = ["খাবার", "যাতায়াত", "মেস/হোস্টেল", "পড়াশোনা",
                       "মোবাইল/নেট", "বিনোদন", "অন্যান্য"]

TYPE_LABELS = {"study": "📚 পড়াশোনা", "income": "💰 আয়", "expense": "💸 খরচ"}

# ----------------------------------------------------------------
# ফন্ট ও ছোটখাটো কাস্টম স্টাইল (Streamlit থিম বাকিটা সামলায়)
# ----------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Hind Siliguri', sans-serif; }
div[data-testid="stMetric"] {
    background-color: #1c1c1c;
    border: 1px solid #33312c;
    border-radius: 10px;
    padding: 12px 10px;
}
</style>
""", unsafe_allow_html=True)


# ----------------------------------------------------------------
# ডেটা লোড/সেভ
# ----------------------------------------------------------------
def load_data() -> pd.DataFrame:
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE, parse_dates=["date"])
    else:
        df = pd.DataFrame(columns=COLUMNS)
    return df


def save_data(df: pd.DataFrame) -> None:
    df.to_csv(DATA_FILE, index=False)


if "df" not in st.session_state:
    st.session_state.df = load_data()

df = st.session_state.df

# ----------------------------------------------------------------
# হেডার
# ----------------------------------------------------------------
st.title("📒 আমার হিসাব")
st.caption(datetime.today().strftime("%d %B, %Y"))

today = pd.Timestamp(date.today())
this_month = today.strftime("%Y-%m")

today_df = df[df["date"] == today] if not df.empty else df
month_df = df[df["date"].dt.strftime("%Y-%m") == this_month] if not df.empty else df

study_today = today_df[today_df["type"] == "study"]["amount"].sum() if not today_df.empty else 0
income_today = today_df[today_df["type"] == "income"]["amount"].sum() if not today_df.empty else 0
expense_today = today_df[today_df["type"] == "expense"]["amount"].sum() if not today_df.empty else 0

income_month = month_df[month_df["type"] == "income"]["amount"].sum() if not month_df.empty else 0
expense_month = month_df[month_df["type"] == "expense"]["amount"].sum() if not month_df.empty else 0
balance = income_month - expense_month

c1, c2, c3 = st.columns(3)
c1.metric("আজ পড়েছি", f"{study_today:.1f} ঘণ্টা")
c2.metric("আজ আয়", f"৳{income_today:.0f}")
c3.metric("আজ খরচ", f"৳{expense_today:.0f}")

st.metric("এই মাসের ব্যালেন্স", f"৳{balance:.0f}", delta=None)

st.divider()

tab1, tab2, tab3 = st.tabs(["📊 ড্যাশবোর্ড", "➕ এন্ট্রি যোগ", "🗂️ হিস্ট্রি"])

# ----------------------------------------------------------------
# ট্যাব ১: ড্যাশবোর্ড
# ----------------------------------------------------------------
with tab1:
    st.subheader(f"এই মাসের বিশ্লেষণ ({this_month})")

    def bar_chart(series: pd.Series, color: str, unit: str):
        if series.empty:
            st.info("এখনো কোনো এন্ট্রি নেই।")
            return
        series = series.sort_values(ascending=True)
        fig = go.Figure(go.Bar(
            x=series.values, y=series.index, orientation="h",
            marker_color=color,
            text=[f"{v:.0f}{unit}" for v in series.values],
            textposition="outside",
        ))
        fig.update_layout(
            height=max(160, 45 * len(series)),
            margin=dict(l=10, r=10, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#F4F1EA", family="Hind Siliguri"),
            xaxis=dict(showgrid=False),
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("**📚 পড়াশোনা (বিষয় অনুযায়ী ঘণ্টা)**")
    study_by_subject = month_df[month_df["type"] == "study"].groupby("category")["amount"].sum() if not month_df.empty else pd.Series(dtype=float)
    bar_chart(study_by_subject, "#F5C518", "ঘ")

    st.markdown("**💰 আয় (উৎস অনুযায়ী)**")
    income_by_source = month_df[month_df["type"] == "income"].groupby("category")["amount"].sum() if not month_df.empty else pd.Series(dtype=float)
    bar_chart(income_by_source, "#4ADE80", "৳")

    st.markdown("**💸 খরচ (ক্যাটেগরি অনুযায়ী)**")
    expense_by_cat = month_df[month_df["type"] == "expense"].groupby("category")["amount"].sum() if not month_df.empty else pd.Series(dtype=float)
    bar_chart(expense_by_cat, "#FB7185", "৳")

# ----------------------------------------------------------------
# ট্যাব ২: এন্ট্রি যোগ
# ----------------------------------------------------------------
with tab2:
    entry_type_bn = st.radio("কী যোগ করবে?", ["পড়াশোনা", "আয়", "খরচ"], horizontal=True)
    type_map = {"পড়াশোনা": "study", "আয়": "income", "খরচ": "expense"}
    entry_type = type_map[entry_type_bn]

    if entry_type == "study":
        options = STUDY_SUBJECTS
        cat_label = "বিষয়"
        amt_label = "কত ঘণ্টা"
        amt_step = 0.5
    elif entry_type == "income":
        options = INCOME_SOURCES
        cat_label = "উৎস"
        amt_label = "কত টাকা"
        amt_step = 1.0
    else:
        options = EXPENSE_CATEGORIES
        cat_label = "ক্যাটেগরি"
        amt_label = "কত টাকা"
        amt_step = 1.0

    with st.form("add_entry_form", clear_on_submit=True):
        category = st.selectbox(cat_label, options)
        amount = st.number_input(amt_label, min_value=0.0, step=amt_step)
        entry_date = st.date_input("তারিখ", value=date.today())
        note = st.text_input("নোট (ঐচ্ছিক)")
        submitted = st.form_submit_button("যোগ করুন", use_container_width=True)

        if submitted:
            if amount <= 0:
                st.error("সঠিক পরিমাণ দাও।")
            else:
                new_row = pd.DataFrame([{
                    "date": pd.Timestamp(entry_date),
                    "type": entry_type,
                    "category": category,
                    "amount": amount,
                    "note": note,
                }])
                st.session_state.df = pd.concat([st.session_state.df, new_row], ignore_index=True)
                save_data(st.session_state.df)
                st.success("✅ এন্ট্রি যোগ হয়েছে!")
                st.rerun()

# ----------------------------------------------------------------
# ট্যাব ৩: হিস্ট্রি (সরাসরি টেবিলে এডিট/ডিলিট করা যাবে)
# ----------------------------------------------------------------
with tab3:
    st.caption("টেবিলে সরাসরি ভ্যালু বদলাতে পারবে, বা যেকোনো row-এর বাম পাশের চেকবক্স সিলেক্ট করে ট্র্যাশ আইকনে ডিলিট করতে পারবে।")

    if df.empty:
        st.info("এখনো কোনো এন্ট্রি যোগ করা হয়নি। 'এন্ট্রি যোগ' ট্যাব থেকে শুরু করো।")
    else:
        display_df = df.sort_values("date", ascending=False).reset_index(drop=True).copy()
        display_df["type"] = display_df["type"].map(TYPE_LABELS)

        edited_df = st.data_editor(
            display_df,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            column_config={
                "date": st.column_config.DateColumn("তারিখ"),
                "type": st.column_config.SelectboxColumn("ধরন", options=list(TYPE_LABELS.values())),
                "category": st.column_config.TextColumn("ক্যাটেগরি"),
                "amount": st.column_config.NumberColumn("পরিমাণ", format="%.1f"),
                "note": st.column_config.TextColumn("নোট"),
            },
            key="history_editor",
        )

        if st.button("পরিবর্তন সেভ করো", use_container_width=True):
            reverse_map = {v: k for k, v in TYPE_LABELS.items()}
            saved_df = edited_df.copy()
            saved_df["type"] = saved_df["type"].map(reverse_map)
            saved_df["date"] = pd.to_datetime(saved_df["date"])
            st.session_state.df = saved_df
            save_data(saved_df)
            st.success("✅ পরিবর্তন সেভ হয়েছে!")
            st.rerun()
