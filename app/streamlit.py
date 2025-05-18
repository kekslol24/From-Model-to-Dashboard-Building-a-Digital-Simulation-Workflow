import streamlit as st
import pandas as pd
import requests
import plotly.express as px
import statistics
import json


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


st.set_page_config(page_title="Coffee Simulation Dashboard", layout="wide")

st.title("🫘 Coffee Bean Production Simulation Dashboard 🫘")

st.markdown("""
Welcome to the **Coffee Bean Production Simulation Dashboard**!  
This tool allows you to simulate a production system for processing coffee orders using different resources like workers, roasters, and packing machines.
The simulation was build as a task in the PA1 ...

### 💡 What does it do?
The simulation models the workflow of coffee contracts being fulfilled through batch roasting and packing. You can:
- Adjust system parameters (like worker capacity, roasting time, etc.)
- Run multiple replications to get statistically robust results
- Analyze key performance indicators like throughput, resource utilization, and batch durations

### 🛠 How to use:
1. Go to the **"Params"** tab to configure the simulation.
2. Simulation should run.
3. Explore the results in the **Charts** or take a look at the raw data in the **Data** tab.

> This simulation is powered by a FastAPI backend and Salabim for discrete-event modeling made by Florian Vollmer and Ruben Schmid
""")




tab1, tab2, tab3 = st.tabs(["⚙️ Parameters","📈 Charts", "📊 Data"])

#----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# --- Tab 1: Config -----------------------------------------------------------------------------------------------------------------
#----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

with tab1:
    st.markdown("## Simulation Configuration")

    # --- Core capacity sliders 
    st.markdown("#### Capacity Settings")
    worker_capacity = st.slider("Worker Capacity", 1, 10, 2)
    roaster_capacity = st.slider("Roaster Capacity", 1, 5, 2)
    packing_machine_capacity = st.slider("Packing Machine Capacity", 1, 5, 2)

    # --- Simulation settings 
    st.markdown("#### Simulation Settings")
    contract_generator_iat = st.slider("Contract Generator IAT", 1, 200, 50)
    n_replications = st.slider("Number of Replications", 10, 1000, 100, step=10)
    run_duration = st.slider("Run Duration", 100, 5000, 1000, step=100)

    # --- Batch settings 
    st.markdown("#### Amount Settings")
    coffee_amount = st.slider("Coffee amount per contract (units)", 10, 200, 60, step=10)
    batch_capacity = st.slider("Batch capacity (units processed per time step)", 5, 100, 20, step=5)

    # --- Roasting time sliders 
    st.markdown("#### Roasting Times")
    arabica_time = st.slider("Arabica Roasting Time", 1, 20, 4)
    robusta_time = st.slider("Robusta Roasting Time", 1, 20, 7)

    # --- Final API parameter dictionary 
    params = {
        "worker_capacity": worker_capacity,
        "roaster_capacity": roaster_capacity,
        "packing_machine_capacity": packing_machine_capacity,
        "contract_generator_iat": contract_generator_iat,
        "n_replications": n_replications,
        "run_duration": run_duration,
        "coffee_amount": coffee_amount,
        "batch_capacity": batch_capacity,
        "bean_type": json.dumps(["Arabica", "Robusta"]),
        "roasting_time": json.dumps({
            "Arabica": arabica_time,
            "Robusta": robusta_time
        }),
    }




simulation_results = fetch_simulation_data(params)

if simulation_results:
    df = pd.DataFrame(simulation_results)
