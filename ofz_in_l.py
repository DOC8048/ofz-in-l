import pandas as pd

from inflationpreparer import InflationRatePreparer


class ModelConfig:
    def __init__(
        self, 
        attract_funds: float =380_000_000_000,
        coupon_ofz_in=2.5,
        coupon_ofz_pd=15.68,
        face_ofz_in: float=10000,
        face_ofz_pd: float=1000,
        people_count: float=2_000_000,
        ndfl: float=13
    ):
       
        self.attract_funds = attract_funds   # Теперь это не ключ, а свойство объекта
        self.coupon_ofz_in = coupon_ofz_in
        self.coupon_ofz_pd = coupon_ofz_pd
        self.face_ofz_in = face_ofz_in
        self.face_ofz_pd = face_ofz_pd
        self.people_count = people_count
        self.ndfl = ndfl

    @property
    def coupon_ofz_oin_ratio(self) -> float:
        return self.coupon_ofz_in / 100
    @property
    def coupon_ofz_pd_ratio(self) -> float:
        return self.coupon_ofz_pd / 100
    @property
    def ndfl_ratio (self) -> float:
        return self.ndfl / 100

class Instrument:
    """Общая часть всех инструментов: настройки, инфляция, сумма на руках."""
    def __init__(self, config: ModelConfig, inf_res: InflationRatePreparer):
        self.config = config
        self.inf_data = inf_res # type: ignore
    @property
    def years(self) -> pd.DataFrame:
        assert self.inf_data.data is not None
        return self.inf_data.data[['Год']].copy()
    @property
    def dep_rate (self) -> pd.DataFrame:
        assert self.inf_data.data is not None
        return self.inf_data.data[['Ставка депозита']].copy()
    @property
    def hand_people(self) -> float:
        # константа на весь период: взнос / число людей
        return self.config.attract_funds / self.config.people_count
    
    @property
    def deflator (self) -> pd.Series:
        assert self.inf_data.data is not None
        return self.inf_data.data['Дефлятор'].copy()


class OFZ_IN_L(Instrument):
    """
    Класс для ОФЗ-ИН (индексируемые).
    """
    
    # Это метод класса (как твоя функция, но внутри класса)
    def __init__(self, config: ModelConfig, inf_res: InflationRatePreparer):
        """
        Принимаем готовые настройки и данные по инфляции.
        Сразу все считаем и сохраняем результат в self.
        """
        super().__init__(config, inf_res)

        
        self._calculate_ofz_in_l()  
    def _calculate_ofz_in_l(self):
        """
        Сюда переносим тело твоей функции calculate_ofz_in_l.
        Обрати внимание: нет никакого 'const' и 'inf_res' в аргументах!
        Мы берем их из self (из самого себя).
        """
        # Создаем копию данных (как у тебя было)
        assert self.inf_data.data is not None
        ofz_in_l = self.inf_data.data.copy()
        
        # Вместо const['...'] пишем self.config.attract_funds
        ofz_in_l['Привлекаемые средства'] = self.config.attract_funds
        ofz_in_l['Количество человек'] = self.config.people_count 
        ofz_in_l['Ставка купона'] = self.config.coupon_ofz_oin_ratio
        ofz_in_l['На руках у человека, руб'] = self.hand_people
        ofz_in_l['Облигаций штук'] = ofz_in_l['На руках у человека, руб'] / self.config.face_ofz_in  # Номинал можно вынести в конфиг
        ofz_in_l['Дефлятор']= self.deflator
        ofz_in_l['Номинал после индексации'] = self.config.face_ofz_in*ofz_in_l['Дефлятор']
        ofz_in_l['Номинал на начало'] = float(self.config.face_ofz_in)
        ofz_in_l.loc[ofz_in_l.index > 0, 'Номинал на начало'] = ofz_in_l['Номинал после индексации'].shift(1).fillna(self.config.face_ofz_in)
        ofz_in_l['Индексация номинала'] = ofz_in_l['Номинал на начало'] * ofz_in_l['Инфляция']
        ofz_in_l['Купон, руб'] = ofz_in_l['Номинал после индексации'] * ofz_in_l['Ставка купона']
        ofz_in_l['Купонный доход, всего'] = ofz_in_l['Купон, руб']*ofz_in_l['Облигаций штук']
        ofz_in_l['Реальный купон'] = ofz_in_l['Купонный доход, всего']/ofz_in_l['Дефлятор']
        ofz_in_l = ofz_in_l[['Год', # перезаписываем в нужном порядке
         'Привлекаемые средства',
         'Количество человек',
         'Инфляция',
         'Ставка купона',
         'На руках у человека, руб',
         'Облигаций штук',
         'Дефлятор',
         'Номинал на начало',
         'Индексация номинала',
         'Номинал после индексации',
         'Купон, руб',
         'Купонный доход, всего',
         'Реальный купон'
        ]]

        self.data = ofz_in_l  

    def real_income(self):
        h = self.hand_people                              # 190 000, скаляр
        # index_nominal = self.data['Номинал после индексации'].iloc[-1] * self.data['Облигаций штук'].iloc[-1]
        defl_T = self.deflator.iloc[-1]
        vychet = h * self.config.ndfl_ratio               # вычет один, при погашении
        real_income = self.data['Реальный купон'].sum() + vychet / defl_T
        nominal_income = (
            self.data['Купонный доход, всего'].sum()
            + vychet
            + self.data['Номинал после индексации'].iloc[-1]
            * self.data['Облигаций штук'].iloc[0])   # ← .iloc[0]!

        return pd.DataFrame({
            'Номинал, руб':                   [h],
            # 'Погашение индексированного номинала':[index_nominal],
            'Номинальный доход, руб':         [nominal_income],
            'Реальный доход за период, руб':  [real_income],
            'Реальная доходность, % годовых': [
                ((1 + real_income / h) ** (1 / len(self.data)) - 1) * 100
            ],
        }, index=['Поток ОФЗ-ИН(л)'])


if __name__ == '__main__':
    ofz_in = OFZ_IN_L(config=ModelConfig(),inf_res=InflationRatePreparer())
    print(ofz_in.data)
    print(ofz_in.real_income())
