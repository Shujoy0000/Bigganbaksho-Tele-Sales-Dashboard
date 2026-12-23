import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit.components.v1 as components
import os
import datetime
import json
import re

# ১. পেজ সেটিংস ও লোগো
logo_path = "logo.png"
if not os.path.exists(logo_path):
    logo_path = "logo.jpg"

st.set_page_config(page_title="Tele Sales Analytics", layout="wide", page_icon="📊")

# ডাটা সোর্স: প্রতিটা বাটনের জন্য আলাদা CSV লিংক
# Bigganbaksho ও Course = পুরোনো published শীটের ২টা ট্যাব (একই ফাইল, gid আলাদা)
# Rokomari Order = আলাদা শীট (Anyone with the link → Viewer থাকলেই CSV আসে)
SHEET_BASE_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vTDhr-rwKe88LKKludd74G766j1l4vbvoaHi1YwwkefcfjCCgDGkZL6Ty9ngNv3gVvd5ezElgXghOs3/pub"
ROKOMARI_SHEET_ID = "1l6-lKfKS252ugl55m8MnvMMKMyEXr8RiTq0_dIthJnA"

SHEET_SOURCES = {
    "Bigganbaksho": f"{SHEET_BASE_URL}?gid=81417&single=true&output=csv",
    "Course": f"{SHEET_BASE_URL}?gid=1515044165&single=true&output=csv",
    "Rokomari Order": f"https://docs.google.com/spreadsheets/d/{ROKOMARI_SHEET_ID}/export?format=csv&gid=520492113",
}
DEFAULT_SOURCE = "Bigganbaksho"

if "data_source" not in st.session_state:
    st.session_state["data_source"] = DEFAULT_SOURCE

# ২. কাস্টম CSS
st.markdown("""
    <style>
    html, body, [class*="css"] { 
        color: #333333 !important; 
        font-family: 'Segoe UI', sans-serif; 
    }
    
    .main-title { 
        text-align: center; 
        color: #FF6600; 
        font-size: 55px; 
        font-weight: 800; 
        margin-top: -100px; 
        margin-bottom: 5px; 
    }

    .developer-text { 
        text-align: center; 
        font-style: italic; 
        font-size: 18px; 
        color: #666; 
        margin-bottom: 10px; 
    }

    .slogan-text { 
        text-align: center; 
        font-size: 30px; 
        font-weight: 800; 
        color: #222; 
        margin-top: 10px; 
    }

    .vision-text { 
        text-align: center; 
        font-size: 20px; 
        color: #777; 
        margin-bottom: 30px; 
    }
    
    .metric-card { 
        background: #FFFFFF; 
        padding: 0px 2px; 
        border-radius: 12px; 
        box-shadow: 0 4px 12px rgba(0,0,0,0.1); 
        text-align: center; 
        border-top: 8px solid #FF6600; 
        margin-bottom: 10px;
        display: flex; 
        align-items: center;
        justify-content: center;
        height: 152px;
        min-height: 152px; 
        overflow: hidden; 
    }

    .metric-content {
        transform: scale(1.42);
        transform-origin: center;
        width: 100%;
    }

    .metric-label { 
        font-size: 20px; 
        color: #444444; 
        margin: 0 0 10px 0; 
        font-weight: 900; 
        text-transform: uppercase; 
        white-space: nowrap; 
        line-height: 1;
    }

    .metric-value { 
        font-size: 40px; 
        color: #2b2b2b; 
        font-weight: 900; 
        margin: 0; 
        line-height: 1; 
        white-space: nowrap; 
        letter-spacing: -0.5px;
    }

    .section-header { 
        font-size: 28px; 
        color: #333; 
        background-color: #F0F2F6; 
        padding: 12px 20px; 
        border-radius: 8px; 
        border-left: 10px solid #FF6600; 
        margin-top: 45px; 
        margin-bottom: 25px; 
        font-weight: 700;
    }

    .copy-note {
        font-size: 13px;
        color: #666;
        margin-top: -4px;
        margin-bottom: 6px;
    }
    </style>
    """, unsafe_allow_html=True)


# Copyable table helper
def clean_key(text):
    text = str(text).lower()
    text = re.sub(r'[^a-z0-9]+', '_', text)
    return text.strip('_')


def show_copyable_table(df_display, key_name):
    if df_display.empty:
        st.info("No data found.")
        return

    table_height = min(600, max(180, 38 * (len(df_display) + 1)))

    st.markdown(
        '<div class="copy-note">Table থেকে cell, row বা full table copy করা যাবে। নিচের button দিয়ে full table copy হবে।</div>',
        unsafe_allow_html=True
    )

    safe_key = clean_key(key_name)
    table_text = df_display.to_csv(sep="\t", index=False)
    table_json = json.dumps(table_text, ensure_ascii=False)

    html_table = df_display.to_html(index=False, escape=False)

    components.html(f"""
        <style>
            .table-wrap-{safe_key} {{
                max-height: {table_height}px;
                overflow: auto;
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                background: white;
                margin-bottom: 8px;
            }}

            .table-wrap-{safe_key} table {{
                width: 100%;
                border-collapse: collapse;
                font-family: 'Segoe UI', sans-serif;
                font-size: 14px;
                color: #111827;
            }}

            .table-wrap-{safe_key} thead th {{
                font-weight: 900 !important;
                color: #000000 !important;
                background: #F8F9FB;
                border: 1px solid #E0E0E0;
                padding: 9px 10px;
                text-align: left;
                position: sticky;
                top: 0;
                z-index: 2;
            }}

            .table-wrap-{safe_key} tbody td {{
                border: 1px solid #E8E8E8;
                padding: 8px 10px;
                text-align: left;
                white-space: nowrap;
            }}

            .table-wrap-{safe_key} tbody tr:last-child td {{
                font-weight: 900 !important;
                color: #000000 !important;
            }}

            .copy-btn-{safe_key} {{
                background: #FF6600;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 8px 14px;
                font-weight: 700;
                cursor: pointer;
                font-size: 14px;
                margin-top: 4px;
            }}
        </style>

        <div class="table-wrap-{safe_key}">
            {html_table}
        </div>

        <button class="copy-btn-{safe_key}" id="copy_btn_{safe_key}">
            📋 Copy full table
        </button>

        <script>
        const btn = document.getElementById("copy_btn_{safe_key}");
        const tableText = {table_json};

        btn.onclick = async function() {{
            try {{
                await navigator.clipboard.writeText(tableText);
                btn.innerText = "✅ Copied!";
                setTimeout(() => btn.innerText = "📋 Copy full table", 1300);
            }} catch (err) {{
                btn.innerText = "Copy failed";
                setTimeout(() => btn.innerText = "📋 Copy full table", 1300);
            }}
        }};
        </script>
    """, height=table_height + 70)


