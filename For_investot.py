import pandas as pd

from deposit import DEPOZIT
from inflationpreparer import InflationRatePreparer
from ofz_in_l import OFZ_IN_L, Instrument, ModelConfig
from ofz_pd import OFZ_PD


class Investor(Instrument):
    def __init__(self, config: ModelConfig, inf_res: InflationRatePreparer):
        super().__init__(config, inf_res)
        self.ofz_in = OFZ_IN_L(config=config,inf_res=inf_res)
        self.ofz_pd = OFZ_PD(config=config,inf_res=inf_res)
        self.deposit = DEPOZIT(config=config,inf_res=inf_res)
        self.calculate_invest()
    # def calculate_invest(self):
    #     instrumet =   ['ОФЗ-ИН(л)','ОФЗ-ПД','Депозит']
    #     nominal_itog = [
    #         self.ofz_in.real_income()['Погашение индексированного номинала'].iloc[0],
    #         self.ofz_pd.real_income()['Номинальный доход, руб'].iloc[0],
    #         self.deposit.real_income()['Номинальный доход, руб'].iloc[0]
    #         ]
    #     real_income =[
    #         self.ofz_in.real_income()['Реальный доход за период, руб'].iloc[0],
    #         self.ofz_pd.real_income()['Реальный доход за период, руб'].iloc[0],
    #         self.deposit.real_income()['Реальный доход за период, руб'].iloc[0]
    #     ]
    #     real_profitability = [
    #         self.ofz_in.real_income()['Реальная доходность, % годовых'].iloc[0],
    #         self.ofz_pd.real_income()['Реальная доходность, % годовых'].iloc[0],
    #         self.deposit.real_income()['Реальная доходность, % годовых'].iloc[0]    
    #     ]
    def calculate_invest(self):
        instruments = ['ОФЗ-ИН(л)', 'ОФЗ-ПД', 'Депозит']
        reports = [
            self.ofz_in.real_income(),
            self.ofz_pd.real_income(),
            self.deposit.real_income(),
        ]

        rows = []
        for name, df in zip(instruments, reports):
            rows.append({
                'Инструмент':                     name,
                # 'Номинал, руб':                   df['Номинал, руб'].iloc[0],
                # 'Погашение индексированного номинала': df['Погашение индексированного номинала'].iloc[0],
                'Номинальный доход, руб':         df['Номинальный доход, руб'].iloc[0],
                'Реальный доход за период, руб':  df['Реальный доход за период, руб'].iloc[0],
                'Реальная доходность, % годовых': df['Реальная доходность, % годовых'].iloc[0],
            })

        self.data = pd.DataFrame(rows).set_index('Инструмент')
        return self.data

if __name__ == '__main__':
    ofz_in = Investor(config=ModelConfig(),inf_res=InflationRatePreparer())
    print(ofz_in.data)