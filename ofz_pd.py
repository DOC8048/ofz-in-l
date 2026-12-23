import pandas as pd

from inflationpreparer import InflationRatePreparer
from ofz_in_l import Instrument, ModelConfig


class OFZ_PD(Instrument):
    def __init__(self,config: ModelConfig, inf_res: InflationRatePreparer):
        super().__init__(config, inf_res)
        self.config = config

        self._calculate_ofz_pd()

    def _calculate_ofz_pd(self):

        ofz_pd = self.years
        ofz_pd['Привлекаемые средства'] = self.config.attract_funds
        ofz_pd ["Количество человек"] = self.config.people_count
        ofz_pd ["Ставка купона"] = self.config.coupon_ofz_pd_ratio
        ofz_pd ["На руках у человека, руб"] = self.hand_people
        ofz_pd ['Облигаций, штук'] = ofz_pd ['На руках у человека, руб'] / self.config.face_ofz_pd
        ofz_pd ['Купон'] = self.config.face_ofz_pd * self.config.coupon_ofz_pd_ratio
        ofz_pd ["Купоны номинал, руб"] = ofz_pd ["Купон"] * ofz_pd ['Облигаций, штук']
        ofz_pd ['НДФЛ'] = ofz_pd ['Купоны номинал, руб'] * self.config.ndfl_ratio
        ofz_pd ['Купон после НДФЛ'] = ofz_pd['Купоны номинал, руб'] - ofz_pd ['НДФЛ']
        ofz_pd['Дефлятор']= self.deflator
        ofz_pd['Реальный купон'] = ofz_pd['Купон после НДФЛ'] / ofz_pd['Дефлятор']
        self.data = ofz_pd



    def real_income(self):
        h = self.hand_people # 190 000, скаляр
        defl_T = self.deflator.iloc[-1]
        nominal_pogah = self.hand_people / defl_T
        real_income = self.data['Реальный купон'].sum() + (nominal_pogah-h)
        nominal_income = (
            self.data['Купон после НДФЛ'].sum() + h
            )

        return pd.DataFrame({
            'Номинал, руб':                   [h],
            'Погашение номинала':[nominal_pogah],
            'Номинальный доход, руб':         [nominal_income],
            'Реальный доход за период, руб':  [real_income],
            'Реальная доходность, % годовых': [
                ((1 + real_income / h) ** (1 / len(self.data)) - 1) * 100
            ],
        }, index=['Поток ОФЗ-ПД'])

if __name__ == '__main__':
    ofz_pd = OFZ_PD(config=ModelConfig(),inf_res=InflationRatePreparer())
    print(ofz_pd.data)
    print(ofz_pd.real_income())