#----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# --- Tab 2: Charts -----------------------------------------------------------------------------------------------------------------
#----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    with tab2:
        st.subheader("🧮 Mean over all replications")


        df_means = df.copy()

        # Select all numeric columns and exclude 'replication_nr' and 'run'

        numeric_cols = df_means.select_dtypes(include="number").columns
        cols_to_include = numeric_cols.drop(["replication_nr", "run"], errors="ignore")

        mean_df = df_means[cols_to_include].mean().round(2).reset_index()
        mean_df.columns = ["Metric", "Mean"]
        st.dataframe(mean_df, use_container_width=True)

        #-----------------------------------------------------------------------------------------------------------------
        st.subheader("Boxplot: Resource occupancy")
        #values
        worker = df["worker_occupancy_mean"]
        packing = df["packing_occupancy_mean"]
        roaster = df["roaster_occupancy_mean"]
        # Long DF -> plotly needs this
        data = (
            [("Worker", v) for v in worker] +
            [("Packing Machine", v) for v in packing] +
            [("Roaster", v) for v in roaster]
        )
        df_box = pd.DataFrame(data, columns=["Resource", "Occupancy"])
        # Plot
        fig = px.box(df_box, x="Resource", y="Occupancy", points="all", title="Resource Utilization per Replication")
        fig.update_layout(yaxis_range=[0, 1])
        st.plotly_chart(fig, use_container_width=True)
       
        st.markdown("""
        ℹ️ **Info:** This boxplot shows the distribution of average occupancy for each resource type (Worker, Packing Machine, Roaster) across all replications.""")

        # #-----------------------------------------------------------------------------------------------------------------
        # st.subheader("Production Summary")
        # total_contracts = df["total_contracts_generated"].sum()
        # total_batches = df["total_batches"].sum()
        # total_finished_contracts = df["total_contracts_finished"].sum()
        # summary_df = pd.DataFrame({
        #     "Metric": ["Contracts Created", "Batches Processed", "Contracts Finished"],
        #     "Total": [total_contracts, total_batches, total_finished_contracts]
        # })
        # st.table(summary_df)

        #-----------------------------------------------------------------------------------------------------------------
        # --- Coffee Section ---
        st.subheader("Distribution Arabica/Robusta")

        # Mean values for pie chart (proportional view)
        arabica_mean = df["bean_Arabica_count"].mean()
        robusta_mean = df["bean_Robusta_count"].mean()
        avg_total_batches = df["total_batches"].mean()

        # Total values for summary display
        arabica_sum = df["bean_Arabica_count"].sum()
        robusta_sum = df["bean_Robusta_count"].sum()
        total_batches = df["total_batches"].sum()
        total_contracts = df["total_contracts_generated"].sum()
        finished_contracts = df["total_contracts_finished"].sum()

        # Pie Chart
        coffee_df = pd.DataFrame({
            "Beantype": ["Arabica", "Robusta"],
            "Mean": [arabica_mean, robusta_mean]
        })
        fig = px.pie(
            coffee_df,
            names="Beantype",
            values="Mean",
            hole=0.4
        )
        st.plotly_chart(fig, use_container_width=True)

        # Markdown with totals
        st.markdown(f"""
        ℹ️ **Info:** This pie chart shows the *mean distribution* of Arabica and Robusta beans per replication.

        __Total__ values across all replications:
        - **Arabica beans**: `{arabica_sum}`
        - **Robusta beans**: `{robusta_sum}`
        - **Contracts generated**: `{total_contracts}`
        - **Total batches processed**: `{total_batches}`
        - **Contracts finished**: `{finished_contracts}`
        """)

        #-----------------------------------------------------------------------------------------------------------------
        st.subheader("Boxplot of batch durations")
        # Collect all durations from all replications into one list
        all_durations = []
        for row in df["batch_durations"]:
            if isinstance(row, list):
                all_durations.extend(row)
        # Create DataFrame
        df_durations = pd.DataFrame({"Duration": all_durations})
        # Boxplot
        fig = px.box(
            df_durations,
            y="Duration",
            points="all",
            title="Distribution of All Batch Durations (All Replications)"
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("""
        ℹ️ **Info:** This boxplot shows the time taken for each batch to be processed across all replications.""")

        #-----------------------------------------------------------------------------------------------------------------  
        st.subheader("Average Waiting Line Length per Resource (All Replications)")
        # Compute averages across all replications
        avg_worker_queue = df["worker_queue_waiting_length_mean"].mean()
        avg_roaster_queue = df["roaster_queue_waiting_length_mean"].mean()
        avg_packing_queue = df["packing_queue_waiting_length_mean"].mean()
        # Create DataFrame for plotting
        queue_summary_df = pd.DataFrame({
            "Resource": ["Worker", "Roaster", "Packing Machine"],
            "Average Queue Length": [avg_worker_queue, avg_roaster_queue, avg_packing_queue]
        })
        # Plot
        fig = px.bar(
            queue_summary_df,
            x="Resource",
            y="Average Queue Length",
            title="Average Waiting Line Length per Resource (Aggregated Over All Replications)"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        **ℹ️ Info:**  
        This chart shows the **average number of batches waiting** in line for each resource (worker, roaster, packing machine)  
        **across all replications** of the simulation.

        - A **higher value** means the resource was a possible **bottleneck**  resulting in the waiting batches.
        - A value near **0** means the resource was almost always available.

        These queue lengths are time-weighted, meaning they're averaged over the entire simulation time.
        """)

        #-----------------------------------------------------------------------------------------------------------------
        # Calculate unused capacity per replication (identical value for each run)
        unused_capacity_per_replication = (df["total_batches"].mean() * batch_capacity) - (df["total_contracts_generated"].mean() * coffee_amount)

        # Display as markdown table
        st.markdown(f"""
        ### 📉 Average Unused Capacity per Replication

        | Metric                     | Value (units) |
        |----------------------------|----------------|
        | Mean Unused Capacity       | `{int(unused_capacity_per_replication)}` |
        """)
        st.markdown("""
        **ℹ️ Info:**  
        This table shows the **average unused machine capacity** per replication due to partially filled batches. """)
#----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# --- Tab 3: All data ---
#----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
with tab3:
    st.subheader("📋 Rawdata:")
    st.dataframe(df, use_container_width=True)