# ৩. ডাটা লোডিং
@st.cache_data(ttl=300)
def load_data(url):
    df = pd.read_csv(url)

    # কলাম clean
    df.columns = df.columns.astype(str).str.strip()

    if 'Order Date' not in df.columns:
        raise ValueError("'Order Date' column not found in this sheet tab.")

    # Order Collector না থাকলে Agent report ভাঙবে না
    if 'Order Collector' not in df.columns:
        df['Order Collector'] = "Unknown"

    # নামের আগে-পরে ফাঁকা জায়গা থাকলে একই এজেন্ট দুইবার না আসে
    df['Order Collector'] = df['Order Collector'].where(
        df['Order Collector'].isna(),
        df['Order Collector'].astype(str).str.strip()
    )

    df['Order Date'] = pd.to_datetime(df['Order Date'], dayfirst=True, errors='coerce')
    df = df.dropna(subset=['Order Date'])

    # প্রয়োজনীয় numeric column
    needed_numeric_cols = [
        'Total Amount',
        'Shipping Charge',
        'Discount',
        'Total Qty',
        'Discount per product',
        'Product Price'
    ]

    for col in needed_numeric_cols:
        if col not in df.columns:
            df[col] = 0
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)

    # Product QTY এবং Product Price-1 to 15 clean
    for i in range(1, 16):
        qty_col = f'Product QTY-{i}'
        price_col = f'Product Price-{i}'

        if qty_col in df.columns:
            df[qty_col] = pd.to_numeric(df[qty_col], errors='coerce').fillna(0).astype(int)

        if price_col in df.columns:
            df[price_col] = pd.to_numeric(df[price_col], errors='coerce').fillna(0).astype(int)

    # Revenue = শেষের Product Price column
    # Fallback: যদি Product Price blank/0 হয়, তাহলে Total Amount - Shipping Charge
    fallback_revenue = df['Total Amount'] - df['Shipping Charge']
    df['Revenue'] = df['Product Price'].where(df['Product Price'] > 0, fallback_revenue)
    df['Revenue'] = pd.to_numeric(df['Revenue'], errors='coerce').fillna(0).astype(int)
    df['Revenue'] = df['Revenue'].clip(lower=0)

    # Total Sales = Revenue + Discount
    df['Total Sales'] = df['Revenue'] + df['Discount']
    df['Total Sales'] = pd.to_numeric(df['Total Sales'], errors='coerce').fillna(0).astype(int)
    df['Total Sales'] = df['Total Sales'].clip(lower=0)

    # Product-wise Sales Price calculation-এর জন্য Unit Discount
    exact_unit_discount = df['Discount'] / df['Total Qty'].where(df['Total Qty'] > 0)
    df['Unit Discount'] = exact_unit_discount.fillna(df['Discount per product']).fillna(0)
    df['Unit Discount'] = df['Unit Discount'].clip(lower=0)

    return df


# সাহায্যকারী ফাংশন: টেবিল প্রসেসিং এবং দশমিক ফিক্স
def process_table_data(df, label_col, val_col, total_val, is_currency=False, limit_15=True):
    if df.empty:
        return df

    df = df.copy()

    numeric_cols = df.select_dtypes(include='number').columns.tolist()
    if label_col in numeric_cols:
        numeric_cols.remove(label_col)

    # % column আগে থেকেই থাকলে formatting loop-এ string percentage convert error হয়।
    # তাই % column numeric formatting list থেকে বাদ রাখা হলো।
    if '%' in numeric_cols:
        numeric_cols.remove('%')

    if limit_15 and len(df) > 15:
        top_df = df.head(14).copy()
        others_dict = {label_col: 'Others'}
        for col in numeric_cols:
            others_dict[col] = df.iloc[14:][col].sum()
        others_row = pd.DataFrame([others_dict])
        final_df = pd.concat([top_df, others_row], ignore_index=True)
    else:
        final_df = df.copy()

    final_df['%'] = (final_df[val_col] / (total_val if total_val > 0 else 1) * 100).map('{:.1f}%'.format)

    total_dict = {label_col: "Total", '%': "100.0%"}
    for col in numeric_cols:
        if col == val_col:
            total_dict[col] = total_val
        else:
            total_dict[col] = final_df[col].sum()

    final_df = pd.concat([final_df, pd.DataFrame([total_dict])], ignore_index=True)

    for col in numeric_cols:
        if col == val_col and is_currency:
            final_df[col] = final_df[col].apply(lambda x: f"৳{int(float(x)):,}" if pd.notna(x) else "")
        else:
            final_df[col] = final_df[col].apply(lambda x: f"{int(float(x)):,}" if pd.notna(x) else "")

    return final_df


# Product table-এর জন্য Sales Price সহ আলাদা data তৈরি
def build_product_long_data(df_in, keep_cols=None):
    keep_cols = [c for c in (keep_cols or []) if c in df_in.columns]
    all_items = []

    for i in range(1, 16):
        name_col = f'Product Name-{i}'
        price_col = f'Product Price-{i}'
        qty_col = f'Product QTY-{i}'

        if name_col in df_in.columns and qty_col in df_in.columns and price_col in df_in.columns:
            temp = df_in[[name_col, price_col, qty_col, 'Unit Discount'] + keep_cols].copy()
            temp = temp.rename(columns={
                name_col: 'Product',
                price_col: 'Unit Price',
                qty_col: 'Qty'
            })

            temp['Product'] = temp['Product'].astype(str).str.strip()
            temp['Qty'] = pd.to_numeric(temp['Qty'], errors='coerce').fillna(0)
            temp['Unit Price'] = pd.to_numeric(temp['Unit Price'], errors='coerce').fillna(0)
            temp['Unit Discount'] = pd.to_numeric(temp['Unit Discount'], errors='coerce').fillna(0)

            temp = temp[
                (temp['Product'] != "0") &
                (temp['Product'] != "") &
                (temp['Product'] != "nan") &
                (temp['Qty'] > 0)
            ]

            # Sales Price = (Product Price - Discount per product) * Product QTY
            temp['Sales Price'] = (temp['Unit Price'] - temp['Unit Discount']).clip(lower=0) * temp['Qty']

            all_items.append(temp[keep_cols + ['Product', 'Qty', 'Sales Price']])

    if all_items:
        return pd.concat(all_items, ignore_index=True)

    return pd.DataFrame(columns=keep_cols + ['Product', 'Qty', 'Sales Price'])


