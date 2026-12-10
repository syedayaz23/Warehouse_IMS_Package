import streamlit as st
import pandas as pd
import io


st.set_page_config(
    page_title="Warehouse IMS",
    page_icon="📦",
    layout="wide"
)
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0b1220, #142b3d, #1c3b50);
}

[data-testid="stMetric"] {
    background: linear-gradient(135deg, #176b65, #2196a6);
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #45b8ad;
    box-shadow: 0 4px 12px rgba(0,0,0,0.3);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: white !important;
}

.stButton button {
    background: #159b8c;
    color: white;
    border-radius: 10px;
    font-weight: bold;
}

h1, h2, h3 {
    color: #70d6d0 !important;
}
</style>
""", unsafe_allow_html=True)

# ---------------- STOCK ITEM CLASS ----------------

class StockItem:
    def __init__(self, item_id, name, qty, price):
        self.item_id = item_id
        self.name = name
        self._qty = max(0, qty)
        self.price = max(0.0, price)

    @property
    def total_val(self):
        return self._qty * self.price

    def restock(self, amount):
        if amount <= 0:
            raise ValueError("Restock amount must be positive")

        self._qty += amount
        return self._qty


# ---------------- SESSION STORAGE ----------------

if "inventory" not in st.session_state:
    st.session_state.inventory = []

if "next_sku" not in st.session_state:
    st.session_state.next_sku = 101


# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0b1220, #142b3d);
}

[data-testid="stMetric"] {
    background: linear-gradient(135deg, #12304a, #176b65);
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #2a8c83;
    box-shadow: 0 4px 12px rgba(0,0,0,0.25);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: white !important;
}

[data-testid="stMetricValue"] {
    font-size: 28px;
}

.stButton button, .stDownloadButton button {
    background: #176b65;
    color: white;
    border-radius: 10px;
    border: none;
    font-weight: bold;
}

.stButton button:hover, .stDownloadButton button:hover {
    background: #22998c;
    color: white;
}

h1, h2, h3 {
    color: #e5f3ff;
}
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.markdown("""
<div style="
background:linear-gradient(120deg,#12304a,#176b65);
padding:25px;
border-radius:15px;
color:white;
margin-bottom:25px;">

<h1>📦 Warehouse IMS</h1>
<h3>Inventory Management Dashboard</h3>
<p>Manage products, stock and inventory value efficiently.</p>

</div>
""", unsafe_allow_html=True)


# ---------------- DASHBOARD METRICS ----------------

inventory = st.session_state.inventory

total_products = len(inventory)
total_stock = sum(item._qty for item in inventory)
total_value = sum(item.total_val for item in inventory)
low_stock = sum(
    1 for item in inventory if item._qty <= 5
)

st.markdown("""
<style>
[data-testid="stMetric"] {
    background: linear-gradient(135deg, #12304a, #176b65);
    padding: 22px;
    border-radius: 15px;
    color: white;
    border: 1px solid #2a8c83;
}
[data-testid="stMetricLabel"] {
    color: white !important;
}
[data-testid="stMetricValue"] {
    color: white !important;
    font-size: 28px;
}
.stApp {
    background-color: #0e1117;
}

[data-testid="stAppViewContainer"] {
    background-color: #0e1117;
}

[data-testid="stHeader"] {
    background-color: transparent;
}
</style>
""", unsafe_allow_html=True)
st.subheader("📊 Inventory Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Products", total_products)
c2.metric("Total Stock", total_stock)
c3.metric("Inventory Value", f"₹{total_value:,.2f}")
c4.metric("Low Stock Items", low_stock)


st.divider()


# ---------------- PRODUCT REGISTRATION ----------------

st.subheader("➕ Register New Stock Item")

with st.form("register_form"):

    item_name = st.text_input(
        "Item Description",
        placeholder="Enter product name"
    )

    col1, col2 = st.columns(2)

    with col1:
        qty = st.number_input(
            "Stock Quantity",
            min_value=0,
            value=1,
            step=1
        )

    with col2:
        unit_price = st.number_input(
            "Unit Price (Rs.)",
            min_value=0.0,
            value=100.0,
            step=10.0
        )

    register = st.form_submit_button(
        "Register Stock Item",
        use_container_width=True
    )

    if register:

        if not item_name.strip():
            st.error("Please enter product name.")

        else:
            item_id = f"SKU-{st.session_state.next_sku:03d}"

            item = StockItem(
                item_id,
                item_name.strip(),
                qty,
                unit_price
            )

            st.session_state.inventory.append(item)
            st.session_state.next_sku += 1

            st.success(
                f"{item.name} registered successfully!"
            )


st.divider()


# ---------------- RESTOCK MANAGEMENT ----------------

st.subheader("🔄 Restock Management")

inventory = st.session_state.inventory

if inventory:

    products_by_id = {
        item.item_id: item for item in inventory
    }

    with st.form("restock_form"):

        selected_id = st.selectbox(
            "Select Product",
            options=list(products_by_id.keys()),
            format_func=lambda sku:
                f"{sku} - {products_by_id[sku].name}"
        )

        restock_qty = st.number_input(
            "Additional Quantity",
            min_value=1,
            value=1,
            step=1
        )

        restock_button = st.form_submit_button(
            "Update Stock",
            use_container_width=True
        )

        if restock_button:

            selected_item = products_by_id[selected_id]

            try:
                selected_item.restock(restock_qty)

                st.success(
                    f"Stock updated! New quantity: "
                    f"{selected_item._qty}"
                )

            except ValueError as error:
                st.error(str(error))

else:
    st.info("Register a product first to use restock management.")


st.divider()


# ---------------- INVENTORY TABLE ----------------

st.subheader("📋 Product Inventory")

inventory = st.session_state.inventory

if inventory:

    # SEARCH PRODUCT
    search = st.text_input(
        "🔍 Search Product",
        placeholder="Enter product name or SKU..."
    )

    filtered_inventory = [
        item for item in inventory
        if search.lower() in item.name.lower()
        or search.lower() in item.item_id.lower()
    ]

    data = []

    for item in filtered_inventory:
        data.append({
            "Product ID": item.item_id,
            "Product Name": item.name,
            "Quantity": item._qty,
            "Unit Price (Rs.)": item.price,
            "Total Value (Rs.)": item.total_val,
            "Status": (
                "🔴 Low Stock" if item._qty <= 5
                else "🟢 In Stock"
            )
        })

    df = pd.DataFrame(data)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )
# EXCEL DOWNLOAD

    output = io.BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Inventory")

    st.download_button(
        label="📥 Download Excel Report",
        data=output.getvalue(),
        file_name="Warehouse_Inventory.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )
    st.divider()

    # EDIT AND DELETE PRODUCT

    st.subheader("✏️ Manage Products")

    products_by_id = {
        item.item_id: item for item in inventory
    }

    selected_id = st.selectbox(
        "Select Product to Manage",
        options=list(products_by_id.keys()),
        format_func=lambda sku:
            f"{sku} - {products_by_id[sku].name}"
    )

    selected_item = products_by_id[selected_id]

    # EDIT PRODUCT

    with st.expander("✏️ Edit Product Details"):

        with st.form("edit_product_form"):

            new_name = st.text_input(
                "Product Name",
                value=selected_item.name
            )

            new_qty = st.number_input(
                "Quantity",
                min_value=0,
                value=int(selected_item._qty)
            )

            new_price = st.number_input(
                "Unit Price",
                min_value=0.0,
                value=float(selected_item.price)
            )

            update_button = st.form_submit_button(
                "Update Product",
                use_container_width=True
            )

            if update_button:

                if not new_name.strip():
                    st.error("Product name cannot be empty.")

                else:
                    selected_item.name = new_name.strip()
                    selected_item._qty = new_qty
                    selected_item.price = new_price

                    st.success("Product updated successfully!")
                    st.rerun()

    # DELETE PRODUCT

    with st.expander("🗑️ Delete Product"):

        confirm_delete = st.checkbox(
            f"Confirm deletion of {selected_item.name}"
        )

        if st.button(
            "Delete Product",
            type="primary",
            use_container_width=True
        ):

            if confirm_delete:

                st.session_state.inventory = [
                    item for item in st.session_state.inventory
                    if item.item_id != selected_id
                ]

                st.success("Product deleted successfully!")
                st.rerun()

            else:
                st.warning("Please confirm before deleting.")

else:
    st.info("No products registered yet.")
st.divider()

st.markdown("""
<div style="text-align:center; padding:15px; color:gray;">
Warehouse IMS | Built with Python & Streamlit
<br>
Object Oriented Programming Project
</div>
""", unsafe_allow_html=True)