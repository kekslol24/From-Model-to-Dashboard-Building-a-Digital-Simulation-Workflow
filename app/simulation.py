import salabim as sim
import numpy as np
import pandas as pd
from fastapi import FastAPI
from typing import Optional, Dict

app = FastAPI()

# Simulationscode hier einfügen, z.B. deine `Contract`, `Batch` und `run_simulation` Klassen – vorher schon definiert
class Contract(sim.Component):
    def setup(self):
        self.env.contracts_created.append(self)
        self.menge = self.env.parameters["CoffeeAmount"]  # Menge an Kaffee welche bestellt werden
        self.batch_capacity = self.env.parameters["BatchCapacity"]  # Kapazität eines Batches
        self.num_batches = int(self.menge // self.batch_capacity) + (1 if self.menge % self.batch_capacity > 0 else 0)

        #Bean Type und Roasting Time
        # self.bean_type = sim.Pdf(self.env.parameters["BeanType"], probabilities=[1, 1]).sample()
        self.bean_type = sim.Pdf(self.env.parameters["BeanType"], probabilities=np.ones(len(self.env.parameters["BeanType"]))).sample()
        self.roasting_time = self.env.parameters["RoastingTime"][self.bean_type]


    def process(self):
        contract_id = self.name()  # z. B. Contract1, Contract2, ...
        remaining_menge = self.menge
        for i in range(1, self.num_batches + 1):
            batch_menge = min(self.batch_capacity, remaining_menge)
            Batch(
                menge=batch_menge,
                contract_id=contract_id,
                batch_number=i,
                roasting_time= self.roasting_time, 
                bean_type=self.bean_type
            )
            remaining_menge -= batch_menge



class Batch(sim.Component):
    def setup(self, menge, contract_id, batch_number, roasting_time, bean_type):
        self.menge = menge
        self.contract_id = contract_id
        self.batch_number = batch_number
        self.roasting_time = roasting_time
        self.bean_type = bean_type
        


    def process(self):
        log = {}
        self.env.log.append(log)
        
        log["start"] = self.env.now()
        log["menge"] = self.menge
        log["Contract"] = self.contract_id
        log["BatchName"] = f"{self.contract_id}_Batch{self.batch_number}"
        log["BeanType"] = self.bean_type
        

        # Bohnen bereitstellen         
        self.request(self.env.worker)
        self.hold(sim.Triangular(1, 2, 1.5).sample())  # Bohnen werden aus dem Lager genommen und zum Röster gebracht
        # Röster füllen
        self.request(self.env.roaster)
        self.hold(2) # Bohnen werden in den Röster gefüllt
        self.release(self.env.worker)
        # Rösten
        self.hold(self.roasting_time) # Bohnen werden geröstet
        # Röster abkühlen
        self.hold(2)
        # Röster leeren
        self.request(self.env.worker)
        self.hold(sim.Triangular(1, 2, 1.5).sample())
        self.release(self.env.roaster) # Röster wird geleert und die Bohnen werden zur Abfüllanlage gebracht (Automatisch)
        self.hold(1)
        # Abfüllanlage starten
        # Bohnen werden in die Abfüllanlage gefüllt & die Maschine wird gestartet
        self.request(self.env.packing_machine)
        self.release(self.env.worker)
        # Abfüllprozess abwarten
        self.hold(7) #Abfüllprozess
        self.request(self.env.worker)
        self.hold(1) # Maschine wird gestoppt
        self.release(self.env.packing_machine)
        # Bohnen einlagern
        self.hold(sim.Triangular(1, 2, 1.5).sample())  # Bohnen werden in das Lager gebracht
        self.release(self.env.worker)
        
        #Endzeit & Duration loggen 
        log["end"] = self.env.now()
        log["duration"] = log["end"] - log["start"]
        
        
        


def run_simulation(run_number, parameters): # Parameter z.b als Dictionary übergeben. oder Skalare (run_duration, roaster_capacity, etc.)
    # Simulationsumgebung erstellen
    env = sim.Environment(trace=False, random_seed="*")  # Für Seed/Randome
    env.parameters = parameters  # Parameter an die Umgebung übergeben
    env.run_number = run_number
    env.log = []

    # Ressourcen hinzufügen
    env.roaster = sim.Resource(name="Roaster", capacity=parameters["RoasterCapacity"] )              # wie viele Röster gleichzeitig arbeiten können
    env.packing_machine = sim.Resource(name="PackingMachine", capacity=parameters["PackingMachineCapacity"], monitor=True) # wie viele Abfüllmaschinen gleichzeitig arbeiten können
    env.worker = sim.Resource(name="Worker", capacity=parameters["WorkerCapacity"], monitor=True) # wie viele Arbeiter gleichzeitig arbeiten können
    # Contract-Generator hinzufügen
    env.contract_generator = sim.ComponentGenerator(Contract, iat=parameters["ContractGeneratorIAT"]) # Allenfalls noch anpassen
    env.contracts_created = [] #For counting the generated contracts
    # Simulation starten
    env.run(till=parameters["RunDuration"])
    return env

def analyze_results(env):
    df_log = pd.DataFrame(env.log)

    # Batch durations
    batch_durations = df_log["duration"].dropna().tolist()

    # Duration stats
    durations = df_log["duration"].dropna() if "duration" in df_log.columns else pd.Series(dtype=float)
    mean_duration = durations.mean() if not durations.empty else np.nan
    max_duration = durations.max() if not durations.empty else np.nan
    min_duration = durations.min() if not durations.empty else np.nan
    #total_batches = len(df_log)



    
    # Bean type counts
    bean_counts = df_log["BeanType"].value_counts().to_dict() if "BeanType" in df_log.columns else {}

    # Throughput/contracts created and finished
    contracts_created = len(env.contracts_created)
    coffee_amount = env.parameters["CoffeeAmount"]
    batch_capacity = env.parameters["BatchCapacity"]
    expected_batches_per_contract = np.ceil(coffee_amount / batch_capacity)
    total_batches = len(df_log)
    contracts_finished = int(total_batches // expected_batches_per_contract)


    # Worker occupancy values (for plots)
    df_occ_worker = env.worker.occupancy.as_dataframe()
    worker_occupancy = df_occ_worker["Occupancy of Worker.x"].tolist()

    # New: Packing Machine
    df_occ_packing = env.packing_machine.occupancy.as_dataframe()
    packing_occupancy = df_occ_packing["Occupancy of PackingMachine.x"].tolist()

    # New: Roaster
    df_occ_roaster = env.roaster.occupancy.as_dataframe()
    roaster_occupancy = df_occ_roaster["Occupancy of Roaster.x"].tolist()

    # Final result dict
    result = {
        "run": env.run_number,
        "worker_occupancy": worker_occupancy,
        "worker_occupancy_mean": env.worker.occupancy.mean(),#Length of stay wäre auch noch interessant. Dauer wie lange Jobs warten bis angefangen
        "worker_queue_waiting_length_mean": env.worker.requesters().length.mean(), #The average number of components waiting (in the queue) for the  resource at any point in time during the simulation.
        "roaster_queue_waiting_length_mean": env.roaster.requesters().length.mean(),
        "packing_queue_waiting_length_mean": env.packing_machine.requesters().length.mean(),
        "duration_avg": float(mean_duration),
        "duration_max": float(max_duration),
        "duration_min": float(min_duration),
        "batch_durations": batch_durations,

        "total_batches": len(batch_durations),

        "total_contracts_generated": len(env.contracts_created),
        "total_contracts_finished": contracts_finished,
        
        "batch_size": env.parameters["BatchCapacity"],
        "packing_occupancy": packing_occupancy,
        "roaster_occupancy": roaster_occupancy,
        "roaster_occupancy_mean": env.roaster.occupancy.mean(),
        "packing_occupancy_mean": env.packing_machine.occupancy.mean(),

    }

    # Add bean type counts
    for bean, count in bean_counts.items():
        result[f"bean_{bean}_count"] = count

    return result



if __name__ == "__main__":
    # Beispielaufruf der Simulation
    parameters = {
        "RoasterCapacity": 2,
        "PackingMachineCapacity": 2,
        "WorkerCapacity": 4,
        "ContractGeneratorIAT": 200,
        "RunDuration": 1000,
        "CoffeeAmount": 60,
        "BatchCapacity": 30,
        "BeanType": ["Arabica", "Robusta"],
        "RoastingTime": {
            "Arabica": 4,
            "Robusta": 7
        }
    }


    env = run_simulation(1, parameters)
    print(analyze_results(env))  # Ausgabe der Logs der Simulation