def render_product_report(df_in):
    st.markdown("### Product Sales Analytics")

    product_long = build_product_long_data(df_in)

    if product_long.empty:
        st.info("No product data found.")
        return

    product_stats = product_long.groupby('Product').agg(
        Value=('Qty', 'sum'),
        Sales_Price=('Sales Price', 'sum')
    ).reset_index()

    product_stats['Value'] = product_stats['Value'].round().astype(int)
    product_stats['Sales_Price'] = product_stats['Sales_Price'].round().astype(int)

    product_stats = product_stats.sort_values('Value', ascending=False)

    total_product_qty = int(product_stats['Value'].sum())
    total_product_sales = int(product_stats['Sales_Price'].sum())

    product_stats['%'] = (
        product_stats['Sales_Price'] / (total_product_sales if total_product_sales > 0 else 1) * 100
    )

    c1, c2 = st.columns([2, 1])

    with c1:
        plot_data = product_stats.head(10).copy()

        fig = px.bar(
            plot_data,
            x='Value',
            y='Product',
            orientation='h',
            color='Product',
            color_discrete_sequence=px.colors.qualitative.Vivid,
            text_auto=True,
            custom_data=['Sales_Price', '%']
        )

        fig.update_traces(
            textangle=0,
            textposition='outside',
            texttemplate='%{x:,}',
            hovertemplate=(
                '<b>%{y}</b><br>'
                'Value=%{x:,}<br>'
                'Sales Price=৳%{customdata[0]:,.0f}<br>'
                '%=%{customdata[1]:.1f}%'
                '<extra></extra>'
            )
        )

        dynamic_height = len(plot_data) * 45 + 50
        fig.update_layout(
            height=dynamic_height,
            margin=dict(t=20, b=20, l=10, r=80),
            yaxis={
                'type': 'category',
                'categoryorder': 'array',
                'categoryarray': plot_data['Product'].tolist()
            },
            xaxis=dict(showticklabels=False, title=""),
            showlegend=False
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:
        product_table = product_stats.copy()
        product_table = product_table.rename(columns={'Sales_Price': 'Sales Price'})

        product_table['Sales Price'] = product_table['Sales Price'].apply(lambda x: f"৳{int(x):,}")
        product_table['%'] = product_table['%'].map('{:.1f}%'.format)
        product_table['Value'] = product_table['Value'].apply(lambda x: f"{int(x):,}")

        total_row = pd.DataFrame([{
            'Product': 'Total',
            'Value': f"{total_product_qty:,}",
            'Sales Price': f"৳{total_product_sales:,}",
            '%': "100.0%"
        }])

        product_table = pd.concat([product_table, total_row], ignore_index=True)

        show_copyable_table(
            product_table[['Product', 'Value', 'Sales Price', '%']],
            "product_sales_table"
        )


# Source-wise Order Report with interactive Budget, Rate and GP calculator
# Existing chart colors, bar sizes and earlier reports are not changed.
def render_campaign_order_report(df_in, source_name="Bigganbaksho"):
    st.markdown("### Campaign-wise Order Report")

    if df_in.empty:
        st.info("No campaign-wise order data found.")
        return

    campaign_col = "Campaign" if "Campaign" in df_in.columns else None

    if campaign_col is None:
        st.info("Campaign column not found.")
        return

    work = df_in.copy()
    work[campaign_col] = work[campaign_col].astype(str).str.strip()
    work = work[
        (work[campaign_col] != "") &
        (work[campaign_col] != "nan") &
        (work[campaign_col] != "0")
    ]

    if work.empty:
        st.info("No valid campaign data found.")
        return

    campaign_stats = work.groupby(campaign_col).agg(
        Orders=("Revenue", "count"),
        Qty=("Total Qty", "sum"),
        Value=("Revenue", "sum")
    ).reset_index()

    campaign_stats = campaign_stats.rename(columns={campaign_col: "Campaign"})
    campaign_stats["Orders"] = pd.to_numeric(campaign_stats["Orders"], errors="coerce").fillna(0).astype(int)
    campaign_stats["Qty"] = pd.to_numeric(campaign_stats["Qty"], errors="coerce").fillna(0).astype(int)
    campaign_stats["Value"] = pd.to_numeric(campaign_stats["Value"], errors="coerce").fillna(0)

    total_value = float(campaign_stats["Value"].sum())
    campaign_stats["%"] = campaign_stats["Value"] / (total_value if total_value > 0 else 1) * 100
    campaign_stats = campaign_stats.sort_values("Orders", ascending=False)

    # Same chart style as previous reports; only hover also shows %.
    plot_data = campaign_stats.head(10).copy()

    fig_campaign = px.bar(
        plot_data,
        x="Orders",
        y="Campaign",
        orientation="h",
        color="Campaign",
        color_discrete_sequence=px.colors.qualitative.Vivid,
        text_auto=True,
        custom_data=["Qty", "Value", "%"]
    )

    fig_campaign.update_traces(
        textangle=0,
        textposition="outside",
        texttemplate="%{x:,}",
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Orders=%{x:,}<br>"
            "Qty=%{customdata[0]:,}<br>"
            "Value=৳%{customdata[1]:,.0f}<br>"
            "%=%{customdata[2]:.1f}%"
            "<extra></extra>"
        )
    )

    dynamic_height = len(plot_data) * 45 + 50
    fig_campaign.update_layout(
        height=dynamic_height,
        margin=dict(t=20, b=20, l=10, r=80),
        yaxis={
            "type": "category",
            "categoryorder": "array",
            "categoryarray": plot_data["Campaign"].tolist()
        },
        xaxis=dict(showticklabels=False, title=""),
        showlegend=False
    )

    st.plotly_chart(fig_campaign, use_container_width=True)

    table_rows = campaign_stats[["Campaign", "Orders", "Qty", "Value", "%"]].copy()
    table_rows["Value"] = table_rows["Value"].round().astype(int)
    table_rows["%"] = table_rows["%"].round(1)

    rows_json = json.dumps(table_rows.to_dict(orient="records"), ensure_ascii=False)
    budget_options_json = json.dumps([""] + [f"${i}" for i in range(5, 55, 5)], ensure_ascii=False)
    rate_options_json = json.dumps([""] + [f"৳{i}" for i in range(100, 201)], ensure_ascii=False)
    gp_options_json = json.dumps([""] + [f"{i}%" for i in range(10, 101, 5)], ensure_ascii=False)

    # Bigganbaksho-র key আগের মতোই রাখা হলো, যাতে আগে save করা Budget/Rate/GP হারিয়ে না যায়।
    # Course-এর জন্য আলাদা key, যাতে দুই ট্যাবের input মিশে না যায়।
    if source_name == "Bigganbaksho":
        table_key = clean_key("campaign_order_report")
    else:
        table_key = clean_key(f"campaign_order_report_{source_name}")
    table_height = min(680, max(280, 42 * (len(table_rows) + 2)))

    html = """
<style>
    .wrap-__K__ {
        max-height: __HEIGHT__px;
        overflow: auto;
        border: 1px solid #E0E0E0;
        border-radius: 8px;
        background: white;
        margin-bottom: 8px;
    }
    .wrap-__K__ table {
        width: 100%;
        border-collapse: collapse;
        font-family: 'Segoe UI', sans-serif;
        font-size: 14px;
        color: #111827;
    }
    .wrap-__K__ thead th {
        font-weight: 900 !important;
        color: #000000 !important;
        background: #F8F9FB;
        border: 1px solid #E0E0E0;
        padding: 9px 10px;
        text-align: left;
        position: sticky;
        top: 0;
        z-index: 2;
        white-space: nowrap;
    }
    .wrap-__K__ tbody td {
        border: 1px solid #E8E8E8;
        padding: 7px 8px;
        text-align: left;
        white-space: nowrap;
    }
    .wrap-__K__ tbody tr:last-child td {
        font-weight: 900 !important;
        color: #000000 !important;
        background: #FCFCFC;
    }
    .wrap-__K__ select,
    .wrap-__K__ input {
        border: 1px solid #D1D5DB;
        border-radius: 6px;
        padding: 5px 6px;
        font-size: 13px;
        font-family: 'Segoe UI', sans-serif;
        background: #fff;
    }
    .wrap-__K__ input {
        width: 72px;
    }
    .wrap-__K__ .invalid-input {
        border: 2px solid #EF4444 !important;
        background: #FFF1F2 !important;
    }
    .money-positive {
        color: #047857;
        font-weight: 800;
    }
    .money-negative {
        color: #DC2626;
        font-weight: 800;
    }
    .copy-btn-__K__ {
        background: #FF6600;
        color: white;
        border: none;
        border-radius: 7px;
        padding: 8px 14px;
        font-weight: 700;
        cursor: pointer;
        font-size: 14px;
        margin-top: 4px;
    }
    .note-__K__ {
        font-size: 13px;
        color: #666;
        margin: 0 0 7px 0;
    }
</style>

<div class="note-__K__">
    Budget, Rate, GP% dropdown থেকে select করা যাবে। পাশে blank box-এ English number দিলে সেটাই count হবে। বাংলা সংখ্যা দিলে invalid দেখাবে এবং count হবে না।
</div>

<div class="wrap-__K__">
    <table id="table___K__">
        <thead>
            <tr>
                <th>Campaign</th>
                <th>Orders</th>
                <th>Qty</th>
                <th>Value</th>
                <th>%</th>
                <th>Ad Budget</th>
                <th>Rate</th>
                <th>Total Cost</th>
                <th>GP%</th>
                <th>GP</th>
                <th>Revenue</th>
            </tr>
        </thead>
        <tbody id="body___K__"></tbody>
    </table>
</div>

<button class="copy-btn-__K__" id="copy___K__">📋 Copy full table</button>

<script>
const rows = __ROWS__;
const budgetOptions = __BUDGET_OPTIONS__;
const rateOptions = __RATE_OPTIONS__;
const gpOptions = __GP_OPTIONS__;
const storagePrefix = "bb_campaign_order_calc___K___";

function sourceId(text) {
    return String(text).replace(/[^a-zA-Z0-9]/g, "_");
}

function getSaved(campaign, field) {
    return localStorage.getItem(storagePrefix + sourceId(campaign) + "_" + field) || "";
}

function setSaved(campaign, field, value) {
    localStorage.setItem(storagePrefix + sourceId(campaign) + "_" + field, value || "");
}

function formatMoney(value) {
    const n = Number(value || 0);
    const sign = n < 0 ? "-" : "";
    return sign + "৳" + Math.abs(Math.round(n)).toLocaleString("en-US");
}

function formatNumber(value) {
    return Number(value || 0).toLocaleString("en-US");
}

function formatPercent(value) {
    return Number(value || 0).toFixed(1) + "%";
}

function hasBanglaDigit(text) {
    return /[০-৯]/.test(String(text || ""));
}

function parseEnglishNumber(text) {
    const value = String(text || "").trim();
    if (value === "") return 0;
    if (hasBanglaDigit(value)) return NaN;
    const cleaned = value.replace(/[$৳,%\\s,]/g, "");
    if (cleaned === "") return 0;
    if (!/^-?\\d+(\\.\\d+)?$/.test(cleaned)) return NaN;
    return Number(cleaned);
}

function makeOptions(options, selected) {
    return options.map(opt => `<option value="${opt}" ${opt === selected ? "selected" : ""}>${opt}</option>`).join("");
}

function selectedNumeric(rowIndex, field) {
    const selectEl = document.getElementById(`${field}_select___K___${rowIndex}`);
    const inputEl = document.getElementById(`${field}_input___K___${rowIndex}`);

    const inputValue = inputEl ? inputEl.value : "";
    const selectedValue = selectEl ? selectEl.value : "";

    let value = 0;

    if (inputValue.trim() !== "") {
        value = parseEnglishNumber(inputValue);
        if (Number.isNaN(value)) {
            inputEl.classList.add("invalid-input");
            return 0;
        }
        inputEl.classList.remove("invalid-input");
        return value;
    }

    if (inputEl) inputEl.classList.remove("invalid-input");

    value = parseEnglishNumber(selectedValue);
    if (Number.isNaN(value)) return 0;
    return value;
}

function renderRows() {
    const body = document.getElementById("body___K__");
    body.innerHTML = "";

    rows.forEach((row, index) => {
        const campaign = row.Campaign;
        const budgetSelect = getSaved(campaign, "budget_select");
        const budgetInput = getSaved(campaign, "budget_input");
        const rateSelect = getSaved(campaign, "rate_select");
        const rateInput = getSaved(campaign, "rate_input");
        const gpSelect = getSaved(campaign, "gp_select");
        const gpInput = getSaved(campaign, "gp_input");

        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td>${campaign}</td>
            <td>${formatNumber(row.Orders)}</td>
            <td>${formatNumber(row.Qty)}</td>
            <td>${formatMoney(row.Value)}</td>
            <td>${formatPercent(row["%"])}</td>
            <td>
                <select id="budget_select___K___${index}" data-campaign="${campaign}" data-field="budget_select">
                    ${makeOptions(budgetOptions, budgetSelect)}
                </select>
                $ <input id="budget_input___K___${index}" value="${budgetInput}" placeholder="custom" data-campaign="${campaign}" data-field="budget_input">
            </td>
            <td>
                <select id="rate_select___K___${index}" data-campaign="${campaign}" data-field="rate_select">
                    ${makeOptions(rateOptions, rateSelect)}
                </select>
                ৳ <input id="rate_input___K___${index}" value="${rateInput}" placeholder="custom" data-campaign="${campaign}" data-field="rate_input">
            </td>
            <td id="cost___K___${index}">৳0</td>
            <td>
                <select id="gp_select___K___${index}" data-campaign="${campaign}" data-field="gp_select">
                    ${makeOptions(gpOptions, gpSelect)}
                </select>
                <input id="gp_input___K___${index}" value="${gpInput}" placeholder="custom" data-campaign="${campaign}" data-field="gp_input"> %
            </td>
            <td id="gp_amount___K___${index}">৳0</td>
            <td id="revenue___K___${index}">৳0</td>
        `;
        body.appendChild(tr);
    });

    const totalTr = document.createElement("tr");
    totalTr.innerHTML = `
        <td>Total</td>
        <td id="total_orders___K__">0</td>
        <td id="total_qty___K__">0</td>
        <td id="total_value___K__">৳0</td>
        <td>100.0%</td>
        <td></td>
        <td></td>
        <td id="total_cost___K__">৳0</td>
        <td></td>
        <td id="total_gp___K__">৳0</td>
        <td id="total_revenue___K__">৳0</td>
    `;
    body.appendChild(totalTr);

    document.querySelectorAll("#table___K__ select, #table___K__ input").forEach(el => {
        el.addEventListener("input", () => {
            setSaved(el.dataset.campaign, el.dataset.field, el.value);
            calculateAll();
        });
        el.addEventListener("change", () => {
            setSaved(el.dataset.campaign, el.dataset.field, el.value);
            calculateAll();
        });
    });

    calculateAll();
}

function calculateAll() {
    let totalOrders = 0;
    let totalQty = 0;
    let totalValue = 0;
    let totalCost = 0;
    let totalGp = 0;
    let totalRevenue = 0;

    rows.forEach((row, index) => {
        const budget = selectedNumeric(index, "budget");
        const rate = selectedNumeric(index, "rate");
        const gpPercent = selectedNumeric(index, "gp");

        const cost = budget * rate;
        const gpAmount = Number(row.Value || 0) * gpPercent / 100;
        const revenue = gpAmount - cost;

        totalOrders += Number(row.Orders || 0);
        totalQty += Number(row.Qty || 0);
        totalValue += Number(row.Value || 0);
        totalCost += cost;
        totalGp += gpAmount;
        totalRevenue += revenue;

        document.getElementById(`cost___K___${index}`).innerText = formatMoney(cost);
        document.getElementById(`gp_amount___K___${index}`).innerText = formatMoney(gpAmount);

        const revenueCell = document.getElementById(`revenue___K___${index}`);
        revenueCell.innerText = formatMoney(revenue);
        revenueCell.className = revenue < 0 ? "money-negative" : "money-positive";
    });

    document.getElementById("total_orders___K__").innerText = formatNumber(totalOrders);
    document.getElementById("total_qty___K__").innerText = formatNumber(totalQty);
    document.getElementById("total_value___K__").innerText = formatMoney(totalValue);
    document.getElementById("total_cost___K__").innerText = formatMoney(totalCost);
    document.getElementById("total_gp___K__").innerText = formatMoney(totalGp);

    const totalRevenueCell = document.getElementById("total_revenue___K__");
    totalRevenueCell.innerText = formatMoney(totalRevenue);
    totalRevenueCell.className = totalRevenue < 0 ? "money-negative" : "money-positive";
}

function buildCopyText() {
    const headers = ["Campaign", "Orders", "Qty", "Value", "%", "Ad Budget", "Rate", "Total Cost", "GP%", "GP", "Revenue"];
    const lines = [headers.join("\\t")];

    let totalOrders = 0;
    let totalQty = 0;
    let totalValue = 0;
    let totalCost = 0;
    let totalGp = 0;
    let totalRevenue = 0;

    rows.forEach((row, index) => {
        const budget = selectedNumeric(index, "budget");
        const rate = selectedNumeric(index, "rate");
        const gpPercent = selectedNumeric(index, "gp");

        const cost = budget * rate;
        const gpAmount = Number(row.Value || 0) * gpPercent / 100;
        const revenue = gpAmount - cost;

        totalOrders += Number(row.Orders || 0);
        totalQty += Number(row.Qty || 0);
        totalValue += Number(row.Value || 0);
        totalCost += cost;
        totalGp += gpAmount;
        totalRevenue += revenue;

        lines.push([
            row.Campaign,
            row.Orders,
            row.Qty,
            Math.round(row.Value),
            Number(row["%"]).toFixed(1) + "%",
            budget,
            rate,
            Math.round(cost),
            gpPercent + "%",
            Math.round(gpAmount),
            Math.round(revenue)
        ].join("\\t"));
    });

    lines.push([
        "Total",
        totalOrders,
        totalQty,
        Math.round(totalValue),
        "100.0%",
        "",
        "",
        Math.round(totalCost),
        "",
        Math.round(totalGp),
        Math.round(totalRevenue)
    ].join("\\t"));

    return lines.join("\\n");
}

document.getElementById("copy___K__").onclick = async function() {
    const btn = this;
    try {
        await navigator.clipboard.writeText(buildCopyText());
        btn.innerText = "✅ Copied!";
        setTimeout(() => btn.innerText = "📋 Copy full table", 1300);
    } catch (err) {
        btn.innerText = "Copy failed";
        setTimeout(() => btn.innerText = "📋 Copy full table", 1300);
    }
};
renderRows();
</script>
"""

    html = (
        html
        .replace("__K__", table_key)
        .replace("__HEIGHT__", str(table_height))
        .replace("__ROWS__", rows_json)
        .replace("__BUDGET_OPTIONS__", budget_options_json)
        .replace("__RATE_OPTIONS__", rate_options_json)
        .replace("__GP_OPTIONS__", gp_options_json)
    )

    components.html(html, height=table_height + 95)


