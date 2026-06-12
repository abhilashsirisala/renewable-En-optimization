import realdatamain
import ifelselogic
import fuzzylogic
import pandas as pd



csv_filename = ".\\data\\Renewable_energy_dataset.csv"

print(f"Loading real-world microgrid telemetry from: {csv_filename}...")
env = realdatamain.RealMicrogridEnvironment(file_path=csv_filename)

# Read file temporarily to auto-configure the fuzzy bounds
raw_data = pd.read_csv(csv_filename)

print("Executing baseline Rule-Based simulation across entire historical timeline...")
rule_controller = ifelselogic.RuleBasedController()
results_rule = env.run_simulation(rule_controller)

print("Executing Intelligent Auto-Recalibrating Fuzzy framework optimization...")
fuzzy_controller = fuzzylogic.AutoRecalibratingFuzzyController(raw_data)
results_fuzzy = env.run_simulation(fuzzy_controller)

# Calculate performance validation metrics
total_cost_rule = results_rule['Net_Cost'].sum()
total_cost_fuzzy = results_fuzzy['Net_Cost'].sum()
savings = total_cost_rule - total_cost_fuzzy
improvement_percentage = (savings / total_cost_rule) * 100

# Render Analytical Result Summary Table
print("\n" + "="*65)
print(f"{'REAL DATA OPERATIONAL OPTIMIZATION SUMMARY REPORT':^65}")
print("="*65)
print(f"{'Performance Metric':<28} | {'Rule-Based Script':<15} | {'Fuzzy Optimizer':<15}")
print("-"*65)
print(f"{'Total Net Operational Cost':<28} | ${total_cost_rule:,.2f}    | ${total_cost_fuzzy:,.2f}")
print(f"{'Total Grid Imports (kWh)':<28} | {results_rule[results_rule['Grid_Exchange'] > 0]['Grid_Exchange'].sum():,.2f} | {results_fuzzy[results_fuzzy['Grid_Exchange'] > 0]['Grid_Exchange'].sum():,.2f}")
print(f"{'Mean Battery SOC Level':<28} | {results_rule['Battery_SOC'].mean():.2f}%         | {results_fuzzy['Battery_SOC'].mean():.2f}%")
print("-"*65)
print(f" Net Economic Savings Gained via Fuzzy Logic: ${savings:,.2f} ({improvement_percentage:.2f}% Cost Reduction)")
print("="*65)