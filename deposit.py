import pandas as pd

from inflationpreparer import InflationRatePreparer
from ofz_in_l import Instrument, ModelConfig


class DEPOZIT(Instrument):
    def __init__(self,config: ModelConfig, inf_res: InflationRatePreparer):
        super().__init__(config, inf_res)
        self.config = config
        self._calculate()

    def _calculate(self):
        depozit = self.years
        depozit['Привлекаемые средства'] = self.config.attract_funds
        depozit['Количество человек'] = self.config.people_count 
        depozit['На руках у человека'] = self.hand_people
        depozit ['Ставка депозита'] = self.dep_rate
        depozit ['Коэффициент'] = 1 + self.dep_rate #  ВЕРНУТЬ НА СЛОЖНЫЕ ПРОЦЕНТ ПОЗЖЕ 
        depozit ['Накопленный множитель'] = depozit ['Коэффициент'].cumprod()
        initial_amount = self.hand_people
        depozit ['Сумма на конец года'] = initial_amount * depozit ['Накопленный множитель']
        depozit ['Сумма на начало года'] = initial_amount
        depozit.loc [depozit.index > 0, 'Сумма на начало года'] = depozit['Сумма на конец года']. shift (1)
        depozit['Проценты']= depozit['Сумма на конец года'] - depozit['Сумма на начало года']
        depozit = depozit [["Год", 
                            "Привлекаемые средства", # перезаписываем в нужном порядке
                           "Количество человек", 
                           "На руках у человека",
                           "Ставка депозита",
                           "Коэффициент",
                           "Накопленный множитель",
                           "Сумма на начало года",
                           "Сумма на конец года",
                            "Проценты"]]
        self.data = depozit

    def real_income(self):
        h = self.hand_people # 190 000, скаляр
        defl_T = self.deflator.iloc[-1]
        real_income = self.data['Сумма на конец года'].iloc[-1] / defl_T - h
        
        return pd.DataFrame({
            'Номинальный доход, руб': [self.data['Сумма на конец года'].iloc[-1]],
            'Реальный доход за период, руб':  [real_income],
            'Реальная доходность, % годовых': [
                ((1 + real_income / h) ** (1 / len(self.data)) - 1) * 100
            ],
        }, index=['Поток ДЕПОЗИТ    '])
if __name__ == '__main__':
    deposit = DEPOZIT(config=ModelConfig(),inf_res=InflationRatePreparer())
    print(deposit.data)
    print(deposit.real_income())