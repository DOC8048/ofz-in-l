import pandas as pd

from inflationpreparer import InflationRatePreparer
from ofz_in_l import ModelConfig


def build_government_ofz_in(
    config: ModelConfig,
    inf_res: InflationRatePreparer,
):
    assert inf_res.data is not None
    df = inf_res.data[['Год','Инфляция','Дефлятор']].copy()
    df['Тело долга на конец'] = config.attract_funds * df['Дефлятор']
    prev = df['Тело долга на конец'].shift(1).fillna(config.attract_funds)
    df['Индексация номинала'] = prev * df['Инфляция']
    df['Купоны'] = df['Тело долга на конец'] * config.coupon_ofz_oin_ratio 
    df['Затраты года'] = df['Индексация номинала'] + df['Купоны']
    cols = ['Индексация номинала','Купоны','Затраты года']
    total_df = pd.DataFrame([df[cols].sum()])
    total_df['Год'] = 'Итог'
    df = pd.concat([df, total_df], ignore_index=True)
    df['Тело долга на конец'] = df['Тело долга на конец'].ffill()
    return df[[
        'Год',
        'Инфляция',
        'Индексация номинала',
        'Тело долга на конец',
        'Купоны',
        'Затраты года'
    ]]

def sum_government_ofz_in(
       config: ModelConfig,
       df: pd.DataFrame
):
    vychet = ((config.attract_funds / config.people_count)*config.ndfl_ratio)*config.people_count
    sum_expenses = df['Затраты года'].iloc[-1]
    sum_expenses_vuchet = sum_expenses + vychet
    return pd.DataFrame({
        'Вычет(Недополученный доход)': [vychet],
        'Сумма затрат': [sum_expenses],
        'Сумма затрат с вычетом': [sum_expenses_vuchet],
    }, index=['Допы к затратам бюджета по ОФЗ-ИН(л)'])

def build_government_ofz_pd(
    config: ModelConfig,
    years: InflationRatePreparer
) -> pd.DataFrame:
    assert years.data is not None
    df = years.data[['Год']].copy()
    df['Купоны'] = config.attract_funds * config.coupon_ofz_pd_ratio
    df['НДФЛ в бюджет'] = df['Купоны'] * config.ndfl_ratio
    df['Нетто-затраты'] = df['Купоны'] - df['НДФЛ в бюджет']
    cols = ['Купоны','НДФЛ в бюджет','Нетто-затраты']
    total_df = pd.DataFrame([df[cols].sum()])
    total_df['Год'] = 'Итог'
    df = pd.concat([df, total_df], ignore_index=True)
    return df
    
    

if __name__ == '__main__':
    df = build_government_ofz_in(config= ModelConfig(),inf_res=InflationRatePreparer())
    print(df.to_string(float_format=lambda x: f'{x:.2f}'))
    df2 = sum_government_ofz_in(config= ModelConfig(), df= df)
    print(df2.to_string(float_format=lambda x: f'{x:.2f}'))
    df3 = build_government_ofz_pd(config=ModelConfig(), years= InflationRatePreparer())
    print(df3.to_string(float_format=lambda x: f'{x:.2f}'))

    