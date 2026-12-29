from buget import (
    build_government_ofz_in,
    build_government_ofz_pd,
    build_lens_report,
    sum_government_ofz_in,
)
from deposit import DEPOZIT
from For_investot import calculate_invest
from inflationpreparer import InflationRatePreparer
from ofz_in_l import OFZ_IN_L, ModelConfig
from ofz_pd import OFZ_PD


class Financial:
    def __init__(self, config: ModelConfig , prepare: InflationRatePreparer ):
        self.config = config
        self.prepare = prepare
        self._calculate()

    def _calculate(self):
        ofz_in = OFZ_IN_L(config=self.config, inf_res=self.prepare)
        ofz_pd = OFZ_PD(config=self.config, inf_res=self.prepare)
        depozit = DEPOZIT(config=self.config, inf_res=self.prepare)
        self.for_investor = calculate_invest(ofz_in, ofz_pd, depozit)
        self.gov_ofz_in = build_government_ofz_in(config=self.config, inf_res=self.prepare)
        self.sum_gov_ofz_in = sum_government_ofz_in(config=self.config,df=self.gov_ofz_in)
        self.gov_ofz_pd = build_government_ofz_pd(config=self.config, years=self.prepare)
        self.lens_report = build_lens_report(
            in_gross=self.sum_gov_ofz_in,
            pd_gross=self.gov_ofz_pd,
            deflat=self.prepare,
            conf=self.config
        )

if __name__ == '__main__':
    df = Financial(config= ModelConfig(),prepare=InflationRatePreparer(
        base_override=7.5, # тестовые, по умолчанию None
        inf_override=[8,9]
        ))
    print(df.for_investor)
    print(df.lens_report.to_string(float_format=lambda x: f'{x:.2f}'))
        

