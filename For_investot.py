import pandas as pd

from deposit import DEPOZIT
from inflationpreparer import InflationRatePreparer
from ofz_in_l import OFZ_IN_L, ModelConfig
from ofz_pd import OFZ_PD


def calculate_invest(
    ofz_in : OFZ_IN_L,
    ofz_pd : OFZ_PD,
    deposit: DEPOZIT
) -> pd.DataFrame:
    instruments = ['ОФЗ-ИН(л)', 'ОФЗ-ПД', 'Депозит']
    reports = [
        ofz_in.real_income(),
        ofz_pd.real_income(),
        deposit.real_income(),
        ]

    rows = []
    for name, df in zip(instruments, reports):
        rows.append({
            'Инструмент':                     name,
            'Номинальный доход, руб':         df['Номинальный доход, руб'].iloc[0],
            'Реальный доход за период, руб':  df['Реальный доход за период, руб'].iloc[0],
            'Реальная доходность, % годовых': df['Реальная доходность, % годовых'].iloc[0],
        })
    return pd.DataFrame(rows).set_index('Инструмент')

if __name__ == '__main__':
    ofz_in  = OFZ_IN_L(config=ModelConfig(), inf_res=InflationRatePreparer())
    ofz_pd  = OFZ_PD(config=ModelConfig(), inf_res=InflationRatePreparer())
    deposit = DEPOZIT(config=ModelConfig(), inf_res=InflationRatePreparer())

    report = calculate_invest(ofz_in, ofz_pd, deposit)
    print(report)