# Campaign + Campaign Name রিপোর্ট
# সারসংক্ষেপ টেবিল (Orders, Qty, Total Sales, Discount, Revenue, AOV, Top Products)
# এবং একটা Campaign Name বেছে নিলে তার প্রোডাক্ট-ভিত্তিক বিস্তারিত।
NO_NAME_LABEL = "(No Campaign Name)"


def _clean_text_col(series, blank_label):
    s = series.fillna("").astype(str).str.strip()
    s = s.where(~s.isin(["", "nan", "None", "0"]), blank_label)
    return s


def _short_label(text, limit=45):
    text = str(text)
    return text if len(text) <= limit else text[:limit - 1] + "…"


def render_campaign_name_report(df_in):
    st.markdown('<div class="section-header">Campaign &amp; Campaign Name Report</div>', unsafe_allow_html=True)

    if df_in.empty:
        st.info("No data found.")
        return

    if "Campaign" not in df_in.columns:
        st.info("Campaign column not found.")
        return

    work = df_in.copy()
    work["Campaign"] = _clean_text_col(work["Campaign"], "")
    work = work[work["Campaign"] != ""]

    if "Campaign Name" in work.columns:
        work["Campaign Name"] = _clean_text_col(work["Campaign Name"], NO_NAME_LABEL)
    else:
        work["Campaign Name"] = NO_NAME_LABEL

    if work.empty:
        st.info("No valid campaign data found.")
        return

    # --- Campaign ফিল্টার ---
    campaign_list = sorted(work["Campaign"].unique().tolist())
    sel_campaign = st.selectbox(
        "Filter by Campaign:",
        ["All Campaigns"] + campaign_list,
        key="campaign_name_report_filter"
    )
    if sel_campaign != "All Campaigns":
        work = work[work["Campaign"] == sel_campaign]

    group_cols = ["Campaign", "Campaign Name"]

    stats = work.groupby(group_cols).agg(
        Orders=("Revenue", "count"),
        Qty=("Total Qty", "sum"),
        Total_Sales=("Total Sales", "sum"),
        Discount=("Discount", "sum"),
        Revenue=("Revenue", "sum")
    ).reset_index()

    total_revenue = float(stats["Revenue"].sum())
    stats["AOV"] = (stats["Revenue"] / stats["Orders"].where(stats["Orders"] > 0)).fillna(0)
    stats["%"] = stats["Revenue"] / (total_revenue if total_revenue > 0 else 1) * 100
    stats = stats.sort_values("Revenue", ascending=False)

    # প্রতিটা Campaign Name-এর Top 3 প্রোডাক্ট
    product_long = build_product_long_data(work, keep_cols=group_cols)
    if not product_long.empty:
        prod_grp = product_long.groupby(group_cols + ["Product"])["Qty"].sum().reset_index()
        prod_grp = prod_grp.sort_values("Qty", ascending=False)
        top_products = prod_grp.groupby(group_cols).apply(
            lambda g: ", ".join(f"{p} ({int(q)})" for p, q in zip(g["Product"].head(3), g["Qty"].head(3)))
        ).rename("Top Products").reset_index()
        stats = stats.merge(top_products, on=group_cols, how="left")
    else:
        stats["Top Products"] = ""
    stats["Top Products"] = stats["Top Products"].fillna("")

    # --- চার্ট: Revenue অনুযায়ী Top 10 Campaign Name ---
    plot_data = stats.head(10).copy()
    plot_data["Label"] = [
        _short_label(f"{n} | {c}" if n == NO_NAME_LABEL else n)
        for c, n in zip(plot_data["Campaign"], plot_data["Campaign Name"])
    ]
    # একই ছোট নাম দুইবার হলে chart-এ মিশে না যায়
    plot_data["Label"] = [
        lbl if list(plot_data["Label"]).count(lbl) == 1 else f"{lbl} #{i + 1}"
        for i, lbl in enumerate(plot_data["Label"])
    ]

    fig = px.bar(
        plot_data,
        x="Revenue",
        y="Label",
        orientation="h",
        color="Label",
        color_discrete_sequence=px.colors.qualitative.Vivid,
        text_auto=True,
        custom_data=["Campaign", "Campaign Name", "Orders", "Qty", "%"]
    )
    fig.update_traces(
        textangle=0,
        textposition="outside",
        texttemplate="৳%{x:,}",
        hovertemplate=(
            "<b>%{customdata[1]}</b><br>"
            "Campaign=%{customdata[0]}<br>"
            "Revenue=৳%{x:,.0f}<br>"
            "Orders=%{customdata[2]:,}<br>"
            "Qty=%{customdata[3]:,}<br>"
            "%=%{customdata[4]:.1f}%"
            "<extra></extra>"
        )
    )
    fig.update_layout(
        height=len(plot_data) * 45 + 50,
        margin=dict(t=20, b=20, l=10, r=80),
        yaxis={"type": "category", "categoryorder": "array", "categoryarray": plot_data["Label"].tolist(), "title": ""},
        xaxis=dict(showticklabels=False, title=""),
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)

    # --- সারসংক্ষেপ টেবিল ---
    tot_orders = int(stats["Orders"].sum())
    tot_rev = int(round(total_revenue))
    table = pd.DataFrame({
        "Campaign": stats["Campaign"],
        "Campaign Name": stats["Campaign Name"],
        "Orders": stats["Orders"].map(lambda x: f"{int(x):,}"),
        "Qty": stats["Qty"].map(lambda x: f"{int(x):,}"),
        "Total Sales": stats["Total_Sales"].map(lambda x: f"৳{int(round(x)):,}"),
        "Discount": stats["Discount"].map(lambda x: f"৳{int(round(x)):,}"),
        "Revenue": stats["Revenue"].map(lambda x: f"৳{int(round(x)):,}"),
        "AOV": stats["AOV"].map(lambda x: f"৳{int(round(x)):,}"),
        "%": stats["%"].map("{:.1f}%".format),
        "Top Products": stats["Top Products"],
    })
    total_row = pd.DataFrame([{
        "Campaign": "Total",
        "Campaign Name": "",
        "Orders": f"{tot_orders:,}",
        "Qty": f"{int(stats['Qty'].sum()):,}",
        "Total Sales": f"৳{int(round(stats['Total_Sales'].sum())):,}",
        "Discount": f"৳{int(round(stats['Discount'].sum())):,}",
        "Revenue": f"৳{tot_rev:,}",
        "AOV": f"৳{int(round(tot_rev / tot_orders)) if tot_orders else 0:,}",
        "%": "100.0%",
        "Top Products": "",
    }])
    table = pd.concat([table, total_row], ignore_index=True)
    show_copyable_table(table, "campaign_name_summary_table")

    # --- একটা Campaign Name-এর প্রোডাক্ট বিস্তারিত ---
    st.markdown("### Campaign Name → Product Details")

    option_labels = [f"{n}  [{c}]" for c, n in zip(stats["Campaign"], stats["Campaign Name"])]
    option_keys = list(zip(stats["Campaign"], stats["Campaign Name"]))

    sel_idx = st.selectbox(
        "Select Campaign Name:",
        range(len(option_labels)),
        format_func=lambda i: option_labels[i],
        key="campaign_name_detail_select"
    )
    sel_c, sel_n = option_keys[sel_idx]

    detail_long = product_long[
        (product_long["Campaign"] == sel_c) & (product_long["Campaign Name"] == sel_n)
    ] if not product_long.empty else product_long

    if detail_long.empty:
        st.info("এই Campaign Name-এ কোনো প্রোডাক্ট ডাটা নেই।")
        return

    detail = detail_long.groupby("Product").agg(
        Qty=("Qty", "sum"),
        Sales_Price=("Sales Price", "sum")
    ).reset_index().sort_values("Qty", ascending=False)

    detail_total_sales = float(detail["Sales_Price"].sum())
    detail_table = pd.DataFrame({
        "Product": detail["Product"],
        "Qty": detail["Qty"].map(lambda x: f"{int(x):,}"),
        "Sales Price": detail["Sales_Price"].map(lambda x: f"৳{int(round(x)):,}"),
        "%": (detail["Sales_Price"] / (detail_total_sales if detail_total_sales > 0 else 1) * 100).map("{:.1f}%".format),
    })
    detail_table = pd.concat([detail_table, pd.DataFrame([{
        "Product": "Total",
        "Qty": f"{int(detail['Qty'].sum()):,}",
        "Sales Price": f"৳{int(round(detail_total_sales)):,}",
        "%": "100.0%",
    }])], ignore_index=True)

    show_copyable_table(detail_table, "campaign_name_product_detail")


