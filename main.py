import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objs as go
from streamlit_option_menu import option_menu


st.set_page_config("Traffic Analysis in Delhi",
                   page_icon="🚗",
                   layout="wide")
#================================= C  S  S  ============================================================================
import streamlit as st

# ===== GOOGLE FONT =====
st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&display=swap" rel="stylesheet">
""", unsafe_allow_html=True)

# ===== COMPLETE UI CSS =====
st.markdown("""
<style>

/* ===== BACKGROUND (INDIA GATE / RED FORT) ===== */
.stApp {
    background: url("india-gate-delhi-2-attr-hero.jfif");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}

/* ===== DARK OVERLAY ===== */
.stApp::before {
    content: "";
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.80);
    z-index: -1;
}

/* ===== GLOBAL FONT ===== */
html, body, [class*="css"] {
    font-family: 'Orbitron', sans-serif;
    color: #e5e7eb;
}

/* ===== HEADINGS ===== */
h1 {
    color: #f97316;
    text-align: center;
    text-shadow: 0 0 10px rgba(249,115,22,0.8),
                 0 0 20px rgba(249,115,22,0.6);
}

h2, h3 {
    color: #fb923c;
}

/* ===== KPI CARDS ===== */
[data-testid="metric-container"] {
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(249, 115, 22, 0.4);
    padding: 15px;
    border-radius: 12px;
    backdrop-filter: blur(12px);
    transition: all 0.3s ease-in-out;
}

/* ===== KPI HOVER EFFECT ===== */
[data-testid="metric-container"]:hover {
    transform: scale(1.05);
    box-shadow: 0 0 20px rgba(249, 115, 22, 0.7);
}

/* ===== SIDEBAR ===== */
section[data-testid="stSidebar"] {
    background: rgba(0, 0, 0, 0.9);
}

