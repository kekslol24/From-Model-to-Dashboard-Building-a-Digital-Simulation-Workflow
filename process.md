### Prozessbeschreibung
- Röstauftrag der verarbeitet werden muss
- Auftrag der von der Maschine erledigt werden muss.
- Bsp. Produktionsplan: Jeden Tag 3 Batches verarbeiten und Freitag nurnoch 2.
- Was muss alles getan werden um so einen Auftrag zu erledigen? --> Dies ist der Prozess
- 1. Schritt: *Lager existenz* Bohnen aus dem Lager holen und vor Röstmaschine bereitstellen. (Prozess wird durch Auftrag ausgelöst)
              Daten des Auftrags: Wie viel Bohnen?, Welche Parameter gibt es? Was ist der genaue Ablauf? 
- 2. Schritt: Warten bis Röster bereit ist und danach Bohnen einfüllen.
- 3. Schritt: Röstzeit abwarten --> *Röster ist besetzt*  --> Abkühlphase abwarten
- 4. Schritt: Rösterinhalt in Behälter leeren
- 5. Schritt: Abfüllanlage starten & Bohnenabfüllung initialisieren
- 6. Schritt: Logistik bedenken

Ressourcen: Röster & Abfüllanlage & Personal
Daten: Welche Zeiten (Röstzeiten), Kapazitäten (Leistung Abfüllanlage, Batchgrösse) gibt es?

Bsp. Auftrag sagt es müssen 100kg Bohnen geröstet werden, Röster kann aber nur 5kg fassen --> Es müssen mehrere Batches geröstet werden.
Wie viele Personen gibt es? Je nach dem müssen gewisse Prozesse warten bevor sie erledigt werden können. *Wartezeiten*

Prozess in Diagram darstellen --> BPMN