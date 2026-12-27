import pandas as pd

from inflationpreparer import InflationRatePreparer
from ofz_in_l import ModelConfig


def build_government_ofz_in(
    config: ModelConfig,
    inf_res: InflationRatePreparer,
) -> pd.DataFrame:
    """ Возврощает таблицу бюджетной нагрузки по ОФЗ-ИН (л) с итогом   """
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
) -> pd.DataFrame:
    """ Доп расчетные показатели к ОФЗ-ИН (л)"""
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
    """ Возвращает нагрузку на бюджет по ОФЗ-ПД с итогом"""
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

def build_lens_report(in_gross, pd_gross,deflat, conf) -> pd.DataFrame:
    """Подсчитывает линзы размещения и расмотрения облигаций"""
    in_with_vuchet = in_gross['Сумма затрат с вычетом'].iloc[0]
    year = int(pd.to_numeric(pd_gross['Год'], errors='coerce').max())
    D = (1/deflat.data['Дефлятор']).sum() # реальные купоны (камулятивный дефлятор)
    I = (deflat.data['Инфляция']/(1+deflat.data['Инфляция'])).sum() # реальная индексация для ИН
    vuchet_real = conf.attract_funds * conf.ndfl_ratio / deflat.data['Дефлятор'].iloc[-1]
    costs_real_pd = pd_gross.loc[pd_gross['Год'] == year, 'Купоны'].iloc[0]  * D
    costs_real_in = conf.attract_funds * (I + 3*conf.coupon_ofz_oin_ratio)
    rows = [
        {
            'Линза':                  'Валовая',
            'Затраты на ОФЗ-ИН (л)': in_gross['Сумма затрат'].iloc[0],
            'Затраты на ОФЗ-ПД':     pd_gross['Купоны'].iloc[-1],
            'Затраты на ОФЗ-ПД реальные': costs_real_pd,
            'Затраты ОФЗ-ИН (л) реальные': costs_real_in 
        },
        {
            'Линза':                  'Гибридная',
            'Затраты на ОФЗ-ИН (л)': in_with_vuchet, 
            'Затраты на ОФЗ-ПД':     pd_gross['Купоны'].iloc[-1],
            'Затраты на ОФЗ-ПД реальные': costs_real_pd,
            'Затраты ОФЗ-ИН (л) реальные': costs_real_in + vuchet_real
        },  
        {
            'Линза':                  'Фискальная',
            'Затраты на ОФЗ-ИН (л)': in_with_vuchet,     # намеренно то же не сотри сдуру по думай сначала     
            'Затраты на ОФЗ-ПД':     pd_gross['Нетто-затраты'].iloc[-1],
            'Затраты на ОФЗ-ПД реальные': pd_gross.loc[pd_gross['Год'] == year, 'Нетто-затраты'].iloc[0]  * D,
            'Затраты ОФЗ-ИН (л) реальные': costs_real_in + vuchet_real

        },
    ]
    df = pd.DataFrame(rows).set_index('Линза')
    df['Экономия номинал'] = df['Затраты на ОФЗ-ПД'] - df['Затраты на ОФЗ-ИН (л)']
    df['Экономия реальная'] = df['Затраты на ОФЗ-ПД реальные'] - df['Затраты ОФЗ-ИН (л) реальные']
    return df


if __name__ == '__main__':
    cfg = ModelConfig()
    df = cfg.coupon_ofz_oin_ratio
    inf = InflationRatePreparer()
    df = build_government_ofz_in(config= cfg,inf_res=inf)
    print(df.to_string(float_format=lambda x: f'{x:.2f}'))
    df2 = sum_government_ofz_in(config= cfg, df= df)
    print(df2.to_string(float_format=lambda x: f'{x:.2f}'))
    df3 = build_government_ofz_pd(config=cfg, years= inf)
    print(df3.to_string(float_format=lambda x: f'{x:.2f}'))
    df4 = build_lens_report(in_gross=df2,pd_gross=df3,deflat=inf, conf=cfg)
    print(df4.to_string(float_format=lambda x: f'{x:.2f}'))
    
    
    