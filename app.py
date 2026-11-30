
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO
from datetime import datetime

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Customer Segmentation Dashboard",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# 2. SESSION STATE
# =========================================================

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

# =========================================================
# 3. THEME AND CSS
# =========================================================

if st.session_state.dark_mode:
    background = "#111827"
    card = "#1F2937"
    text_color = "#F9FAFB"
    muted = "#CBD5E1"
    border = "#374151"
    sidebar = "#0B1220"
else:
    background = "#F4F6FA"
    card = "#FFFFFF"
    text_color = "#17243A"
    muted = "#64748B"
    border = "#E2E8F0"
    sidebar = "#17243A"

st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: {background};
        color: {text_color};
    }}

    [data-testid="stSidebar"] {{
        background-color: {sidebar};
    }}

    [data-testid="stSidebar"] * {{
        color: white;
    }}

    h1, h2, h3, h4, p, label {{
        color: {text_color};
    }}

    [data-testid="stWidgetLabel"] p {{
        color: {text_color} !important;
        font-weight: 700 !important;
    }}

    [data-testid="stMetric"] {{
        background-color: {card};
        border: 1px solid {border};
        padding: 18px;
        border-radius: 12px;
    }}

    [data-testid="stMetricLabel"] {{
        color: {muted} !important;
        font-weight: 700;
    }}

    [data-testid="stMetricValue"] {{
        color: {text_color} !important;
    }}

    .main-heading {{
        font-size: 32px;
        font-weight: 800;
        color: {text_color};
    }}

    .sub-heading {{
        color: {muted};
        font-size: 14px;
    }}

    .section-heading {{
        font-size: 21px;
        font-weight: 750;
        color: {text_color};
    }}

    </style>
    """,
    unsafe_allow_html=True
)

# =========================================================
# 4. LOAD DATA
# =========================================================

@st.cache_data
def load_data():
    return pd.read_csv("mall_customers_clustered.csv")


try:
    data = load_data()

except FileNotFoundError:
    st.error(
        "Clustered dataset not found. "
        "Please keep mall_customers_clustered.csv "
        "inside your project folder."
    )
    st.stop()

required_columns = [
    "CustomerID",
    "Gender",
    "Age",
    "Annual Income (k$)",
    "Spending Score (1-100)",
    "Cluster"
]

missing_columns = [
    col for col in required_columns
    if col not in data.columns
]

if missing_columns:
    st.error(f"Missing columns: {missing_columns}")
    st.stop()

data = data.copy()

data["Cluster"] = pd.to_numeric(
    data["Cluster"], errors="coerce"
)

data["Age"] = pd.to_numeric(
    data["Age"], errors="coerce"
)

data["Annual Income (k$)"] = pd.to_numeric(
    data["Annual Income (k$)"], errors="coerce"
)

data["Spending Score (1-100)"] = pd.to_numeric(
    data["Spending Score (1-100)"], errors="coerce"
)

data = data.dropna(subset=required_columns)

if data.empty:
    st.error("No valid customer records are available.")
    st.stop()

data["Cluster"] = data["Cluster"].astype(int)

# =========================================================
# 5. CUSTOMER PERSONA NAMES
# =========================================================

persona_names = {
    0: "Balanced Shoppers",
    1: "Premium Shoppers",
    2: "Enthusiastic Shoppers",
    3: "Selective Shoppers",
    4: "Budget Shoppers"
}

persona_icons = {
    "Balanced Shoppers": "⚖️",
    "Premium Shoppers": "💎",
    "Enthusiastic Shoppers": "🛍️",
    "Selective Shoppers": "🎯",
    "Budget Shoppers": "💰"
}

persona_descriptions = {
    "Balanced Shoppers":
        "Customers with moderate income and moderate spending habits.",

    "Premium Shoppers":
        "Customers with high income and high spending behaviour.",

    "Enthusiastic Shoppers":
        "Customers with lower income but higher spending behaviour.",

    "Selective Shoppers":
        "Customers with high income but relatively lower spending behaviour.",

    "Budget Shoppers":
        "Customers with lower income and lower spending behaviour."
}

marketing_strategies = {
    "Balanced Shoppers":
        "Introduce loyalty programs, seasonal offers and balanced product recommendations.",

    "Premium Shoppers":
        "Promote premium collections, exclusive deals and VIP loyalty rewards.",

    "Enthusiastic Shoppers":
        "Offer attractive discounts, affordable collections and reward points.",

    "Selective Shoppers":
        "Use personalized promotions, exclusive product recommendations and premium offers.",

    "Budget Shoppers":
        "Focus on affordable products, value packs and budget-friendly discounts."
}

data["Persona"] = data["Cluster"].map(
    persona_names
).fillna(
    data["Cluster"].apply(
        lambda x: f"Customer Segment {x}"
    )
)

# =========================================================
# 6. PERSONA STATISTICS
# =========================================================

persona_data = (
    data.groupby(["Cluster", "Persona"])
    .agg(
        Age=("Age", "mean"),
        Income=("Annual Income (k$)", "mean"),
        Spending=("Spending Score (1-100)", "mean"),
        Customer_Count=("CustomerID", "count")
    )
    .reset_index()
    .sort_values("Cluster")
)

# =========================================================
# 7. REPORT GENERATION FUNCTIONS
# =========================================================

def create_excel_report(report_data):

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        report_data.to_excel(
            writer,
            sheet_name="Customer Records",
            index=False
        )

        persona_data.to_excel(
            writer,
            sheet_name="Customer Personas",
            index=False
        )

    output.seek(0)

    return output.getvalue()


def create_pdf_report():

    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle
    )

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet

    output = BytesIO()

    document = SimpleDocTemplate(
        output,
        pagesize=A4
    )

    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph(
            "Mall Customer Segmentation Report",
            styles["Title"]
        )
    )

    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph(
            f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph(
            f"Total Customers: {len(data)}",
            styles["Heading2"]
        )
    )

    elements.append(
        Paragraph(
            f"Total Customer Segments: {data['Cluster'].nunique()}",
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 20))

    table_data = [[
        "Cluster",
        "Persona",
        "Customers",
        "Avg Income",
        "Avg Spending"
    ]]

    for _, row in persona_data.iterrows():

        table_data.append([
            str(int(row["Cluster"])),
            row["Persona"],
            str(int(row["Customer_Count"])),
            f"{row['Income']:.1f}",
            f"{row['Spending']:.1f}"
        ])

    table = Table(
        table_data,
        repeatRows=1
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17243A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("ALIGN", (0, 0), (-1, -1), "CENTER")
        ])
    )

    elements.append(table)

    document.build(elements)

    output.seek(0)

    return output.getvalue()


# =========================================================
# 8. SIDEBAR
# =========================================================

st.sidebar.markdown("# 🛍️ CUSTOMER")
st.sidebar.markdown("# SEGMENTATION")

st.sidebar.caption("CUSTOMER INTELLIGENCE PLATFORM")

st.sidebar.divider()

st.sidebar.markdown("### DISPLAY SETTINGS")

dark_mode = st.sidebar.checkbox(
    "🌙 Dark Mode",
    value=st.session_state.dark_mode
)

if dark_mode != st.session_state.dark_mode:

    st.session_state.dark_mode = dark_mode
    st.rerun()

st.sidebar.divider()

st.sidebar.markdown("### NAVIGATION")

page = st.sidebar.radio(
    "Select Page",
    [
        "Overview",
        "Customer Segments",
        "Persona Explorer",
        "Customer Records"
    ],
    label_visibility="collapsed"
)

st.sidebar.divider()

st.sidebar.markdown("### DATA INFORMATION")

st.sidebar.write(f"Total records: {len(data)}")

st.sidebar.write(
    f"Total segments: {data['Cluster'].nunique()}"
)

st.sidebar.write(
    f"Average customer age: {data['Age'].mean():.1f}"
)

# =========================================================
# 9. MAIN HEADER
# =========================================================

st.markdown(
    '<div class="main-heading">Customer Intelligence Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-heading">Analyze customer behaviour, '
    'discover customer categories and understand shopping patterns.</div>',
    unsafe_allow_html=True
)

st.write("")

# =========================================================
# 10. OVERVIEW PAGE
# =========================================================

if page == "Overview":

    st.markdown("### BUSINESS OVERVIEW")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Customers",
        len(data)
    )

    c2.metric(
        "Customer Segments",
        data["Cluster"].nunique()
    )

    c3.metric(
        "Average Income",
        f"${data['Annual Income (k$)'].mean():.1f}K"
    )

    c4.metric(
        "Average Spending",
        f"{data['Spending Score (1-100)'].mean():.1f}"
    )

    st.write("")

    left, right = st.columns([1.5, 1])

    with left:

        st.markdown("### CUSTOMER SEGMENTATION")

        fig = px.scatter(
            data,
            x="Annual Income (k$)",
            y="Spending Score (1-100)",
            color="Persona",
            hover_data=[
                "CustomerID",
                "Age",
                "Gender"
            ],
            title="Income vs Spending Behaviour"
        )

        fig.update_layout(
            template="plotly_dark" if dark_mode else "plotly_white",
            height=430
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        st.markdown("### CUSTOMER DISTRIBUTION")

        fig2 = px.pie(
            persona_data,
            names="Persona",
            values="Customer_Count",
            hole=0.55,
            title="Customers Across Categories"
        )

        fig2.update_layout(
            template="plotly_dark" if dark_mode else "plotly_white",
            height=430
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

    st.markdown("### CUSTOMER INSIGHTS")

    largest = persona_data.loc[
        persona_data["Customer_Count"].idxmax()
    ]

    highest_spending = persona_data.loc[
        persona_data["Spending"].idxmax()
    ]

    highest_income = persona_data.loc[
        persona_data["Income"].idxmax()
    ]

    a, b, c = st.columns(3)

    a.info(
        f"Largest category: {largest['Persona']} "
        f"({int(largest['Customer_Count'])} customers)"
    )

    b.success(
        f"Highest average spending: "
        f"{highest_spending['Persona']}"
    )

    c.warning(
        f"Highest average income: "
        f"{highest_income['Persona']}"
    )

    st.markdown("### CUSTOMER CATEGORY SUMMARY")

    st.dataframe(
        persona_data.rename(
            columns={
                "Cluster": "Cluster ID",
                "Customer_Count": "Customers",
                "Income": "Average Income (k$)",
                "Spending": "Average Spending",
                "Age": "Average Age"
            }
        ),
        use_container_width=True,
        hide_index=True
    )

# =========================================================
# 11. CUSTOMER SEGMENTS PAGE
# =========================================================

elif page == "Customer Segments":

    st.markdown("### CUSTOMER SEGMENT ANALYSIS")

    selected = st.selectbox(
        "Choose a customer category",
        sorted(data["Persona"].unique())
    )

    group = data[
        data["Persona"] == selected
    ]

    a, b, c, d = st.columns(4)

    a.metric(
        "Customers",
        len(group)
    )

    b.metric(
        "Average Age",
        f"{group['Age'].mean():.1f}"
    )

    c.metric(
        "Average Income",
        f"${group['Annual Income (k$)'].mean():.1f}K"
    )

    d.metric(
        "Average Spending",
        f"{group['Spending Score (1-100)'].mean():.1f}"
    )

    st.info(
        persona_descriptions.get(selected, "")
    )

    fig = px.scatter(
        group,
        x="Annual Income (k$)",
        y="Spending Score (1-100)",
        color="Gender",
        size="Age",
        hover_data=["CustomerID"],
        title=f"{selected} - Customer Behaviour"
    )

    fig.update_layout(
        template="plotly_dark" if dark_mode else "plotly_white",
        height=450
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown("### SEGMENT STATISTICS")

    st.dataframe(
        group[
            [
                "CustomerID",
                "Gender",
                "Age",
                "Annual Income (k$)",
                "Spending Score (1-100)"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

# =========================================================
# 12. PERSONA EXPLORER PAGE
# =========================================================

elif page == "Persona Explorer":

    st.markdown("### CUSTOMER PERSONA EXPLORER")

    st.write(
        "Explore the characteristics of all five customer categories."
    )

    st.markdown("### CUSTOMER PERSONA CARDS")

    for start in range(0, len(persona_data), 2):

        columns = st.columns(2)

        for offset, col in enumerate(columns):

            index = start + offset

            if index >= len(persona_data):
                continue

            row = persona_data.iloc[index]

            persona = row["Persona"]

            icon = persona_icons.get(
                persona,
                "👥"
            )

            with col:

                with st.container(border=True):

                    st.subheader(
                        f"{icon} {persona}"
                    )

                    st.caption(
                        f"Cluster {int(row['Cluster'])}"
                    )

                    st.write(
                        persona_descriptions.get(persona, "")
                    )

                    x, y = st.columns(2)

                    x.metric(
                        "Customers",
                        int(row["Customer_Count"])
                    )

                    y.metric(
                        "Average Age",
                        f"{row['Age']:.1f} years"
                    )

                    x, y = st.columns(2)

                    x.metric(
                        "Average Income",
                        f"${row['Income']:.1f}K"
                    )

                    y.metric(
                        "Average Spending",
                        f"{row['Spending']:.1f}"
                    )

                    st.divider()

                    st.markdown("**Marketing Strategy**")

                    st.write(
                        marketing_strategies.get(
                            persona,
                            "Use personalized customer promotions."
                        )
                    )

    st.write("")

    st.markdown("### CLUSTER COMPARISON")

    fig = px.bar(
        persona_data,
        x="Persona",
        y="Customer_Count",
        color="Persona",
        text="Customer_Count",
        title="Number of Customers in Each Category"
    )

    fig.update_layout(
        template="plotly_dark" if dark_mode else "plotly_white",
        height=430,
        xaxis_title="Customer Category",
        yaxis_title="Number of Customers"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown("### INCOME AND SPENDING COMPARISON")

    comparison = persona_data.melt(
        id_vars=["Persona"],
        value_vars=["Income", "Spending"],
        var_name="Metric",
        value_name="Average Value"
    )

    fig2 = px.bar(
        comparison,
        x="Persona",
        y="Average Value",
        color="Metric",
        barmode="group",
        title="Average Income and Spending by Category"
    )

    fig2.update_layout(
        template="plotly_dark" if dark_mode else "plotly_white",
        height=430
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

# =========================================================
# 13. CUSTOMER RECORDS PAGE
# =========================================================

elif page == "Customer Records":

    st.markdown("### CUSTOMER DATABASE EXPLORER")

    st.markdown("### 🔎 ADVANCED SEARCH & FILTERS")

    with st.container(border=True):

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("**Search by Customer ID**")

            search = st.text_input(
                "Customer ID",
                placeholder="Enter customer ID",
                label_visibility="collapsed"
            )

            st.markdown("**Select Gender**")

            gender_filter = st.multiselect(
                "Gender",
                sorted(data["Gender"].dropna().unique()),
                default=sorted(data["Gender"].dropna().unique()),
                label_visibility="collapsed"
            )

            st.markdown("**Select Age Range**")

            age_range = st.slider(
                "Age",
                int(data["Age"].min()),
                int(data["Age"].max()),
                (
                    int(data["Age"].min()),
                    int(data["Age"].max())
                ),
                label_visibility="collapsed"
            )

        with col2:

            st.markdown("**Select Customer Category**")

            cluster_filter = st.multiselect(
                "Customer Category",
                sorted(data["Persona"].unique()),
                default=sorted(data["Persona"].unique()),
                label_visibility="collapsed"
            )

            st.markdown("**Annual Income Range (k$)**")

            income_range = st.slider(
                "Income",
                float(data["Annual Income (k$)"].min()),
                float(data["Annual Income (k$)"].max()),
                (
                    float(data["Annual Income (k$)"].min()),
                    float(data["Annual Income (k$)"].max())
                ),
                label_visibility="collapsed"
            )

            st.markdown("**Spending Score Range**")

            spending_range = st.slider(
                "Spending",
                float(data["Spending Score (1-100)"].min()),
                float(data["Spending Score (1-100)"].max()),
                (
                    float(data["Spending Score (1-100)"].min()),
                    float(data["Spending Score (1-100)"].max())
                ),
                label_visibility="collapsed"
            )

    # Apply filters

    filtered = data.copy()

    if search.strip():

        if search.strip().isdigit():

            filtered = filtered[
                filtered["CustomerID"] == int(search.strip())
            ]

        else:

            filtered = filtered.iloc[0:0]

    filtered = filtered[
        filtered["Gender"].isin(gender_filter)
    ]

    filtered = filtered[
        filtered["Persona"].isin(cluster_filter)
    ]

    filtered = filtered[
        filtered["Age"].between(
            age_range[0],
            age_range[1]
        )
    ]

    filtered = filtered[
        filtered["Annual Income (k$)"].between(
            income_range[0],
            income_range[1]
        )
    ]

    filtered = filtered[
        filtered["Spending Score (1-100)"].between(
            spending_range[0],
            spending_range[1]
        )
    ]

    st.write("")

    a, b = st.columns(2)

    a.metric(
        "Records Found",
        len(filtered)
    )

    b.metric(
        "Total Customers",
        len(data)
    )

    st.markdown("### FILTERED CUSTOMER RECORDS")

    st.dataframe(
        filtered[
            [
                "CustomerID",
                "Gender",
                "Age",
                "Annual Income (k$)",
                "Spending Score (1-100)",
                "Cluster",
                "Persona"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### DOWNLOAD REPORTS")

    col1, col2, col3 = st.columns(3)

    csv_data = filtered.to_csv(
        index=False
    ).encode("utf-8")

    col1.download_button(
        "⬇ Download CSV",
        data=csv_data,
        file_name="customer_records.csv",
        mime="text/csv",
        use_container_width=True
    )

    excel_data = create_excel_report(filtered)

    col2.download_button(
        "📊 Download Excel",
        data=excel_data,
        file_name="customer_segmentation_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

    try:

        pdf_data = create_pdf_report()

        col3.download_button(
            "📄 Download PDF",
            data=pdf_data,
            file_name="customer_segmentation_report.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    except ImportError:

        col3.warning(
            "Install reportlab to enable PDF downloads."
        )

# =========================================================
# 14. FOOTER
# =========================================================

st.divider()

st.caption(
    "Customer Segmentation | Mall Customer Segmentation "
    "& Persona Explorer | Introduction to Data Science Capstone Project"
)
