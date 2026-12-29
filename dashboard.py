import streamlit as st
import pandas as pd

st.set_page_config(page_title="Eco Campus", page_icon="🌿", layout="wide")

BLOCKS = ["Academic", "Computer Lab", "Library", "Canteen", "Hostel"]


# simulated readings for a normal day
def normal_data():
    return pd.DataFrame(
        {
            "Energy (kWh)": [40, 70, 45, 75, 90],
            "Water (L)": [900, 300, 450, 2000, 2500],
            "Bin fill (%)": [45, 40, 25, 42, 58],
            "Empty-room load": [False] * 5,
            "Night leak": [False] * 5,
        },
        index=BLOCKS,
    )


if "data" not in st.session_state:
    st.session_state.data = normal_data()
    st.session_state.scenario = "Normal campus"


def run_scenario(name):
    d = normal_data()
    if name in ("Energy waste", "Multiple issues"):
        d.loc["Computer Lab", "Empty-room load"] = True
        d.loc["Computer Lab", "Energy (kWh)"] = 115
    if name in ("Water leak", "Multiple issues"):
        d.loc["Hostel", "Night leak"] = True
        d.loc["Hostel", "Water (L)"] = 3900
    if name in ("Bin full", "Multiple issues"):
        d.loc["Canteen", "Bin fill (%)"] = 93
    st.session_state.data = d
    st.session_state.scenario = name


def fix(block, column, value):
    st.session_state.data.loc[block, column] = value


# sidebar
st.sidebar.title("🌿 Eco Campus")
page = st.sidebar.radio("Go to", ["Overview", "Energy", "Water", "Waste"])
st.sidebar.divider()
st.sidebar.subheader("Demo control centre")
for name in [
    "Normal campus",
    "Energy waste",
    "Water leak",
    "Bin full",
    "Multiple issues",
]:
    st.sidebar.button(name, on_click=run_scenario, args=(name,), width="stretch")
st.sidebar.caption("Active: " + st.session_state.scenario)

data = st.session_state.data

# alert rules: (page, message, block, column, fixed value)
alerts = []
for block, row in data.iterrows():
    if row["Empty-room load"]:
        alerts.append(
            (
                "Energy",
                f"{block}: power is on in an empty room",
                block,
                "Empty-room load",
                False,
            )
        )
    if row["Night leak"]:
        alerts.append(
            ("Water", f"{block}: possible night leak", block, "Night leak", False)
        )
    if row["Bin fill (%)"] >= 85:
        alerts.append(
            (
                "Waste",
                f"{block}: bin is {row['Bin fill (%)']}% full",
                block,
                "Bin fill (%)",
                5,
            )
        )

st.title(page)

if page == "Overview":
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Eco score", 100 - 25 * len(alerts))
    c2.metric("Energy today", f"{data['Energy (kWh)'].sum()} kWh")
    c3.metric("Water today", f"{data['Water (L)'].sum()} L")
    c4.metric("Average bin fill", f"{data['Bin fill (%)'].mean():.0f}%")
    st.subheader("Block comparison (% of highest)")
    compare = data[["Energy (kWh)", "Water (L)", "Bin fill (%)"]]
    st.bar_chart(compare / compare.max() * 100, stack=False)
    shown = alerts
else:
    column = {"Energy": "Energy (kWh)", "Water": "Water (L)", "Waste": "Bin fill (%)"}[
        page
    ]
    color = {"Energy": "#10b981", "Water": "#38bdf8", "Waste": "#f59e0b"}[page]
    st.bar_chart(data[column], color=color)
    st.dataframe(data[[column]], width="stretch")
    shown = [a for a in alerts if a[0] == page]

st.subheader("Active alerts")
if not shown:
    st.success("No active alerts.")
for _, message, block, column, value in shown:
    left, right = st.columns([4, 1])
    left.error(message)
    right.button("Fix", key=block + column, on_click=fix, args=(block, column, value))

st.info("All values are simulated. No physical sensors are connected yet.")
