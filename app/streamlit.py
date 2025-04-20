import streamlit as st
import pandas as pd
import requests
import plotly.express as px

# --- CONFIG ---
API_URL = "http://localhost:8000/api/v1/simulate?roaster_capacity=6&packing_machine_capacity=6&worker_capacity=6&contract_generator_iat=50&run_duration=1000&coffee_amount=100&batch_capacity=100&bean_type=%5B%22Arabica%22%2C%20%22Robusta%22%5D&roasting_time=%7B%22Arabica%22%3A%205%2C%20%22Robusta%22%3A%207%7D&n_replications=10"

# --- FETCH DATA ---
def fetch_simulation_data():
    response = requests.get(API_URL)
    if response.status_code == 200:
        return response.json()
    else:
        st.error(f"Fehler beim Abrufen der Daten: {response.status_code}")
        return None

simulation_results = fetch_simulation_data()

if simulation_results:
    df_results = pd.DataFrame(simulation_results)

    st.title("☕ Prozesssimulation Dashboard mit Plotly")

    # --- Define KPIs ---
    kpi_columns = [
        "worker_occupancy",
        "worker_queue_mean",
        "duration_avg",
        "duration_max",
        "duration_min",
        "total_batches",
        "system_throughput",
        "roaster_occupancy",
        "packing_occupancy"
    ]
    bean_columns = ["bean_Arabica_count", "bean_Robusta_count"]

    # --- Show available columns for debug ---
    with st.expander("🔍 Verfügbare Spalten im Ergebnis"):
        st.write(df_results.columns.tolist())

    # --- Create Tabs ---
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📈 KPI Trends",
        "📊 Grouped Duration Bars",
        "☕ Bean Type Count",
        "📈 Throughput",
        "📋 Raw Data",
        "🧮 All-in-One Summary"
    ])

    # --- Tab 1: KPI Trends ---
    with tab1:
        st.header("📈 KPI-Trends über Replications")
        for kpi in kpi_columns:
            fig = px.line(
                df_results,
                x="replication_nr",
                y=kpi,
                markers=True,
                title=f"{kpi.replace('_', ' ').title()} über Replications"
            )
            st.plotly_chart(fig, use_container_width=True)

    # --- Tab 2: Grouped Duration Bars ---
    with tab2:
        st.header("⏱ Dauer-Vergleich (Min, Max, Avg)")
        duration_df = df_results[["replication_nr", "duration_min", "duration_avg", "duration_max"]]
        melted = duration_df.melt(id_vars="replication_nr", var_name="Dauer_Typ", value_name="Wert")

        fig = px.bar(
            melted,
            x="replication_nr",
            y="Wert",
            color="Dauer_Typ",
            barmode="group",
            title="Dauer pro Replication (Min, Avg, Max)"
        )
        st.plotly_chart(fig, use_container_width=True)

    # --- Tab 3: Bean Type Counts ---
    with tab3:
        st.header("☕ Anzahl Batches pro Bohnen-Typ")

        melted = df_results.melt(
            id_vars="replication_nr",
            value_vars=bean_columns,
            var_name="BeanType",
            value_name="Anzahl"
        )
        fig = px.bar(
            melted,
            x="replication_nr",
            y="Anzahl",
            color="BeanType",
            barmode="group",
            title="Anzahl Arabica vs Robusta pro Replication"
        )
        st.plotly_chart(fig, use_container_width=True)

    # --- Tab 4: Throughput ---
    with tab4:
        st.header("📈 Systemdurchsatz")
        fig = px.line(
            df_results,
            x="replication_nr",
            y="system_throughput",
            markers=True,
            title="Durchsatz über Replications"
        )
        st.plotly_chart(fig, use_container_width=True)

    # --- Tab 5: Raw Table ---
    with tab5:
        st.header("📋 Vollständige KPI-Tabelle")
        st.dataframe(df_results.style.format(precision=2), use_container_width=True)

    # --- Tab 6: All-in-One Summary ---
    with tab6:
        st.header("🧮 KPI-Mittelwerte (Zusammenfassung)")
        summary_df = df_results[kpi_columns + bean_columns].mean().reset_index()
        summary_df.columns = ["KPI", "Mittelwert"]
        st.dataframe(summary_df.style.format(precision=2))

else:
    st.warning("Keine Simulationsergebnisse verfügbar. Stelle sicher, dass FastAPI läuft und erreichbar ist.")