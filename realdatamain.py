import numpy as np
import pandas as pd

# ==========================================
# 1. REAL MICROGRID ENVIRONMENT MODEL
# ==========================================
class RealMicrogridEnvironment:
    """
    Physical power network simulation environment that ingests historical 
    telemetry to execute grid-balancing optimization.
    """
    def __init__(self, file_path):
        self.file_path = ".\\data\\Renewable_energy_dataset.csv"
        self.dt = 1.0  # Hourly intervals based on the telemetry rows

        # Battery Constraints (Sourced from peer-reviewed operational specifications)
        self.battery_capacity = 1500.0  # Storage capacity in kWh
        self.soc_min = 20.0             # Lower state-of-charge safety limit (%)
        self.soc_max = 90.0             # Upper state-of-charge safety limit (%)
        self.initial_soc = 50.0         # Baseline starting state of charge (%)

        # Transmission Loss Constant
        self.loss_coefficient = 0.02    # 2% line resistance dissipation factor

    def load_and_adapt_data(self):
        """Loads the true telemetry CSV file and aligns it with our schema."""
        df = pd.read_csv(self.file_path)
        
        # Parse the true timestamp field to extract time-of-day dynamics
        df['Timestamp'] = pd.to_datetime(df['timestamp'])
        hours = df['Timestamp'].dt.hour
        
        # Map the exact dataset column headers directly into our physics pipeline
        df['Solar_Gen'] = df['solar_pv_output']
        df['Wind_Gen'] = df['wind_power_output']
        df['Load_Demand'] = df['grid_load_demand']
        
        # Inject an economic Time-of-Use (TOU) tariff pricing schema
        # Baseline price is $0.10/kWh, peaking at $0.25/kWh during evening strain (17:00 to 21:00)
        df['Price'] = 0.10 + 0.15 * ((hours >= 17) & (hours <= 21)).astype(float)
        
        return df

    def run_simulation(self, controller):
        """Runs the control strategy loop through the true historical timeline."""
        df = self.load_and_adapt_data()
        
        battery_soc_log, battery_action_log = [], []
        grid_exchange_log, cost_log = [], []
        
        current_soc = self.initial_soc
        
        for idx, row in df.iterrows():
            p_l = row['Load_Demand']
            p_r = row['Solar_Gen'] + row['Wind_Gen']
            price = row['Price']
            
            current_energy = (current_soc / 100.0) * self.battery_capacity
            
            # Query the controller logic for a targeted operational setpoint
            p_b = controller.decide_intervention(p_l, p_r, current_soc, price, current_energy, self)
            
            # Enforce physical hardware constraints to protect the storage core
            new_energy = current_energy - (p_b * self.dt)
            new_soc = (new_energy / self.battery_capacity) * 100.0
            
            if new_soc > self.soc_max:
                p_b = (current_energy - (self.soc_max / 100.0) * self.battery_capacity) / self.dt
                current_soc = self.soc_max
            elif new_soc < self.soc_min:
                p_b = (current_energy - (self.soc_min / 100.0) * self.battery_capacity) / self.dt
                current_soc = self.soc_min
            else:
                current_soc = new_soc
                
            # Power Flow Balance Equation: Pu = PL + Ploss - PB - PR
            p_loss = p_l * self.loss_coefficient
            p_u = p_l + p_loss - p_b - p_r
            
            battery_soc_log.append(current_soc)
            battery_action_log.append(p_b)
            grid_exchange_log.append(p_u)
            cost_log.append(p_u * self.dt * price)
            
        df['Battery_SOC'] = battery_soc_log
        df['Battery_Action'] = battery_action_log
        df['Grid_Exchange'] = grid_exchange_log
        df['Net_Cost'] = cost_log
        return df