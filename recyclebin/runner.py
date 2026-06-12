import recyclebin.main as main
import ifelselogic
import fuzzylogic

print("Initializing Multi-Day Microgrid Environment Simulation...")
env = main.MicrogridEnvironment()

# 1. Execute Conventional Centralized Heuristic Benchmark
rule_controller = ifelselogic.RuleBasedController()
results_rule = env.run_simulation(rule_controller)

# 2. Execute Intelligent Fuzzy Framework Optimization
fuzzy_controller = fuzzylogic.FuzzyController()
results_fuzzy = env.run_simulation(fuzzy_controller)

# 3. Calculate Performance Validation Metrics
metrics = {
    "Rule-Based Scripts": {
        "Total Cost": results_rule['Net_Cost'].sum(),
        "Grid Imports": results_rule[results_rule['Grid_Exchange'] > 0]['Grid_Exchange'].sum(),
        "Avg Battery SOC": results_rule['Battery_SOC'].mean()
    },
    "Fuzzy Logic Optimizer": {
        "Total Cost": results_fuzzy['Net_Cost'].sum(),
        "Grid Imports": results_fuzzy[results_fuzzy['Grid_Exchange'] > 0]['Grid_Exchange'].sum(),
        "Avg Battery SOC": results_fuzzy['Battery_SOC'].mean()
    }
}

# 4. Render Analytical Summary Table
print("\n" + "="*55)
print(f"{'MICROGRID MANAGEMENT SYSTEM COMPARATIVE PERFORMANCE':^55}")
print("="*55)
print(f"{'Performance Metric':<25} | {'Rule-Based Script':<12} | {'Fuzzy Optimizer':<12}")
print("-"*55)
print(f"{'Total Financial Cost':<25} | ${metrics['Rule-Based Scripts']['Total Cost']:.2f}   | ${metrics['Fuzzy Logic Optimizer']['Total Cost']:.2f}")
print(f"{'Grid Imports (kWh)':<25} | {metrics['Rule-Based Scripts']['Grid Imports']:.2f}     | {metrics['Fuzzy Logic Optimizer']['Grid Imports']:.2f}")
print(f"{'Mean Battery SOC (%)':<25} | {metrics['Rule-Based Scripts']['Avg Battery SOC']:.2f}%      | {metrics['Fuzzy Logic Optimizer']['Avg Battery SOC']:.2f}%")
print("="*55)