/* ===== BUTTONS ===== */
.stButton>button {
    background: linear-gradient(135deg, #f97316, #fb923c);
    color: black;
    border-radius: 10px;
    font-weight: bold;
    transition: 0.3s;
}

.stButton>button:hover {
    transform: scale(1.05);
    box-shadow: 0 0 15px rgba(249, 115, 22, 0.6);
}

/* ===== DATAFRAME ===== */
.stDataFrame {
    background: rgba(255,255,255,0.05);
    border-radius: 10px;
}

/* ===== FADE ANIMATION ===== */
.block-container {
    animation: fadeIn 1s ease-in;
}

@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* ===== SCROLLBAR ===== */
::-webkit-scrollbar {
    width: 8px;
}
::-webkit-scrollbar-thumb {
    background: #f97316;
    border-radius: 10px;
}

/* ===== OPTIONAL GLASS CARD ===== */
.glass-card {
    background: rgba(255,255,255,0.05);
    padding: 20px;
    border-radius: 15px;
    backdrop-filter: blur(12px);
    box-shadow: 0 0 15px rgba(249,115,22,0.3);
}

</style>
""", unsafe_allow_html=True)

#============== L O A D    D A T A======================================================================================
@st.cache_data
def load_data():
    df = pd.read_csv("delhi_traffic_features.csv")
    def peak(x):
        if x in ["Morning","Evening"]:
            return "Peak"
        else :
            return "Non-peak"
    df["peak_hour"] = df["time_of_day"].apply(peak)   # for checking the peak time
    df["congestion_score"] = df["distance_km"] / df["average_speed_kmph"]    #for scatter plotb
    df["trip_duration_min"] = (df["distance_km"] / df["average_speed_kmph"]) * 60  #for delay comparison
    df["route"] = df["start_area"] + " → " + df["end_area"]  #routes
    return df
df = load_data()

#============== S I D E   B A R=========================================================================================
with st.sidebar:
    st.title("Delhi Traffic Analysis")
    st.divider()

    selected = option_menu("Traffic Dashboard",
                           ["📊 Overview","🚗 Traffic Analysis","⏱️ Time Analysis","📍 Location","🚦 Congestion","📰 Dataset"])

#==============F I L T E R   D A T A====================================================================================
st.sidebar.header("🔎 Fiters")

day = st.sidebar.multiselect("Select Day",options=["Weekday","Weekend"],default = ["Weekday","Weekend"])

time = st.sidebar.multiselect("Select Time",options=["Morning Peak","Evening Peak","Afternoon","Night"],default = ["Morning Peak","Evening Peak","Afternoon","Night"])

traffic_levels = df["traffic_density_level"].unique().tolist()
traffic = st.sidebar.multiselect("Traffic Level",options=traffic_levels,default=traffic_levels)

area = st.sidebar.multiselect("Select starting area",options=df["start_area"].unique(),default=df["start_area"].unique())

weather = st.sidebar.multiselect("Weather Condition",options=df["weather_condition"].unique(),default=df["weather_condition"].unique())

filtered_df = df[
    (df["day_of_week"].isin(day)) &
    (df["time_of_day"].isin(time)) &
    (df["weather_condition"].isin(weather)) &
    (df["traffic_density_level"].isin(traffic)) &
    (df["start_area"].isin(area))
]

#=======================================================================================================================

if selected == "📊 Overview":
    st.title("Traffic Analysis")
    st.divider()

    #kpi
    c1,c2,c3 = st.columns(3)
    c1.metric("🚗 Total Trips",len(filtered_df))
    c2.metric("📏 AVG Distance KM",round(filtered_df["distance_km"].mean(),2))
    c3.metric("⚡ AVG Speed",round(filtered_df["average_speed_kmph"].mean(),2))

    #trend (line)
    trend = filtered_df.groupby("time_of_day")["distance_km"].count().reset_index()
    fig1 = px.line(trend, x="time_of_day", y="distance_km", markers=True,
                   title="Traffic Trend by Time of Day")
    st.plotly_chart(fig1, use_container_width=True)

    #bar for traffic level
    traffic_chart = filtered_df["traffic_density_level"].value_counts().reset_index()
    traffic_chart.columns = ["Traffic Level", "Count"]
    fig2 = px.bar(traffic_chart, x="Traffic Level", y="Count",
                  color="Traffic Level",
                  title="Traffic Density Distribution")
    st.plotly_chart(fig2, use_container_width=True)

    #pie for weather impact
    weather_chart = filtered_df["weather_condition"].value_counts().reset_index()
    weather_chart.columns = ["Weather", "Count"]
    fig3 = px.pie(weather_chart, names="Weather", values="Count",
                  title="Weather Distribution")
    st.plotly_chart(fig3, use_container_width=True)

    #bar for routes
    top_routes = filtered_df["route"].value_counts().head(10).reset_index()
    top_routes.columns = ["Route", "Trips"]
    fig4 = px.bar(top_routes, x="Trips", y="Route", orientation="h",
                  title="Top 5 Busy Routes" )
    st.plotly_chart(fig4, use_container_width=True)

#=======================================================================================================================
if selected == "🚗 Traffic Analysis":
    st.title("Traffic Analysis")
    st.divider()

    st.subheader("🌳 Traffic Hierarchy (Treemap)")
    fig6 = px.treemap(
        filtered_df,
        path=["time_of_day", "traffic_density_level"],
        values="distance_km",
        color="traffic_density_level",
        title="Traffic Distribution by Time & Density"
    )
    st.plotly_chart(fig6, use_container_width=True)

    col1,col2 = st.columns(2)
    with col1:
        #area chart
        trend = filtered_df.groupby("time_of_day")["distance_km"].count().reset_index()
        fig6 = px.area(
            trend,
            x="time_of_day",
            y="distance_km",
            title="Traffic Trend (Area View)"
        )
        st.plotly_chart(fig6, use_container_width=True)
    with col2:
        #pie
        fig1 = px.pie(
            filtered_df,
            names="traffic_density_level",
            title="Traffic Distribution",
            hole=0.36
        )
        st.plotly_chart(fig1, use_container_width=True)

    #bubble
    fig2 = px.scatter(
        filtered_df,
        x="average_speed_kmph",
        y="distance_km",
        size="distance_km",
        color="traffic_density_level",
        hover_data=["start_area", "end_area"],
        title="Speed vs Distance (Bubble Analysis)"
    )
    st.plotly_chart(fig2, use_container_width=True)

    #box plot
    fig3 = px.box(
        filtered_df,
        x="weather_condition",
        y="average_speed_kmph",
        color="weather_condition",
        title="Speed Distribution by Weather"
    )
    st.plotly_chart(fig3, use_container_width=True)

    #histo
    fig4 = px.histogram(
        filtered_df,
        x="average_speed_kmph",
        nbins=20,
        title="Speed Distribution"
    )
    st.plotly_chart(fig4, use_container_width=True)

    #heatmap
    heat = filtered_df.groupby(["time_of_day", "traffic_density_level"]).size().reset_index(name="count")
    fig5 = px.density_heatmap(
        heat,
        x="time_of_day",
        y="traffic_density_level",
        z="count",
        title="Traffic Heatmap (Time vs Density)"
    )
    st.plotly_chart(fig5, use_container_width=True)

#=======================================================================================================================
if selected == "⏱️ Time Analysis":
    st.title("⏱Time-Based Traffic Analysis")
    st.divider()

    time_order = ["Morning Peak", "Afternoon", "Evening Peak", "Night"]

    trend = filtered_df.groupby("time_of_day")["distance_km"].count()
    trend = trend.reindex(time_order, fill_value=0).reset_index()

    #line
    fig1 = px.line(
        trend,
        x="time_of_day",
        y="distance_km",
        markers=True,
        title="Traffic Trend by Time of Day"
    )
    st.plotly_chart(fig1, use_container_width=True)

    #heatmap
    heat = filtered_df.groupby(["day_of_week", "time_of_day"]).size().reset_index(name="count")
    fig2 = px.density_heatmap(
        heat,
        x="time_of_day",
        y="day_of_week",
        z="count",
        title="Traffic Heatmap (Day vs Time)"
    )
    st.plotly_chart(fig2, use_container_width=True)

    #avg speed by time (bar)
    speed_time = filtered_df.groupby("time_of_day")["average_speed_kmph"].mean().reset_index()
    fig3 = px.bar(
        speed_time,
        x="time_of_day",
        y="average_speed_kmph",
        color="time_of_day",
        title="Average Speed by Time of Day"
    )
    st.plotly_chart(fig3, use_container_width=True)

    #area
    count_time = filtered_df["time_of_day"].value_counts().reset_index()
    count_time.columns = ["Time", "Trips"]
    fig4 = px.area(
        count_time,
        x="Time",
        y="Trips",
        title="Trip Distribution by Time"
    )
    st.plotly_chart(fig4, use_container_width=True)

#=======================================================================================================================

if selected == "📍 Location":
    st.title("Analysis by Location")
    st.divider()

    col1, col2, col3 = st.columns(3)

    top_start = filtered_df["start_area"].mode()[0]
    col1.metric("📍 Top Start Area", top_start)

    top_end = filtered_df["end_area"].mode()[0]
    col2.metric("🎯 Top End Area", top_end)

    routes = filtered_df.groupby(["start_area", "end_area"]).size().count()
    col3.metric("🛣️ Total Routes", routes)

    #hbar for start loc
    top_start_df = filtered_df["start_area"].value_counts().head(10).reset_index()
    top_start_df.columns = ["Start Area", "Trips"]
    fig1 = px.bar(
        top_start_df,
        x="Trips",
        y="Start Area",
        orientation="h",
        title="Top 10 Start Areas"
    )
    st.plotly_chart(fig1, use_container_width=True)

    #hbar for end loc
    top_end_df = filtered_df["end_area"].value_counts().head(5).reset_index()
    top_end_df.columns = ["End Area", "Trips"]
    fig2 = px.bar(
        top_end_df,
        x="Trips",
        y="End Area",
        orientation="h",
        title="Top 5 End Areas"
    )
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("🌳 Route Distribution (Treemap)")
    fig3 = px.treemap(
        filtered_df,
        path=["start_area", "end_area"],
        values="distance_km",
        color="traffic_density_level",
        title="Traffic Flow by Routes"
    )
    st.plotly_chart(fig3, use_container_width=True)

    fig4 = px.treemap(
        filtered_df,
        path=["start_area", "end_area"],
        values="distance_km",
        color="average_speed_kmph",
        color_continuous_scale="RdYlGn",
        title="Route Efficiency (Speed Based)"
    )
    st.plotly_chart(fig4, use_container_width=True)

    route_df = (
        filtered_df.groupby(["start_area", "end_area"])
        .size()
        .reset_index(name="Trips")
        .sort_values("Trips", ascending=False)
    )
    st.dataframe(route_df.head(10))

#=======================================================================================================================

if selected == "🚦 Congestion":
    st.title("Traffic Congestion Analysis")
    st.divider()

    #sunburst
    fig = px.sunburst(
        filtered_df,
        path=["time_of_day", "traffic_density_level"],
        values="congestion_score",
        color="average_speed_kmph",
        title="Congestion Pattern"
    )
    st.plotly_chart(fig, use_container_width=True)

    #bar weather impact
    weather_cong = filtered_df.groupby("weather_condition")["congestion_score"].mean().reset_index()
    fig4 = px.bar(
        weather_cong,
        x="weather_condition",
        y="congestion_score",
        color="weather_condition",
        title="Weather Impact on Congestion"
    )
    st.plotly_chart(fig4, use_container_width=True)

    #time impact
    time_cong = filtered_df.groupby("time_of_day")["congestion_score"].mean().reset_index()
    fig3 = px.line(
        time_cong,
        x="time_of_day",
        y="congestion_score",
        markers=True,
        title="Congestion by Time of Day"
    )
    st.plotly_chart(fig3, use_container_width=True)

    #heatmap
    heat = filtered_df.groupby(["time_of_day", "traffic_density_level"]).size().reset_index(name="count")
    fig6 = px.density_heatmap(
        heat,
        x="time_of_day",
        y="traffic_density_level",
        z="count",
        title="Congestion Heatmap"
    )
    st.plotly_chart(fig6, use_container_width=True)

#=======================================================================================================================

if selected == "📰 Dataset":
    st.title("📊 Dataset Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Rows", len(filtered_df))
    col2.metric("Total Columns", len(filtered_df.columns))
    col3.metric("Unique Routes", filtered_df["route"].nunique())

    st.subheader("📄 Data Preview")
    st.dataframe(filtered_df)

    st.subheader("🔍 Select Columns")

    selected_cols = st.multiselect(
        "Choose columns to display",
        options=filtered_df.columns,
        default=filtered_df.columns
    )
    st.dataframe(filtered_df[selected_cols])

    st.subheader("🧠 Column Info")
    info_df = pd.DataFrame({
        "Column": filtered_df.columns,
        "Data Type": filtered_df.dtypes.values
    })
    st.dataframe(info_df)

    st.subheader("📈 Statistical Summary")
    st.dataframe(filtered_df.describe())

    csv = filtered_df.to_csv(index=False).encode('utf-8')

    st.download_button(
        label="⬇️ Download Filtered Data",
        data=csv,
        file_name="traffic_data.csv",
        mime="text/csv"
    )