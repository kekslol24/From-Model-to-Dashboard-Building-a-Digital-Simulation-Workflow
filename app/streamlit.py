import streamlit as st
import pandas as pd
import requests

# FastAPI endpoint URL (replace with the actual URL of your FastAPI server)
API_URL = "http://127.0.0.1:8000/api/v1/simulate?roaster_capacity=6&packing_machine_capacity=6&worker_capacity=6&contract_generator_iat=50&run_duration=1000&coffee_amount=100&batch_capacity=100&bean_type=%5B%22Arabica%22%2C%20%22Robusta%22%5D&roasting_time=%7B%22Arabica%22%3A%205%2C%20%22Robusta%22%3A%207%7D&n_replications=6"  # Assuming your FastAPI is running locally on port 8000

# Function to fetch simulation data from the FastAPI endpoint
def fetch_simulation_data():
    # Make a GET request to the FastAPI endpoint
    response = requests.get(API_URL)
    
    # Check if the response is successful
    if response.status_code == 200:
        return response.json()  # Return the JSON data from the response
    else:
        st.error(f"Error: {response.status_code}")
        return None

# Fetch simulation results from the FastAPI server
simulation_results = fetch_simulation_data()

if simulation_results:
    # Convert the JSON result into a DataFrame
    df_results = pd.DataFrame(simulation_results)

    # ---------------------------------
    # Display Results
    # ---------------------------------
    st.header("📊 Ergebnisse der Simulation")

    if not df_results.empty:
        # Worker occupancy chart
        st.subheader("Durchschnittliche Auslastung des Arbeiters pro Run")
        st.line_chart(df_results.set_index("run")["worker_occupancy"])

        # Worker queue length chart
        st.subheader("Durchschnittliche Warteschlangenlänge der Arbeiter pro Run")
        st.line_chart(df_results.set_index("run")["worker_queue_mean"])

        # Duration per batch chart
        st.subheader("Durchschnittliche Dauer eines Batches pro Run")
        st.line_chart(df_results.set_index("run")["duration_avg"])

else:
    st.warning("Keine Ergebnisse verfügbar. Bitte Simulation ausführen.")
