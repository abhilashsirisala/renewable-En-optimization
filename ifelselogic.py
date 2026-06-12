class RuleBasedController:
    """Centralized rule-based energy management system using sequential conditional loops."""

    def decide_intervention(
        self, p_l, p_r, current_soc, price, current_energy, env
    ):
        """Calculates the target battery power exchange rate (p_b) for the next hour.

        p_b > 0: Discharging (supplying power to local loads)
        p_b < 0: Charging (storing excess renewable energy)
        """
        # Calculate net physical power flow before storage interventions
        net_power = p_r - p_l

        # Condition 1: Renewable Surplus
        if net_power > 0:
            # Determine maximum available headroom capacity for charging (in kWh)
            max_charging_space = (
                (env.soc_max / 100.0) * env.battery_capacity
            ) - current_energy
            max_charging_power = max_charging_space / env.dt

            # Charge battery with the surplus, bounded by maximum charging capability
            p_b = -min(net_power, max_charging_power)

        # Condition 2: Renewable Deficit
        else:
            # Determine maximum safe extractable energy before hitting soc_min (20%)
            max_discharging_space = current_energy - (
                (env.soc_min / 100.0) * env.battery_capacity
            )
            max_discharging_power = max_discharging_space / env.dt

            # Discharge battery to meet the deficit, bounded by remaining capacity
            p_b = min(abs(net_power), max_discharging_power)

        return p_b