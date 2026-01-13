import streamlit as st
import pandas as pd
import mysql.connector

#python -m streamlit run step5_streamlit/app.py
# DATABASE CONNECTION

def run_query(query):
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234",
            database="seismic_db"
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return rows
    except Exception as e:
        return f"❌ Error running query: {e}"



# ALL 30 SQL QUERIES 

query_list = {
    "1️. Top 10 Strongest Earthquakes":
        """SELECT id, place, mag, time, country, continent
           FROM earthquakes ORDER BY mag DESC LIMIT 10;""",

    "2️. Top 10 Deepest Earthquakes":
        """SELECT id, place, depth_km, mag, country
           FROM earthquakes ORDER BY depth_km DESC LIMIT 10;""",

    "3️. Shallow Quakes (<70km) with Magnitude > 7.5":
        """SELECT id, place, mag, depth_km, country
           FROM earthquakes
           WHERE depth_km < 70 AND mag > 7.5;""",

    "4️. Average Depth per Continent":
        """SELECT continent, AVG(depth_km) AS avg_depth
           FROM earthquakes GROUP BY continent;""",

    "5️. Average Magnitude per Magnitude Type":
        """SELECT magType, AVG(mag) AS avg_mag
           FROM earthquakes GROUP BY magType;""",

    "6️. Year with Most Earthquakes":
        """SELECT year, COUNT(*) AS total
           FROM earthquakes GROUP BY year ORDER BY total DESC;""",

    "7️. Month with Highest Earthquakes":
        """SELECT month, COUNT(*) AS total
           FROM earthquakes GROUP BY month ORDER BY total DESC;""",

    "8️. Day of Week with Most Earthquakes":
        """SELECT DAYNAME(time) AS day, COUNT(*) AS total
           FROM earthquakes
           GROUP BY DAYNAME(time)
           ORDER BY total DESC;""",

    "9️. Earthquakes per Hour":
        """SELECT hour, COUNT(*) AS total
           FROM earthquakes GROUP BY hour ORDER BY hour;""",

    "1️0️. Most Active Reporting Network":
        """SELECT net, COUNT(*) AS total
           FROM earthquakes GROUP BY net ORDER BY total DESC;""",

    "1️1️. Places with Highest Casualties (If Available)":
        """SELECT place, sig AS significance
           FROM earthquakes
           ORDER BY sig DESC
           LIMIT 5;""",

    "1️2️. Economic Loss per Continent (If Available)":
        """SELECT continent, COUNT(*) AS tsunami_events
           FROM earthquakes
           WHERE is_tsunami = 1
           GROUP BY continent;""",

    "1️3️. Average Economic Loss by Alert Level":
        """SELECT status, AVG(mag) AS avg_mag
           FROM earthquakes
           GROUP BY status;""",

    "1️4️. Reviewed vs Automatic Earthquakes":
        """SELECT status, COUNT(*) AS total
           FROM earthquakes GROUP BY status;""",

    "1️5️. Count by Event Type":
        """SELECT type, COUNT(*) AS total
           FROM earthquakes GROUP BY type;""",

    "1️6️. Count by Data Types (types column)":
        """SELECT types, COUNT(*) AS total
           FROM earthquakes GROUP BY types ORDER BY total DESC;""",

    "1️7️. Average RMS & GAP per Continent":
        """SELECT continent, AVG(rms) AS avg_rms, AVG(gap) AS avg_gap
           FROM earthquakes GROUP BY continent;""",

    "1️8️. Events with High Station Coverage (nst > 50)":
        """SELECT id, place, mag, nst
           FROM earthquakes WHERE nst > 50;""",

    "1️9️. Tsunamis per Year":
        """SELECT year, COUNT(*) AS tsunamis
           FROM earthquakes
           WHERE is_tsunami = 1
           GROUP BY year;""",

    "2️0️. Count by Alert Levels":
        """SELECT status, COUNT(*) AS total
           FROM earthquakes
           GROUP BY status;""",

    "2️1️. Top 5 Countries with Highest Avg Magnitude (10 years)":
        """SELECT country, AVG(mag) AS avg_mag
           FROM earthquakes
           WHERE year >= YEAR(CURDATE()) - 10
           GROUP BY country
           ORDER BY avg_mag DESC LIMIT 5;""",

    "2️2️. Countries with Both Shallow & Deep Quakes in Same Month":
        """SELECT country, month
           FROM (
               SELECT country, month,
               SUM(depth_km < 70) AS shallow,
               SUM(depth_km > 300) AS deep
               FROM earthquakes
               GROUP BY country, month
           ) AS t
           WHERE shallow > 0 AND deep > 0;""",

    "2️3️. Year-over-Year Global Earthquake Growth":
        """SELECT year,
           COUNT(*) AS total,
           LAG(COUNT(*)) OVER (ORDER BY year) AS previous_year,
           (COUNT(*) - LAG(COUNT(*)) OVER (ORDER BY year)) AS growth
           FROM earthquakes
           GROUP BY year;""",

    "2️4️. Top 3 Most Active Seismic Regions":
        """SELECT region,
           COUNT(*) AS frequency,
           AVG(mag) AS avg_mag
           FROM earthquakes
           GROUP BY region
           ORDER BY frequency DESC, avg_mag DESC LIMIT 3;""",

    "2️5️. Avg Depth for Countries Within ±5° Latitude of Equator":
        """SELECT country, AVG(depth_km) AS avg_depth
           FROM earthquakes
           WHERE latitude BETWEEN -5 AND +5
           GROUP BY country;""",

    "2️6️. Countries with Highest Shallow/Deep Ratio":
        """SELECT country,
           SUM(depth_km < 70) /
           NULLIF(SUM(depth_km > 300), 0) AS shallow_deep_ratio
           FROM earthquakes
           GROUP BY country
           ORDER BY shallow_deep_ratio DESC;""",

    "2️7️. Avg Magnitude Difference (Tsunami vs Non-Tsunami)":
        """SELECT
            (SELECT AVG(mag) FROM earthquakes WHERE is_tsunami = 1) -
            (SELECT AVG(mag) FROM earthquakes WHERE is_tsunami = 0)
            AS magnitude_difference;""",

    "2️8️. Lowest Reliability Events (gap & rms highest)":
        """SELECT id, place, gap, rms
           FROM earthquakes
           ORDER BY gap DESC, rms DESC LIMIT 20;""",

    "2️9️.Compare only STRONG earthquakes":
        """SELECT a.id, b.id, a.mag AS mag1, b.mag AS mag2, a.time, b.time
           FROM earthquakes a
           JOIN earthquakes b
           ON a.id <> b.id
           AND a.mag >= 5.0
           AND b.mag >= 5.0
           AND ABS(TIMESTAMPDIFF(MINUTE, a.time, b.time)) <= 60
           AND ST_Distance_Sphere(
           POINT(a.longitude, a.latitude),
           POINT(b.longitude, b.latitude)
           ) / 1000 <= 50
           ORDER BY a.time
           LIMIT 300;""",

    "3️0️. Regions with Most Deep-Focus Quakes (>300km)":
        """SELECT region, COUNT(*) AS total
           FROM earthquakes
           WHERE depth_km > 300
           GROUP BY region
           ORDER BY total DESC;"""
}




# STREAMLIT UI 

st.title("🌍 Global Seismic Trends: Data-Driven Earthquake Insights.")
st.write("Select a predefined SQL query and click **Run Query** to view the results.")

query_name = st.selectbox("🔽 Choose a Query", list(query_list.keys()))

if st.button("Run Query"):
    sql = query_list[query_name]
    result = run_query(sql)

    if isinstance(result, str):
        st.error(result)
    else:
        df = pd.DataFrame(result)
        st.success(f"✅ Query Executed Successfully – {len(df)} rows")
        st.dataframe(df, use_container_width=True)
