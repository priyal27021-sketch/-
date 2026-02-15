import random
import numpy as np
from deap import base, creator, tools, algorithms

# --- 1. Constants & Design Targets ---
# Define your bounds as a dictionary for easy access
BOUNDS = {
    'b': (8, 16),           # Aspect Ratio / Span
    'taper': (0.4, 1.0),
    'dihedral': (0, 6),
    'twist_root': (0, 2),
    'twist_tip': (-4, 0),
    't_c': (0.08, 0.14),
    'm_c': (0.0, 0.06)
}

# --- 2. DEAP Setup ---
# Define Fitness (Maximize L/D) and Individual (List of values)
creator.create("FitnessMax", base.Fitness, weights=(1.0,))
creator.create("Individual", list, fitness=creator.FitnessMax)

toolbox = base.Toolbox()

# Attribute generator: define how one "gene" is created
def create_ind():
    # We create a list based on the order of keys in BOUNDS
    return [random.uniform(low, high) for low, high in BOUNDS.values()]

toolbox.register("individual", tools.initIterate, creator.Individual, create_ind)
toolbox.register("population", tools.initRepeat, list, toolbox.individual)

# --- 3. Analysis & Evaluation ---
def evaluate(individual):
    """
    The heart of the GA. Converts genes to performance.
    """
    # Map list back to named variables for readability
    keys = list(BOUNDS.keys())
    genes = dict(zip(keys, individual))
    
    # --- AERODYNAMIC PLACEHOLDER ---
    # In a real run, call XFOIL or a VLM solver here using 'genes'
    # For now, we simulate a response:
    cl = 1.2  # Example Lift
    cd = 0.05 # Example Drag
    cm = -0.05 # Example Moment
    
    # Calculate Fitness
    l_over_d = cl / cd
    
    # Apply Penalties (e.g., Stability or Structural)
    if cm < -0.1:
        l_over_d *= 0.5 # Heavy penalty for unstable designs
        
    return (l_over_d,) # Must return a tuple

# --- 4. Genetic Operators ---
toolbox.register("evaluate", evaluate)
toolbox.register("mate", tools.cxTwoPoint) # Standard crossover
toolbox.register("mutate", tools.mutGaussian, mu=0, sigma=0.1, indpb=0.2)
toolbox.register("select", tools.selTournament, tournsize=3)

# --- 5. Custom Constraints (Boundary Guard) ---
def check_bounds(min_val, max_val):
    def decorator(func):
        def wrapper(*args, **kargs):
            offspring = func(*args, **kargs)
            for child in offspring:
                for i in range(len(child)):
                    if child[i] > max_val[i]: child[i] = max_val[i]
                    if child[i] < min_val[i]: child[i] = min_val[i]
            return offspring
        return wrapper
    return decorator

# Apply the bound guard to mutation and crossover
low_bounds = [v[0] for v in BOUNDS.values()]
high_bounds = [v[1] for v in BOUNDS.values()]
toolbox.decorate("mate", check_bounds(low_bounds, high_bounds))
toolbox.decorate("mutate", check_bounds(low_bounds, high_bounds))

# --- 6. Execution ---
if __name__ == "__main__":
    pop = toolbox.population(n=100)
    hof = tools.HallOfFame(1) # Stores the absolute best individual
    
    # Statistics setup
    stats = tools.Statistics(lambda ind: ind.fitness.values)
    stats.register("avg", np.mean)
    stats.register("max", np.max)

    # Launch the built-in Evolutionary Algorithm
    pop, log = algorithms.eaSimple(pop, toolbox, 
                                   cxpb=0.8,   # Crossover probability
                                   mutpb=0.1,  # Mutation probability
                                   ngen=50,    # Number of generations
                                   stats=stats, 
                                   halloffame=hof, 
                                   verbose=True)

    print("\n--- Optimized Wing Design ---")
    best_design = dict(zip(BOUNDS.keys(), hof[0]))
    for key, val in best_design.items():
        print(f"{key}: {val:.4f}")