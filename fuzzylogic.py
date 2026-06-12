import numpy as np


def trimf(x, abc):
    """Triangular membership function helper."""
    a, b, c = abc
    if x <= a or x >= c: return 0.0
    if a < x <= b: return (x - a) / (b - a)
    if b < x < c: return (c - x) / (c - b)
    return 0.0

class AutoRecalibratingFuzzyController:
    """Mamdani Fuzzy Inference System that auto-tunes limits based on dataset boundaries."""
    def __init__(self, data_frame):
        self.max_price = 0.25
        
        # Dynamically scale fuzzy universes to match the true peak limits of the file
        self.max_gen = float((data_frame['solar_pv_output'] + data_frame['wind_power_output']).max())
        self.max_load = float(data_frame['grid_load_demand'].max())
        
        # Membership function configurations
        self.mf_low = [0.0, 0.0, 0.5]
        self.mf_med = [0.2, 0.5, 0.8]
        self.mf_high = [0.5, 1.0, 1.0]
        
        self.output_centroids = {'HD': 1.0, 'LD': 0.5, 'ZE': 0.0, 'LC': -0.5, 'HC': -1.0}

    def decide_intervention(self, p_l, p_r, current_soc, price, current_energy, env):
        # Normalization layer mapping actual inputs to a continuous [0, 1] domain
        u_price = min(price / self.max_price, 1.0)
        u_gen = min(p_r / self.max_gen, 1.0)
        u_load = min(p_l / self.max_load, 1.0)
        
        # Fuzzification
        p_L, p_M, p_H = [trimf(u_price, mf) for mf in [self.mf_low, self.mf_med, self.mf_high]]
        g_L, g_M, g_H = [trimf(u_gen, mf) for mf in [self.mf_low, self.mf_med, self.mf_high]]
        l_L, l_M, l_H = [trimf(u_load, mf) for mf in [self.mf_low, self.mf_med, self.mf_high]]
        
        # Rule Base Mapping & Min-Aggregation Inference
        rules_output = []
        
        w1 = min(p_H, l_H, g_L)
        if w1 > 0: rules_output.append((w1, self.output_centroids['HD']))
        
        w2 = min(p_M, l_M, g_L)
        if w2 > 0: rules_output.append((w2, self.output_centroids['LD']))
        
        w3 = min(p_L, l_L, g_H)
        if w3 > 0: rules_output.append((w3, self.output_centroids['HC']))
        
        w4 = min(p_L, l_M)
        if w4 > 0: rules_output.append((w4, self.output_centroids['LC']))
        
        w5 = min(g_H, l_L)
        if w5 > 0: rules_output.append((w5, self.output_centroids['HC']))

        if not rules_output or sum(w for w, c in rules_output) == 0:
            net_p = p_r - p_l
            return -net_p if net_p > 0 else abs(net_p)

        # Defuzzification layer using center-of-gravity mathematical calculations
        numerator = sum(w * c for w, c in rules_output)
        denominator = sum(w for w, c in rules_output)
        crisp_action = numerator / denominator
        
        if crisp_action >= 0:
            max_discharging_power = (current_energy - (env.soc_min / 100.0) * env.battery_capacity) / env.dt
            p_b = crisp_action * max_discharging_power
        else:
            max_charging_space = ((env.soc_max / 100.0) * env.battery_capacity - current_energy) / env.dt
            p_b = crisp_action * max_charging_space
            
        return p_b