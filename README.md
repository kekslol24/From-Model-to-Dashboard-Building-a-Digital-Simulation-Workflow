# From Model to Dashboard: Building a Digital Simulation Workflow

## Project Overview  
This project is part of our studies and focuses on developing a digital simulation workflow using Discrete Event Simulation (DES). The goal is to model, simulate, and visualise a process using Python and containerised environments.  

## Tasks  
- **Process Analysis**: Identify and document a model process, its components, and dependencies.  
- **Simulation Model Specification**: Define the structure, parameters, and validation criteria.  
- **Simulation Implementation**: Implement the model using the Python package Salabim.  
- **Containerisation**: Package the simulation in a Docker environment and expose it via a web API.  
- **Dashboard Development**: Create an interactive dashboard to run simulations and visualise results.  

## Technologies  
- Python (Salabim)  
- Docker  
- Web API  
- Dashboard Development  

## Collaboration  
This project is developed as part of our coursework by:  
- **[Florian Vollmer]**  
- **[Ruben Schmid]**  


## Docker Setup
Prerequisites:
- Docker installed on your machine
- Docker Compose installed on your machine
- Docker Desktop running
- If not already created, create a network for the Docker container, in this case `my_shared_network`:
```bash
    docker network create my_shared_network
```
1. Clone the repository
2. Navigate to the project directory
    2.1 If necessary, the port can be changed in the .env file.
3. Open the app directory in an integrated terminal.
4. Build the Docker image:
```bash
    docker compose build
```
5. Run the Docker container:
```bash
    docker compose up
```
6. Access the web application:
    http://localhost:'port'
7. Stop the Docker container:
   Ctrl + C
