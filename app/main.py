from fastapi import FastAPI, Query
from typing import Optional
import json  # To help parse string-based JSON into actual objects
from simulation import run_simulation, analyze_results  # Import functions from simulation.py
from dotenv import load_dotenv
import os
app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Hello from FastAPI in Docker!"}


@app.get("/api/v1/simulate")
async def run_simulation_api(
    roaster_capacity: Optional[int] = Query(1, description="Roaster capacity"),
    packing_machine_capacity: Optional[int] = Query(1, description="Packing machine capacity"),
    worker_capacity: Optional[int] = Query(2, description="Worker capacity"),
    contract_generator_iat: Optional[float] = Query(100.0, description="Inter-arrival time for contracts"),
    run_duration: Optional[int] = Query(1000, description="Simulation run duration"),
    coffee_amount: Optional[int] = Query(60, description="Total coffee amount to process"),
    batch_capacity: Optional[int] = Query(20, description="Batch capacity"),
    bean_type: Optional[str] = Query('["Arabica", "Robusta"]', description="Comma-separated list of bean types (as a string)"),
    roasting_time: Optional[str] = Query('{"Arabica": 3, "Robusta": 5}', description="Roasting time for each bean type (as a string)"),
    n_replications: Optional[int] = Query(1, description="Number of replications for the simulation run")
):
    """
    Endpoint to run the simulation.

    Query Parameters:
    - roaster_capacity: int = 6
    - packing_machine_capacity: int = 6
    - worker_capacity: int = 6
    - contract_generator_iat: float = 50.0
    - run_duration: int = 1000
    - coffee_amount: int = 100
    - batch_capacity: int = 100
    - bean_type: list = '["Arabica", "Robusta"]' (as string)
    - roasting_time: dict = '{"Arabica": 5, "Robusta": 7}' (as string)
    - n_replications: int = 1

    Returns:
    JSON response with KPIs and time series data.
    """

    # Parse the 'bean_type' and 'roasting_time' strings into actual Python objects
    bean_type = json.loads(bean_type)  # Convert the string to a list
    roasting_time = json.loads(roasting_time)  # Convert the string to a dictionary

    parameters = {
        "RoasterCapacity": roaster_capacity,
        "PackingMachineCapacity": packing_machine_capacity,
        "WorkerCapacity": worker_capacity,
        "ContractGeneratorIAT": contract_generator_iat,
        "RunDuration": run_duration,
        "CoffeeAmount": coffee_amount,
        "BatchCapacity": batch_capacity,
        "BeanType": bean_type,
        "RoastingTime": roasting_time,
    }

    # Run the simulation and analyze results for each replication
    return [
        {
            "replication_nr": i + 1,
            **analyze_results(run_simulation(i + 1, parameters))  # Run simulation and analyze results
        }
        for i in range(n_replications)
    ]


# if __name__ == "__main__":
#     import uvicorn

#     uvicorn.run(app, host="0.0.0.0", port=8000)


load_dotenv()

if __name__ == "__main__":
    import uvicorn
    host = os.getenv("API_HOST", "localhost")
    port = int(os.getenv("API_PORT", 8000))
    uvicorn.run(app, host=host, port=port)

