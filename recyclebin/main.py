import numpy as np
import pandas as pd


class MicrogridEnvironment:

    def __init__(self, periods=168):  # 168 hours = 1 week
        self.periods = periods
        self.dt = 1.0  # Hourly intervals (t)

        # Battery Specifications (Inspired by Source 2 constraints)
        self.battery_capacity = 1500.0  # kWh
        self.soc_min = 20.0  # Minimum State of Charge (%)
        self.soc_max = 90.0  # Maximum State of Charge (%)
        self.initial_soc = 50.0  # Start at 50% charge

        # System Constants (Inspired by Source 1)
        self.loss_coefficient = 0.02  # 2% transmission loss factor

    def generate_synthetic_data(self):
        """Generates realistic time-series data mirroring open-source schemas."""
        np.random.seed(42)
        timestamps = pd.date_range(
            start="2026-06-01 00:00", periods=self.periods, freq="h"
        )

        # Base patterns influenced by time-of-day
        hours = timestamps.hour

        # Solar Profile: Peaks at midday
        solar_base = np.sin(np.pi * (hours - 6) / 12)
        solar_base = np.clip(solar_base, 0, None)
        solar_gen = solar_base * 500 + np.random.normal(0, 30, self.periods)
        solar_gen = np.clip(solar_gen, 0, None)

        # Wind Profile: Highly fluctuating, slightly higher at night
        wind_gen = 200 + 100 * np.sin(np.pi * hours / 24) + np.random.normal(0, 50, self.periods)
        wind_gen = np.clip(wind_gen, 0, None)

        # Load Demand Profile: Peaks mid-morning and evening
        load_demand = (
            600
            + 200 * np.sin(np.pi * (hours - 8) / 12)
            + 150 * np.sin(np.pi * (hours - 18) / 6)
        )
        load_demand = np.clip(load_demand, 300, None) + np.random.normal(
            0, 40, self.periods
        )

        # Electricity Pricing Profile: Expensive during evening peaks
        pricing = 0.10 + 0.15 * (np.sin(np.pi * (hours - 16) / 12) ** 2)

        return pd.DataFrame(
            {
                "Timestamp": timestamps,
                "Solar_Gen": solar_gen,
                "Wind_Gen": wind_gen,
                "Load_Demand": load_demand,
                "Price": pricing,
            }
        )

    def run_simulation(self, controller):
        """Executes the hourly loop using a custom control strategy."""
        df = self.generate_synthetic_data()

        # Output placeholders
        battery_soc_log = []
        battery_action_log = []
        grid_exchange_log = []
        cost_log = []

        current_soc = self.initial_soc

        for idx, row in df.iterrows():
            p_l = row["Load_Demand"]
            p_r = row["Solar_Gen"] + row["Wind_Gen"]
            price = row["Price"]

            # Calculate remaining operational energy capacity in kWh
            current_energy = (current_soc / 100.0) * self.battery_capacity

            # Ask the controller logic what the battery should do
            # p_b < 0 means charging, p_b > 0 means discharging
            p_b = controller.decide_intervention(
                p_l, p_r, current_soc, price, current_energy, self
            )

            # Enforce physical battery bounds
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

            # Source 1 Power Flow Balance Rule: Pu = PL + Ploss - PB - PR
            p_loss = p_l * self.loss_coefficient
            p_u = p_l + p_loss - p_b - p_r

            # Source 1 Financial Cost calculation
            hourly_cost = p_u * self.dt * price

            battery_soc_log.append(current_soc)
            battery_action_log.append(p_b)
            grid_exchange_log.append(p_u)
            cost_log.append(hourly_cost)

        df["Battery_SOC"] = battery_soc_log
        df["Battery_Action"] = battery_action_log
        df["Grid_Exchange"] = grid_exchange_log
        df["Net_Cost"] = cost_log

        return df
    

