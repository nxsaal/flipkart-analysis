import urllib
import pyodbc
import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine, text

# =========================================================
# 1. Page Configuration
# =========================================================
st.set_page_config(
    page_title="Flipkart E-Commerce Analytics",
    page_icon="🛒",
    layout="wide"
)

# =========================================================
# 2. Database Connection & Data Loading
# =========================================================
@st.cache_resource
def get_engine():
    drivers = [d for d in pyodbc.drivers() if "SQL Server" in d]
    driver = drivers[-1] if drivers else "ODBC Driver 17 for SQL Server"
    server = r"Nisaal\SQLEXPRESS"
    database = "flipkart_analytics"

    params = urllib.parse.quote_plus(
        f"DRIVER={{{driver}}};"
        f"SERVER={server};"
        f"DATABASE={database};"
        f"Trusted_Connection=yes;"
        f"TrustServerCertificate=yes;"
    )
    return create_engine(f"mssql+pyodbc:///?odbc_connect={params}")

@st.cache_data
def load_data():
    engine = get_engine()
    df_products = pd.read_sql("SELECT * FROM flipkart_other_products", engine)
    df_sellers = pd.read_sql("SELECT * FROM seller_performance", engine)
    return df_products, df_sellers

df_products, df_sellers = load_data()

# =========================================================
# 3. Sidebar Navigation & Global Filters
# =========================================================
st.sidebar.title("🛒 Flipkart Analytics")
page = st.sidebar.radio(
    "Navigate",
    [
        "Main Dashboard",
        "Analytics",
        "India Distribution",
        "+ Add New Product"
    ]
)

st.sidebar.divider()
st.sidebar.header("Filters")

categories = sorted(df_products["category"].dropna().unique())
selected_categories = st.sidebar.multiselect(
    "Category", options=categories, default=categories
)

min_price = float(df_products["discount_price"].min())
max_price = float(df_products["discount_price"].max())
price_range = st.sidebar.slider(
    "Price Range (₹)",
    min_value=min_price,
    max_value=max_price,
    value=(min_price, max_price)
)

min_rating = st.sidebar.slider("Minimum Rating", 1.0, 5.0, 1.0, 0.1)

filtered_df = df_products[
    (df_products["category"].isin(selected_categories)) &
    (df_products["discount_price"].between(price_range[0], price_range[1])) &
    (df_products["rating"] >= min_rating)
]

# =========================================================
# PAGE 1: Executive Overview
# =========================================================
if page == "Main Dashboard":
    st.title("Main Dashboard")
    st.markdown("Live analytics from **Microsoft SQL Server (SSMS 22) Database**.")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Products", f"{len(filtered_df):,}")
    col2.metric("Avg Selling Price", f"₹{filtered_df['discount_price'].mean():,.0f}" if len(filtered_df) else "₹0")
    col3.metric("Avg Discount", f"{filtered_df['discount_percentage'].mean():.1f}%" if len(filtered_df) else "0%")
    col4.metric("Avg Rating", f"{filtered_df['rating'].mean():.2f} ⭐" if len(filtered_df) else "N/A")

    st.divider()

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Products by Category")
        cat_counts = filtered_df["category"].value_counts().reset_index()
        cat_counts.columns = ["category", "count"]
        fig_cat = px.bar(cat_counts, x="category", y="count", color="category", text_auto=True)
        fig_cat.update_layout(showlegend=False)
        st.plotly_chart(fig_cat, width="stretch")

    with c2:
        st.subheader("Discount Percentage Distribution")
        fig_disc = px.histogram(
            filtered_df, x="discount_percentage", nbins=30,
            color_discrete_sequence=["#2874F0"],
            labels={"discount_percentage": "Discount (%)"}
        )
        fig_disc.update_layout(bargap=0.15)
        st.plotly_chart(fig_disc, width="stretch")

    c3, c4 = st.columns(2)
    with c3:
        st.subheader("Top 10 Brands by Product Count")
        top_brands = filtered_df["brand"].value_counts().head(10).reset_index()
        top_brands.columns = ["brand", "count"]
        fig_brands = px.bar(
            top_brands, x="count", y="brand", orientation="h",
            text_auto=True, color="count", color_continuous_scale="Reds"
        )
        fig_brands.update_layout(yaxis={"categoryorder": "total ascending"}, coloraxis_showscale=False)
        st.plotly_chart(fig_brands, width="stretch")

    with c4:
        st.subheader("Inventory Stock Status")
        stock_counts = filtered_df["stock_status"].value_counts().reset_index()
        stock_counts.columns = ["stock_status", "count"]
        fig_stock = px.pie(
            stock_counts, names="stock_status", values="count",
            hole=0.4, color_discrete_sequence=px.colors.qualitative.Set2
        )
        st.plotly_chart(fig_stock, width="stretch")