try:
    # --- হেডার ---
    if os.path.exists(logo_path):
        st.image(logo_path, width=120)

    st.markdown('<div class="main-title">Tele Sales Analytics Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="developer-text">Web App Developed By-Shujoy Shaha</div>', unsafe_allow_html=True)
    st.markdown('<div class="slogan-text">ম্যানুয়েল কাজের দিন শেষ, বিজ্ঞানবাক্সে বাংলাদেশ</div>', unsafe_allow_html=True)
    st.markdown('<div class="vision-text">অন্যরকম বাংলাদেশের স্বপ্ন নিয়ে</div>', unsafe_allow_html=True)

    # --- ফিল্টার ---
    st.sidebar.header("📅 Select Date Range")
    today = datetime.date.today()
    start_date = st.sidebar.date_input("Start Date", today - datetime.timedelta(days=30))
    end_date = st.sidebar.date_input("End Date", today)

    # --- ডাটা সোর্স বাটন (Bigganbaksho / Course / Rokomari Order / Total) ---
    st.sidebar.markdown("<br>", unsafe_allow_html=True)
    for source_name in list(SHEET_SOURCES) + ["Total"]:
        is_active = st.session_state["data_source"] == source_name
        if st.sidebar.button(
            source_name,
            key=f"source_btn_{source_name}",
            type="primary" if is_active else "secondary",
            use_container_width=True
        ):
            st.session_state["data_source"] = source_name
            st.rerun()

    active_source = st.session_state["data_source"]
    if active_source not in SHEET_SOURCES and active_source != "Total":
        active_source = DEFAULT_SOURCE
        st.session_state["data_source"] = DEFAULT_SOURCE

    # শীটে আগে থেকেই 'Source' কলাম আছে, তাই সেটা না বদলে আলাদা 'Data Source' কলাম
    if active_source == "Total":
        # Total = Bigganbaksho + Course + Rokomari Order সব একসাথে
        frames = []
        for src_name, src_url in SHEET_SOURCES.items():
            src_df = load_data(src_url).copy()
            src_df['Data Source'] = src_name
            frames.append(src_df)
        df = pd.concat(frames, ignore_index=True)
    else:
        df = load_data(SHEET_SOURCES[active_source]).copy()
        df['Data Source'] = active_source

    f_df = df[(df['Order Date'].dt.date >= start_date) & (df['Order Date'].dt.date <= end_date)]

    # --- এজেন্ট ফিল্টার (একাধিক এজেন্ট সিলেক্ট করা যাবে) ---
    # কিছু সিলেক্ট না করলে সব এজেন্ট দেখাবে। পুরো ড্যাশবোর্ড এই ফিল্টার মেনে চলবে।
    st.sidebar.markdown("---")
    st.sidebar.header("👥 Select Agents")
    # শুধু সিলেক্ট করা তারিখের মধ্যে যাদের অর্ডার আছে, তারাই লিস্টে আসবে
    # (যারা জব ছেড়ে গেছে, তাদের পুরোনো ডাটা থাকলেও এই সময়ে অর্ডার না থাকলে দেখাবে না)
    agent_options = sorted(
        f_df['Order Collector'].dropna().astype(str).loc[lambda s: s.str.strip() != ""].unique().tolist(),
        key=str.lower
    )
    agent_filter_key = f"agent_filter_{clean_key(active_source)}"

    # তারিখ বদলালে আগে সিলেক্ট করা কেউ নতুন লিস্টে না থাকলে তাকে বাদ দেওয়া হয় (error এড়াতে)
    if agent_filter_key in st.session_state:
        st.session_state[agent_filter_key] = [
            a for a in st.session_state[agent_filter_key] if a in agent_options
        ]

    selected_agents = st.sidebar.multiselect(
        "Agents",
        agent_options,
        placeholder="All Agents",
        key=agent_filter_key
    )
    if selected_agents:
        f_df = f_df[f_df['Order Collector'].isin(selected_agents)]
        st.sidebar.caption(f"এই সময়ে {len(agent_options)} জন এজেন্ট · {len(selected_agents)} জন সিলেক্ট করা আছে")
    else:
        st.sidebar.caption(f"এই সময়ে {len(agent_options)} জন এজেন্ট · সবাই দেখাচ্ছে")

    # --- ১. সামারি ---
    total_sales = int(f_df['Total Sales'].sum())
    revenue = int(f_df['Revenue'].sum())
    ords = len(f_df)
    qty = int(f_df['Total Qty'].sum())
    dis = int(f_df['Discount'].sum())

    aov = int(revenue / ords) if ords > 0 else 0
    dis_p = (dis / total_sales * 100) if total_sales > 0 else 0

    c1, c2, c3, c4, c5, c6, c7 = st.columns(7)

    summaries = [
        ("Total Sales", f"৳{total_sales:,}"),
        ("Revenue", f"৳{revenue:,}"),
        ("Orders", f"{ords:,}"),
        ("AOV", f"৳{aov:,}"),
        ("Product Qty", f"{qty:,}"),
        ("Discount", f"৳{dis:,}"),
        ("Discount %", f"{dis_p:.1f}%")
    ]

    for col, (label, value) in zip([c1, c2, c3, c4, c5, c6, c7], summaries):
        col.markdown(
            f"<div class='metric-card'><div class='metric-content'><p class='metric-label'>{label}</p><p class='metric-value'>{value}</p></div></div>",
            unsafe_allow_html=True
        )

    # --- ২. এজেন্ট পারফরম্যান্স ---
    st.markdown('<div class="section-header">Agent Performance (Person-wise)</div>', unsafe_allow_html=True)

    agent_data = f_df.groupby('Order Collector').agg(
        Revenue=('Revenue', 'sum'),
        Orders=('Revenue', 'count'),
        Qty=('Total Qty', 'sum')
    ).reset_index()

    agent_data['%'] = agent_data['Revenue'] / (revenue if revenue > 0 else 1) * 100

    agent_data = agent_data.sort_values('Revenue', ascending=False)

    fig_a = px.bar(
        agent_data,
        x='Revenue',
        y='Order Collector',
        orientation='h',
        color='Order Collector',
        color_discrete_sequence=px.colors.qualitative.Vivid,
        text_auto=True,
        custom_data=['Orders', 'Qty', '%']
    )

    fig_a.update_traces(
        textfont=dict(size=14, color='black'),
        textangle=0,
        textposition='outside',
        texttemplate='৳%{x:,}',
        hovertemplate=(
            '<b>%{y}</b><br>'
            'Revenue=৳%{x:,.0f}<br>'
            'Orders=%{customdata[0]:,}<br>'
            'Qty=%{customdata[1]:,}<br>'
            '%=%{customdata[2]:.1f}%'
            '<extra></extra>'
        )
    )

    agent_fig_height = len(agent_data) * 45 + 70
    fig_a.update_layout(
        height=agent_fig_height,
        margin=dict(t=20, b=40, l=10, r=80),
        yaxis={'categoryorder': 'array', 'categoryarray': agent_data['Order Collector'].tolist()},
        xaxis=dict(tickformat=',d', title="Revenue"),
        showlegend=False
    )

    st.plotly_chart(fig_a, use_container_width=True)

    agent_table = process_table_data(
        agent_data,
        'Order Collector',
        'Revenue',
        revenue,
        is_currency=True,
        limit_15=False
    )

    show_copyable_table(agent_table, "agent_performance_table")

    # --- ৩. বিস্তারিত অ্যানালিটিক্স ড্রপডাউন ---
    st.markdown('<div class="section-header">Detailed Category Analytics</div>', unsafe_allow_html=True)

    sel_agent = st.selectbox(
        "Filter Reports by Agent:",
        ["All Agents"] + sorted(list(f_df['Order Collector'].dropna().unique()))
    )

    p_df_f = f_df if sel_agent == "All Agents" else f_df[f_df['Order Collector'] == sel_agent]

    curr_revenue = p_df_f['Revenue'].sum()
    curr_ords = len(p_df_f)

    # ডাইনামিক রিপোর্ট ফাংশন
    def render_report_dynamic(title, df_in, group_col, val_col, grand_total, is_currency=False, chart_top_10=True, table_limit_15=True):
        st.markdown(f"### {title}")

        if df_in.empty:
            return

        df_work = df_in.copy()

        if group_col not in df_work.columns:
            st.warning(f"{group_col} column not found.")
            return

        df_work[group_col] = df_work[group_col].astype(str).str.replace(r'\.0$', '', regex=True)
        df_work = df_work[(df_work[group_col] != "nan") & (df_work[group_col] != "") & (df_work[group_col] != "0")]

        if df_work.empty:
            return

        stats = df_work.groupby(group_col).agg(
            Value=(val_col, 'sum' if group_col == 'Product' else 'count' if not is_currency else 'sum')
        ).reset_index()

        stats['%'] = stats['Value'] / (grand_total if grand_total > 0 else 1) * 100

        stats = stats.sort_values('Value', ascending=False)
        cat_array = stats[group_col].tolist()

        c1, c2 = st.columns([2, 1])

        with c1:
            plot_data = stats.head(10).copy() if chart_top_10 else stats.copy()

            fig = px.bar(
                plot_data,
                x='Value',
                y=group_col,
                orientation='h',
                color=group_col,
                color_discrete_sequence=px.colors.qualitative.Vivid,
                text_auto=True,
                custom_data=['%']
            )

            fig.update_traces(
                textangle=0,
                textposition='outside',
                texttemplate='৳%{x:,}' if is_currency else '%{x:,}',
                hovertemplate=(
                    '<b>%{y}</b><br>'
                    + ('Revenue=৳%{x:,.0f}<br>' if is_currency else 'Value=%{x:,}<br>')
                    + '%=%{customdata[0]:.1f}%'
                    + '<extra></extra>'
                )
            )

            dynamic_height = len(plot_data) * 45 + 50
            fig.update_layout(
                height=dynamic_height,
                margin=dict(t=20, b=20, l=10, r=80),
                yaxis={'type': 'category', 'categoryorder': 'array', 'categoryarray': cat_array},
                xaxis=dict(showticklabels=False, title=""),
                showlegend=False
            )

            st.plotly_chart(fig, use_container_width=True)

        with c2:
            table_df = process_table_data(
                stats,
                group_col,
                'Value',
                grand_total,
                is_currency,
                limit_15=table_limit_15
            )

            show_copyable_table(table_df, title)

    # ৩. প্রোডাক্ট: chart Top 10, table full with Sales Price
    render_product_report(p_df_f)

    # অন্যান্য কাস্টমার রিপোর্ট: chart Top 10, table full
    render_report_dynamic(
        "Class-wise Distribution",
        p_df_f,
        'Class',
        'Revenue',
        curr_ords,
        chart_top_10=True,
        table_limit_15=False
    )

    render_report_dynamic(
        "Age-wise Distribution",
        p_df_f,
        'Age',
        'Revenue',
        curr_ords,
        chart_top_10=True,
        table_limit_15=False
    )

    render_report_dynamic(
        "Guardian Profession",
        p_df_f,
        'Profession',
        'Revenue',
        curr_ords,
        chart_top_10=True,
        table_limit_15=False
    )

    render_report_dynamic(
        "District-wise Revenue",
        p_df_f,
        'District',
        'Revenue',
        curr_revenue,
        is_currency=True,
        chart_top_10=True,
        table_limit_15=False
    )

    # Campaign-wise Order Report: placed at the very end
    render_campaign_order_report(p_df_f, active_source)

    # Campaign + Campaign Name রিপোর্ট: Campaign Order Report-এর নিচে
    render_campaign_name_report(p_df_f)

except Exception as e:
    st.error(f"Error: {e}")
