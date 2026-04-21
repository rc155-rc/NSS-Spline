import pandas as pd
import numpy as np
import DateUtilities
from USTreasuryBond import USTreasuryBond
import matplotlib.pyplot as plt
from scipy.optimize import minimize
from datetime import date
import time
from NelsonSiegelSvenssonSpline import NelsonSiegelSvenssonSpline

class CalibrateNelsonSiegelBondSpline:
    def __init__(self):
        self.bond_list_active = []
        self.price_history = pd.DataFrame()

    def load_clean_data(self,bond_info_file_path, price_file_path):
        bond_info_df = pd.read_excel(bond_info_file_path)
        
        for col in ['Maturity Date', 'Issue Date', 'Dated Date']:
            bond_info_df[col] = pd.to_datetime(bond_info_df[col]).dt.date
            
        price_df = pd.read_excel(price_file_path)
        price_df['Date'] = pd.to_datetime(price_df['Date'])
        
        self.bond_list_active = []
        for _, row in bond_info_df.iterrows():
            bond = USTreasuryBond(ticker=row['Cusip'],issue_date=row['Issue Date'],dated_date=row['Dated Date'],maturity_date=row['Maturity Date'],coupon_rate=row['Coupon'])
            self.bond_list_active.append(bond)
                
        self.price_history = price_df

    def fit_spline(self,settlement_date,model='NSS',fix_taus=True):
       
        day_prices = self.price_history[self.price_history['Date'] == pd.Timestamp(settlement_date)]
        if day_prices.empty: 
            return None, None

        bonds_to_fit = []
        market_pvs = []
        dv01s = []

        for bond in self.bond_list_active:
            if bond.ticker in day_prices.columns:
                raw_price = day_prices[bond.ticker].values[0]
                
                if pd.isna(raw_price): 
                    continue
                
                clean_price = float(raw_price)
                bond.settlement_date_for_pricing = settlement_date
                accrued = bond.accrued_interest(settlement_date)
                
                ytm = bond.price_to_yield(clean_price,settlement_date)
                dv01 = bond.DV01(ytm,settlement_date)
                
                bonds_to_fit.append(bond)
                market_pvs.append(clean_price + accrued)
                dv01s.append(dv01)
        
        if not bonds_to_fit: 
            return None, None

        spline_engine = NelsonSiegelSvenssonSpline(model=model,fix_taus=fix_taus)
        
        params,error,iters = spline_engine.fit(bonds_to_fit,market_pvs,dv01s)
        
        return params,error,iters
    