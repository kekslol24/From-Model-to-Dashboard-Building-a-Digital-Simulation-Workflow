# app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

from roaster_sim import run_simulation, analyze_results
# ---------------------------------
# Parameter-Input über Streamlit
# ---------------------------------
st.title("Kaffeerösterei Simulation ☕")

st.sidebar.header("Simulation Parameter")
coffee_amount = st.sidebar.number_input("Bestellte Kaffeemenge", min_value=1, value=100)
batch_capacity = st.sidebar.number_input("Kapazität pro Batch", min_value=1, value=20)
roaster_capacity = st.sidebar.slider("Röster Kapazität", 1, 10, 1)
packing_machine_capacity = st.sidebar.slider("Abfüllmaschine Kapazität", 1, 10, 1)
worker_capacity = st.sidebar.slider("Anzahl Arbeiter", 1, 10, 2)
roasting_time_arabica = st.sidebar.slider("Röstzeit Arabica", 1, 10, 5)
roasting_time_robusta = st.sidebar.slider("Röstzeit Robusta", 1, 10, 3)
iat = st.sidebar.number_input("Contract-Interarrival-Time", min_value=0.1, value=5.0)
run_duration = st.sidebar.number_input("Simulationsdauer", min_value=10, value=100)
n_replications = st.sidebar.slider("Anzahl Runs", 1, 10, 3)

# ---------------------------------
# Parameter dictionary vorbereiten
# ---------------------------------
paramerters = {
    "CoffeeAmount": coffee_amount,
    "BatchCapacity": batch_capacity,
    "RoasterCapacity": roaster_capacity,
    "PackingMachineCapacity": packing_machine_capacity,
    "WorkerCapacity": worker_capacity,
    "BeanType": ["Arabica", "Robusta"],
    "RoastingTime": {
        "Arabica": roasting_time_arabica,
        "Robusta": roasting_time_robusta,
    },
    "ContractGeneratorIAT": iat,
    "RunDuration": run_duration,
    "n_replications": n_replications,
}


# Wichtig: `paramerters` sollte global oder als Argument übergeben sein
# Ergebnisse sammeln
results = []
for i in range(paramerters["n_replications"]):
    env = run_simulation(i, paramerters)  # Simulation ausführen
    result = analyze_results(env)  # Ergebnisse analysieren
    results.append(result)  # Ergebnisse sammeln

df_results = pd.DataFrame(results)

st.header("📊 Ergebnisse der Simulation")

if not df_results.empty:
    st.subheader("Durchschnittliche Auslastung des Arbeiters pro Run")
    st.line_chart(df_results.set_index("run")["worker_occupancy"])

    st.subheader("Durchschnittliche Warteschlangenlänge der Arbeiter pro Run")
    st.line_chart(df_results.set_index("run")["worker_queue_mean"])

    st.subheader("Durchschnittliche Dauer eines Batches pro Run")
    st.plotly_chart(df_results.set_index("run")["duration_avg"])
else:
    st.warning("Keine Ergebnisse verfügbar. Bitte Simulation ausführen.")