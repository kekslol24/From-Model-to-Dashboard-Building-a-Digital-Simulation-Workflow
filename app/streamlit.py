import streamlit as st
import pandas as pd
import requests
import plotly.express as px
import statistics


# --- CONFIG ---
API_URL_ROOT = "http://127.0.0.1:8000/api/v1/simulate"
# API_URL = "http://127.0.0.1:8000/api/v1/simulate?roaster_capacity=2&packing_machine_capacity=1&worker_capacity=2&contract_generator_iat=40&run_duration=1000&coffee_amount=60&batch_capacity=20&bean_type=%5B%22Arabica%22%2C%20%22Robusta%22%5D&roasting_time=%7B%22Arabica%22%3A%204%2C%20%22Robusta%22%3A%208%7D&n_replications=5"

# --- Fetch Data ---
def fetch_simulation_data(params):
    url = API_URL_ROOT + "?" + "&".join([f"{key}={value}" for key, value in params.items()])
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    else:
        st.error(f"Fehler beim Abrufen der Daten: {response.status_code}")
        return None

# --- Streamlit Configuration ---
st.title("🫘 Coffee bean production Simulation Dashboard 🫘")

params = {
    "worker_capacity": st.slider("worker_capacity", 1, 10, 2),
    "n_replications": st.slider("n_replications", 1, 10, 5),
}

simulation_results = fetch_simulation_data(params)

if simulation_results:
    df = pd.DataFrame(simulation_results)

    tab1, tab2, tab3 = st.tabs(["Raw Data (Kommt noch weg)","📈 Overview", "🔍 Detailed for each replication"])

    # --- Tab 1: Overview ---
    with tab1:
        st.subheader("📋 Rohdaten:")
        st.dataframe(df, use_container_width=True)

    # --- Tab 2: Overview ---

    with tab2:
        st.subheader("🧮 Mittelwerte über alle Replikationen")

        # Step 1: Work on a copy so we don't lose the full DataFrame
        df_means = df.copy()

        # Select all numeric columns and exclude 'replication_nr' and 'run'
        numeric_cols = df_means.select_dtypes(include="number").columns
        cols_to_include = numeric_cols.drop(["replication_nr", "run"], errors="ignore")

        mean_df = df_means[cols_to_include].mean().round(2).reset_index()
        mean_df.columns = ["Metrik", "Mittelwert"]
        st.dataframe(mean_df, use_container_width=True)

        # Step 2: Resource Occupancy Summary
        st.subheader("📊 Durchschnittliche Auslastung der Ressourcen")

        avg_worker = df["worker_occupancy"].apply(lambda x: sum(x)/len(x) if isinstance(x, list) and x else None).mean()
        avg_packing = df["packing_occupancy"].mean()
        avg_roaster = df["roaster_occupancy"].mean()

        resource_df = pd.DataFrame({
            "Ressource": ["Worker", "Packing Machine", "Roaster"],
            "Durchschnittliche Auslastung": [avg_worker, avg_packing, avg_roaster]
        })

        fig = px.bar(
            resource_df,
            x="Ressource",
            y="Durchschnittliche Auslastung",
            
        )
        fig.update_yaxes(range=[0, 1], title_text="Auslastung")
        st.plotly_chart(fig, use_container_width=True)

        #Coffe 
        st.subheader("☕Total Arabica/Robusta")

        #Pie Chart of Average Coffee Order Distribution
        arabica_mean = df["bean_Arabica_count"].sum()
        robusta_mean = df["bean_Robusta_count"].sum()
        avg_total_batches = df["total_batches"].sum()

        # Pie Chart of Average Coffee Order Distribution
        coffee_df = pd.DataFrame({
            "Bohnensorte": ["Arabica", "Robusta"],
            "Anzahl": [arabica_mean, robusta_mean]
        })
        st.markdown(f"Total batches:`{avg_total_batches}`")
        fig = px.pie(
            coffee_df,
            names="Bohnensorte",
            values="Anzahl",
            hole=0.4  # Optional: donut style
        )
        st.plotly_chart(fig, use_container_width=True)
                
            

    # --- Tab 3: Detailed Rep View ---
    with tab3:
        st.subheader("🔍 Wähle eine Replikation zur Analyse")
        selected_index = st.selectbox("Replikation wählen:", df.index, format_func=lambda i: f"Replikation {i+1}")
        selected_row = df.loc[selected_index]

        st.markdown(f"### 📄 Kennzahlen für Replikation {selected_index + 1}")
        st.json(selected_row.drop("worker_occupancy").to_dict(), expanded=False)

        # Occupancy Chart
        occupancy_data = selected_row["worker_occupancy"]
        if isinstance(occupancy_data, dict) and "t" in occupancy_data and "Occupancy of Worker.x" in occupancy_data:
            df_occ = pd.DataFrame({
                "Time": list(occupancy_data["t"].values()),
                "Occupancy": list(occupancy_data["Occupancy of Worker.x"].values())
            })
            fig = px.line(df_occ, x="Time", y="Occupancy",
                          title="👷 Arbeiterauslastung über Zeit",
                          labels={"Time": "Zeit", "Occupancy": "Anteil Belegt"},
                          markers=True)
            fig.update_layout(yaxis_range=[0, 1])
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("⚠️ Keine gültigen Occupancy-Daten verfügbar.")

else:
    st.warning("🚫 Keine Simulationsergebnisse verfügbar.")















    # st.subheader("📋 Raw Data:")
    # st.dataframe(df, use_container_width=True)

#     selected_rep = st.selectbox("🔢 Wähle eine Replikation:", df.index)

#     occupancy_data = df.loc[selected_rep, "worker_occupancy"]

#     if isinstance(occupancy_data, dict) and "t" in occupancy_data and "Occupancy of Worker.x" in occupancy_data:
#         # Convert to DataFrame
#         df_occ = pd.DataFrame({
#             "Time": list(occupancy_data["t"].values()),
#             "Occupancy": list(occupancy_data["Occupancy of Worker.x"].values())
#         })

#         # Plot
#         fig = px.line(df_occ, x="Time", y="Occupancy",
#                       title=f"👷 Arbeiterauslastung über Zeit (Replication {selected_rep + 1})",
#                       labels={"Time": "Zeit", "Occupancy": "Anteil Belegt"},
#                       markers=True)
#         fig.update_layout(yaxis_range=[0, 1])  # Optional: Limit y-axis to 0–1 for occupancy
#         st.plotly_chart(fig, use_container_width=True)

#     else:
#         st.warning("⚠️ Ungültige Occupancy-Datenstruktur.")
# else:
#     st.warning("🚫 Keine Simulationsergebnisse verfügbar.")