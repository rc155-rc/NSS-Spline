import pandas as pd
import numpy as np
import DateUtilities
from USTreasuryBond import USTreasuryBond
import matplotlib.pyplot as plt
from scipy.optimize import minimize
from datetime import date
import time

class NelsonSiegelSvenssonSpline:
    def __init__(self,model='NSS',fix_taus=True):
        self.model = model
        self.fixed_taus = fix_taus

    @staticmethod
    def nelson_siegel_yield(t,params):
        beta0, beta1, beta2, tau = params
        beta_1_term = (1 - np.exp(-t/tau)) / (t/tau)
        beta_2_term = beta_1_term - np.exp(-t/tau)
        return beta0 + beta1*beta_1_term + beta2*beta_2_term

    @staticmethod
    def nelson_siegel_svensson_yield(t,params):
        beta0, beta1, beta2, beta3, tau1, tau2 = params
        beta_1_term = (1 - np.exp(-t/tau1)) / (t/tau1)
        beta_2_term = beta_1_term - np.exp(-t/tau1)
        beta_3_term = (1 - np.exp(-t/tau2)) / (t/tau2) - np.exp(-t/tau2)
        return beta0 + beta1*beta_1_term + beta2*beta_2_term + beta3*beta_3_term

    @staticmethod
    def objective(params,bond_list,market_pvs,dv01_list,model_type,fixed_taus):
        
        if model_type == 'NSS':
            if fixed_taus:
                full_params = np.concatenate((params,[fixed_taus[0],fixed_taus[1]]))
                curve_func = lambda t: NelsonSiegelSvenssonSpline.nelson_siegel_svensson_yield(t,full_params)
            else:
                curve_func = lambda t: NelsonSiegelSvenssonSpline.nelson_siegel_svensson_yield(t,params)
        elif model_type == 'NS':
            curve_func = lambda t: NelsonSiegelSvenssonSpline.nelson_siegel_yield(t,params)

        total_error = 0
        
        for i, bond in enumerate(bond_list):
            market_pv = market_pvs[i]
            dv01 = dv01_list[i]
            
            model_pv = bond.pv_from_zcb_yield_curve(curve_func,bond.settlement_date_for_pricing)
            
            if dv01 == 0:
                continue 

            total_error += ((model_pv - market_pv) / dv01) ** 2
            
        return total_error

    def fit(self,bonds,market_pvs,dv01s):
        
        fixed_taus_list = None
        
        if self.model == 'NSS' and self.fixed_taus:
            fixed_taus_list = [4.0, 10.75]
            x0 = [0.04, -0.01, -0.01, 0.01] 
            bounds = [(-1,1), (-1,1), (-1,1), (-1,1)] 
            
        elif self.model == 'NSS':
            x0 = [0.04, -0.01, -0.01, 0.01, 2.0, 12.0] 
            bounds = [(-1,1), (-1,1), (-1,1), (-1,1), (2.0, 10.0), (10.0, 18.0)] 
            
        elif self.model == 'NS':
            x0 = [0.04, -0.01, -0.01, 2.0] 
            bounds = [(-1,1), (-1,1), (-1,1), (0.1, 30.0)] 

        args = (bonds,market_pvs,dv01s,self.model,fixed_taus_list)
        
        result = minimize(self.objective,x0=x0,args=args,method='L-BFGS-B',bounds=bounds,options={'maxiter': 500})
        
        final_params = result.x
        if fixed_taus_list:
            final_params = np.concatenate((result.x,fixed_taus_list))
            
        return final_params,result.fun,result.nit