# =========================================================
# PAGE 2: Deep-Dive Analytics
# =========================================================
elif page == "Analytics":
    st.title("Pricing & Rating Analytics")

    # Price Tier Segmentation
    tier_df = filtered_df.copy()
    tier_df["price_tier"] = pd.cut(
        tier_df["discount_price"],
        bins=[-1, 1000, 10000, 50000, float("inf")],
        labels=["Budget (<1K)", "Mid-Range (1K-10K)", "Premium (10K-50K)", "Luxury (>50K)"]
    )

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Product Volume by Price Tier")
        tier_counts = tier_df["price_tier"].value_counts().reset_index()
        tier_counts.columns = ["price_tier", "count"]
        fig_tier = px.bar(tier_counts, x="price_tier", y="count", color="price_tier", text_auto=True)
        fig_tier.update_layout(showlegend=False)
        st.plotly_chart(fig_tier, width="stretch")

    with c2:
        st.subheader("Top 10 Sub-Categories by Avg Discount (%)")
        sub_disc = (
            filtered_df.groupby("sub_category")["discount_percentage"]
            .mean().round(1).sort_values(ascending=False).head(10).reset_index()
        )
        fig_sub = px.bar(
            sub_disc, x="discount_percentage", y="sub_category",
            orientation="h", text_auto=True, color="discount_percentage",
            color_continuous_scale="Teal"
        )
        fig_sub.update_layout(yaxis={"categoryorder": "total ascending"}, coloraxis_showscale=False)
        st.plotly_chart(fig_sub, width="stretch")

    st.subheader("Selling Price vs. Rating (Sampled up to 2,000 Products)")
    sample_df = filtered_df.sample(min(2000, len(filtered_df)), random_state=42) if len(filtered_df) else filtered_df
    fig_scatter = px.scatter(
        sample_df, x="discount_price", y="rating", color="category",
        hover_data=["product_name", "brand", "discount_percentage"],
        opacity=0.65, labels={"discount_price": "Selling Price (₹)", "rating": "Rating"}
    )
    st.plotly_chart(fig_scatter, width="stretch")

    st.subheader("📋 Top Filtered Products")
    st.dataframe(
        filtered_df[[
            "product_id", "product_name", "category", "sub_category", "brand",
            "retail_price", "discount_price", "discount_percentage", "rating", "seller_name"
        ]].sort_values(by="product_id", ascending=False).head(50),
        width="stretch",
        hide_index=True
    )

# =========================================================
# PAGE 3: India Geo Distribution
# =========================================================
elif page == "IndiaDistribution":
    st.title("India Distribution")
    st.caption("Sellers are mapped to major Indian e-commerce fulfillment hubs to visualize regional inventory concentration.")

    # Map sellers deterministically to major Indian hubs
    hubs = [
        ("Bengaluru, Karnataka", 12.9716, 77.5946),
        ("Mumbai, Maharashtra", 19.0760, 72.8777),
        ("Delhi NCR", 28.6139, 77.2090),
        ("Hyderabad, Telangana", 17.3850, 78.4867),
        ("Chennai, Tamil Nadu", 13.0827, 80.2707),
        ("Kolkata, West Bengal", 22.5726, 88.3639),
        ("Pune, Maharashtra", 18.5204, 73.8567),
        ("Ahmedabad, Gujarat", 23.0225, 72.5714),
    ]

    unique_sellers = sorted(df_products["seller_name"].dropna().unique())
    seller_to_hub = {seller: hubs[i % len(hubs)] for i, seller in enumerate(unique_sellers)}

    geo_df = filtered_df.copy()
    geo_df["hub_city"] = geo_df["seller_name"].map(lambda s: seller_to_hub.get(s, hubs[0])[0])
    geo_df["lat"] = geo_df["seller_name"].map(lambda s: seller_to_hub.get(s, hubs[0])[1])
    geo_df["lon"] = geo_df["seller_name"].map(lambda s: seller_to_hub.get(s, hubs[0])[2])

    hub_summary = geo_df.groupby(["hub_city", "lat", "lon"]).agg(
        total_products=("product_id", "count"),
        avg_price=("discount_price", "mean"),
        avg_rating=("rating", "mean")
    ).reset_index()

    fig_map = px.scatter_map(
        hub_summary,
        lat="lat",
        lon="lon",
        size="total_products",
        color="avg_price",
        hover_name="hub_city",
        hover_data={"total_products": True, "avg_price": ":.0f", "avg_rating": ":.2f", "lat": False, "lon": False},
        color_continuous_scale="Plasma",
        size_max=40,
        zoom=3.8,
        center={"lat": 21.1458, "lon": 79.0882},
        map_style="open-street-map"
    )
    fig_map.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0}, height=550)
    st.plotly_chart(fig_map, width="stretch")

    st.subheader("Hub Breakdown Table")
    st.dataframe(
        hub_summary[["hub_city", "total_products", "avg_price", "avg_rating"]]
        .sort_values("total_products", ascending=False),
        width="stretch",
        hide_index=True
    )

