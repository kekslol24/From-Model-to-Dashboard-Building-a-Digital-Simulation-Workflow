# app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import salabim as sim
import random

# ---------------------------------
# Parameter-Input über Streamlit
# ---------------------------------
st.title("Kaffeerösterei Simulation ☕")

st.sidebar.header("Simulation Parameter")
coffee_amount = st.sidebar.number_input("Bestellte Kaffeemenge", min_value=1, value=100)
batch_capacity = st.sidebar.number_input("Kapazität pro Batch", min_value=1, value=20)
roaster_capacity = st.sidebar.slider("Röster Kapazität", 1, 5, 1)
packing_machine_capacity = st.sidebar.slider("Abfüllmaschine Kapazität", 1, 5, 1)
worker_capacity = st.sidebar.slider("Anzahl Arbeiter", 1, 5, 2)
roasting_time_arabica = st.sidebar.slider("Röstzeit Arabica", 1, 10, 5)
roasting_time_robusta = st.sidebar.slider("Röstzeit Robusta", 1, 10, 3)
iat = st.sidebar.number_input("Contract-Interarrival-Time", min_value=0.1, value=5.0)
run_duration = st.sidebar.number_input("Simulationsdauer", min_value=10, value=100)
run_number = st.sidebar.slider("Anzahl Runs", 1, 10, 3)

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
    "run_number": run_number,
}

# Ergebnisse sammeln
results = []

# Simulationscode hier einfügen, z.B. deine `Contract`, `Batch` und `run_simulation` Klassen – vorher schon definiert
class Contract(sim.Component):
    def setup(self):
        self.menge = paramerters["CoffeeAmount"]  # Menge an Kaffee welche bestellt werden
        self.batch_capacity = paramerters["BatchCapacity"]  # Kapazität eines Batches
        self.num_batches = int(self.menge // self.batch_capacity) + (1 if self.menge % self.batch_capacity > 0 else 0)

        #Bean Type und Roasting Time
        self.bean_type = random.choice(paramerters["BeanType"])
        self.roasting_time = paramerters["RoastingTime"][self.bean_type]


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
        # Bohnen werden aus dem Lager genommen und zum Röster gebracht              #TODO Jedes hold beschreiben was gemacht wird
        self.request(self.env.worker)
        self.hold(1)
        # Röster füllen
        # Bohnen werden in den Röster gefüllt
        self.request(self.env.roaster)
        self.hold(1)
        # Rösten
        # Bohnen werden geröstet
        self.release(self.env.worker)
        # Röster abkühlen
        # Röster muss abkühlen, bevor er geleert werden kann
        self.hold(self.roasting_time)
        # Röster leeren
        # Röster wird geleert und die Bohnen werden zur Abfüllanlage gebracht
        self.request(self.env.worker)
        self.hold(1)
        self.release(self.env.roaster)
        self.hold(1)
        # Abfüllanlage starten
        # Bohnen werden in die Abfüllanlage gefüllt & die Maschine wird gestartet
        self.request(self.env.packing_machine)
        self.release(self.env.worker)
        # Abfüllprozess abwarten
        # Bohnen werden abgefüllt und die Maschine wird gestoppt
        self.hold(1)
        self.request(self.env.worker)
        self.hold(1)
        self.release(self.env.packing_machine)
        # Bohnen einlagern
        # Bohnen werden in das Lager gebracht
        self.hold(1)
        self.release(self.env.worker)
        
        #Endzeit & Duration loggen 
        log["end"] = self.env.now()
        log["duration"] = log["end"] - log["start"]
        
        


def run_simulation(run_number): # Parameter z.b als Dictionary übergeben. oder Skalare (run_duration, roaster_capacity, etc.)
    # Simulationsumgebung erstellen
    env = sim.Environment(trace=False)  # Für Seed/Randome
    env.run_number = run_number
    env.log = []

    # Ressourcen hinzufügen
    env.roaster = sim.Resource(name="Roaster", capacity=paramerters["RoasterCapacity"] )              # wie viele Röster gleichzeitig arbeiten können
    env.packing_machine = sim.Resource(name="PackingMachine", capacity=paramerters["PackingMachineCapacity"]) # wie viele Abfüllmaschinen gleichzeitig arbeiten können
    env.worker = sim.Resource(name="Worker", capacity=paramerters["WorkerCapacity"]) # wie viele Arbeiter gleichzeitig arbeiten können
    # Contract-Generator hinzufügen
    env.contract_generator = sim.ComponentGenerator(Contract, iat=paramerters["ContractGeneratorIAT"]) # Allenfalls noch anpassen

    # Simulation starten
    env.run(till=paramerters["RunDuration"])
    return env

for i in range(paramerters["run_number"]):
    # Simulation ausführen
    env = run_simulation(i)

# Wichtig: `paramerters` sollte global oder als Argument übergeben sein

for i in range(paramerters["run_number"]):
    env = run_simulation(i)

    # Beispielwerte sammeln
    results.append({
        "run": i,
        "worker_occupancy": env.worker.occupancy.mean(),
        "worker_queue_mean": env.worker.requesters().length.mean(),
        "duration_avg": pd.DataFrame(env.log)["duration"].mean(),
    })

df_results = pd.DataFrame(results)

st.header("📊 Ergebnisse der Simulation")

if not df_results.empty:
    st.subheader("Durchschnittliche Auslastung des Arbeiters pro Run")
    st.line_chart(df_results.set_index("run")["worker_occupancy"])

    st.subheader("Durchschnittliche Warteschlangenlänge der Arbeiter pro Run")
    st.line_chart(df_results.set_index("run")["worker_queue_mean"])

    st.subheader("Durchschnittliche Dauer eines Batches pro Run")
    st.line_chart(df_results.set_index("run")["duration_avg"])
else:
    st.warning("Keine Ergebnisse verfügbar. Bitte Simulation ausführen.")