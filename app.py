import streamlit as st
import duckdb

st.set_page_config(page_title="Fleetsense", layout="wide")
st.title("Fleetsense - NYC Taxi Demo")
st.caption("Source: NYC TLC | Built by Pranali")

get_parquet_source() = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet"


def build_date_clause(data_filter: str) -> str:
    # Jan 2024 dataset reference end date: 2024-02-01
    if data_filter == "Last 7 days":
        return (
            "tpep_pickup_datetime IS NOT NULL "
            "AND tpep_pickup_datetime >= TIMESTAMP '2024-01-25 00:00:00' "
            "AND tpep_pickup_datetime < TIMESTAMP '2024-02-01 00:00:00'"
        )
    elif data_filter == "Last 30 days":
        return (
            "tpep_pickup_datetime IS NOT NULL "
            "AND tpep_pickup_datetime >= TIMESTAMP '2024-01-02 00:00:00' "
            "AND tpep_pickup_datetime < TIMESTAMP '2024-02-01 00:00:00'"
        )
    else:
        return (
            "tpep_pickup_datetime IS NOT NULL "
            "AND tpep_pickup_datetime >= TIMESTAMP '2024-01-01 00:00:00' "
            "AND tpep_pickup_datetime < TIMESTAMP '2024-02-01 00:00:00'"
        )


@st.cache_data
def load_kpis(data_filter: str, min_trips: int):
    where_clause = build_date_clause(data_filter)
    con = duckdb.connect(":memory:")
    query = f"""
    WITH filtered_trips AS (
        SELECT PULocationID, fare_amount
        FROM read_parquet('{URL}')
        WHERE {where_clause}
          AND PULocationID IS NOT NULL
          AND fare_amount IS NOT NULL
    ),
    valid_zones AS (
        SELECT PULocationID
        FROM filtered_trips
        GROUP BY PULocationID
        HAVING COUNT(*) >= {min_trips}
    )
    SELECT
        COUNT(*) AS total_trips,
        COALESCE(SUM(f.fare_amount), 0) AS total_revenue,
        COUNT(DISTINCT f.PULocationID) AS zones
    FROM filtered_trips f
    INNER JOIN valid_zones v ON f.PULocationID = v.PULocationID
    """
    total_trips, total_revenue, zones = con.execute(query).fetchone()
    return total_trips, total_revenue, zones


@st.cache_data
def load_zones(data_filter: str, min_trips: int):
    where_clause = build_date_clause(data_filter)
    con = duckdb.connect(":memory:")
    query = f"""
    SELECT
        PULocationID AS Zone_ID,
        COUNT(*) AS Trips,
        ROUND(SUM(fare_amount), 2) AS Revenue
    FROM read_parquet('{URL}')
    WHERE {where_clause}
      AND PULocationID IS NOT NULL
      AND fare_amount IS NOT NULL
    GROUP BY PULocationID
    HAVING COUNT(*) >= {min_trips}
    ORDER BY Trips DESC
    LIMIT 10
    """
    return con.execute(query).df()


@st.cache_data
def load_daily(data_filter: str, min_trips: int):
    where_clause = build_date_clause(data_filter)
    con = duckdb.connect(":memory:")
    query = f"""
    WITH daily_counts AS (
        SELECT
            CAST(tpep_pickup_datetime AS DATE) AS day,
            COUNT(*) AS Trips
        FROM read_parquet('{URL}')
        WHERE {where_clause}
        GROUP BY day
    )
    SELECT day, Trips
    FROM daily_counts
    WHERE Trips >= {min_trips}
    ORDER BY day
    """
    return con.execute(query).df()


st.sidebar.header("Filters")
data_filter = st.sidebar.selectbox("Data Range", ["All", "Last 30 days", "Last 7 days"])
min_trips = st.sidebar.slider("Min Trips", 0, 100000, 0, step=1000)
st.sidebar.success(f"Active filters: {data_filter} | Min Trips: {min_trips:,}")

with st.spinner("Loading real Jan 2024 data..."):
    total_trips, total_revenue, zones = load_kpis(data_filter, min_trips)
    df = load_zones(data_filter, min_trips)
    daily = load_daily(data_filter, min_trips)

col1, col2, col3 = st.columns(3)
col1.metric("Total Trips", f"{total_trips:,}")
col2.metric("Total Revenue", f"${total_revenue:,.0f}")
col3.metric("Zones", f"{zones:,}")

st.subheader("Top 10 Pickup Zones - Jan 2024 Real Data")
st.dataframe(df, use_container_width=True)
if not df.empty:
    st.bar_chart(df.set_index("Zone_ID")[["Trips", "Revenue"]])
else:
    st.warning("No zones match the current filter criteria.")

st.subheader("Daily Trips - Jan 2024")
if not daily.empty:
    st.bar_chart(daily.set_index("day")["Trips"])
else:
    st.warning("No daily records match the current Min Trips filter.")

st.info("Fleetsense Phase 1 Pranali- Live on Streamlit Cloud | Source: NYC TLC")