# =========================================================
# PAGE 4: Add New Product (Writes to SSMS 22)
# =========================================================
elif page == "+ Add New Product":
    st.title("Add a New Product")
    st.markdown("New products added and automatically update all KPIs, charts, and maps.")

    # Select Category OUTSIDE the form so Sub-Category updates dynamically
    selected_cat = st.selectbox("Category (Strict)", sorted(df_products["category"].dropna().unique()))
    valid_subcats = sorted(df_products[df_products["category"] == selected_cat]["sub_category"].dropna().unique())
    valid_brands = sorted(df_products["brand"].dropna().unique())
    valid_sellers = sorted(df_products["seller_name"].dropna().unique())
    valid_stock = sorted(df_products["stock_status"].dropna().unique())

    with st.form("add_product_form", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            product_name = st.text_input("Product Name", placeholder="e.g., Sony Bravia 55-inch 4K TV")
            sub_category = st.selectbox("Sub-Category", valid_subcats)
            brand = st.selectbox("Brand", valid_brands)
            seller_name = st.selectbox("Seller Name", valid_sellers)

        with col2:
            retail_price = st.number_input("Retail Price (₹)", min_value=10.0, max_value=500000.0, value=5000.0, step=100.0)
            discount_price = st.number_input("Discount Price (₹)", min_value=10.0, max_value=500000.0, value=3500.0, step=100.0)
            rating = st.slider("Rating", 1.0, 5.0, 4.5, 0.1)
            num_reviews = st.number_input("Number of Reviews", min_value=0, max_value=100000, value=250, step=10)
            stock_status = st.selectbox("Stock Status", valid_stock)

        submitted = st.form_submit_button("💾 Save Product to SQL Server", type="primary")

        if submitted:
            if not product_name.strip():
                st.error("Please enter a product name.")
            elif discount_price > retail_price:
                st.error("Discount Price cannot be greater than Retail Price.")
            else:
                discount_amount = round(retail_price - discount_price, 2)
                discount_percentage = round((discount_amount / retail_price) * 100, 2)
                price_difference = discount_amount
                rating_category = "Excellent" if rating >= 4.5 else ("Good" if rating >= 3.8 else "Average")

                engine = get_engine()
                with engine.begin() as conn:
                    next_id = conn.execute(text("SELECT ISNULL(MAX(product_id), 0) + 1 FROM flipkart_other_products")).scalar()
                    insert_sql = text("""
                        INSERT INTO flipkart_other_products (
                            product_id, product_name, category, sub_category, brand,
                            retail_price, discount_price, discount_percentage,
                            discount_amount, price_difference, rating, num_reviews,
                            seller_name, stock_status, rating_category
                        ) VALUES (
                            :product_id, :product_name, :category, :sub_category, :brand,
                            :retail_price, :discount_price, :discount_percentage,
                            :discount_amount, :price_difference, :rating, :num_reviews,
                            :seller_name, :stock_status, :rating_category
                        )
                    """)
                    conn.execute(insert_sql, {
                        "product_id": int(next_id),
                        "product_name": product_name.strip(),
                        "category": selected_cat,
                        "sub_category": sub_category,
                        "brand": brand,
                        "retail_price": float(retail_price),
                        "discount_price": float(discount_price),
                        "discount_percentage": float(discount_percentage),
                        "discount_amount": float(discount_amount),
                        "price_difference": float(price_difference),
                        "rating": float(rating),
                        "num_reviews": int(num_reviews),
                        "seller_name": seller_name,
                        "stock_status": stock_status,
                        "rating_category": rating_category
                    })

                st.cache_data.clear()
                st.success(f"✅ Added **{product_name.strip()}** (ID: `{next_id}`) to SQL Server! All charts and KPIs are now updated.")
                st.rerun()