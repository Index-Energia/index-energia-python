from enum import Enum

 
class StringEnum(str, Enum):
    def __str__(self) -> str:
        return str(self.value)


class Submarket(StringEnum):
    SE = "SE"
    SU = "SU"
    NE = "NE"
    NO = "NO"


class SubmarketWithSin(StringEnum):
    SE = "SE"
    SU = "SU"
    NE = "NE"
    NO = "NO"
    SIN = "SIN"


class NormalizedSubmarket(StringEnum):
    SUDESTE = "SUDESTE"
    SUL = "SUL"
    NORDESTE = "NORDESTE"
    NORTE = "NORTE"
    SIN = "SIN"


class DailyHourlyPeriod(StringEnum):
    DAILY = "daily"
    HOURLY = "hourly"


class DailyMonthlyPeriod(StringEnum):
    DAILY = "daily"
    MONTHLY = "monthly"


class DailyMonthlyHourlyPeriod(StringEnum):
    DAILY = "daily"
    MONTHLY = "monthly"
    HOURLY = "hourly"


class DailyMonthlyYearlyPeriod(StringEnum):
    DAILY = "daily"
    MONTHLY = "monthly"
    YEARLY = "yearly"


class MonthlyYearlyPeriod(StringEnum):
    MONTHLY = "monthly"
    YEARLY = "yearly"


class AveragePeriodType(StringEnum):
    YTD = "ytd"
    CLOSED_MONTHS = "closed_months"


class GenerationPowerSource(StringEnum):
    HYDRO = "hydro"
    SOLAR = "solar"
    WIND = "wind"
    THERMAL = "thermal"
    NUCLEAR = "nuclear"


class GenerationAveragePowerSource(StringEnum):
    HYDRO = "hydro"
    SOLAR = "solar"
    WIND = "wind"
    THERMAL = "thermal"


class NormalizedPowerSource(StringEnum):
    WIND = "wind"
    HYDRO = "hydro"
    SOLAR = "solar"
    THERMAL = "thermal"
    NUCLEAR = "nuclear"
    BIOMASS = "biomass"
    TOTAL = "total"


class EnergyBalanceVariant(StringEnum):
    RAW = "raw"
    AVERAGE = "average"


class BalanceSummaryVariant(StringEnum):
    SUMMARY = "summary"
    YEARLY = "yearly"


class DecompRevision(StringEnum):
    PMO = "PMO"
    REV1 = "REV1"
    REV2 = "REV2"
    REV3 = "REV3"
    REV4 = "REV4"


class EnaVariant(StringEnum):
    STORABLE = "ena_armazenavel"
    GROSS = "ena_bruta"


class RainForecastModel(StringEnum):
    ETA = "ETA"
    GEFS = "GEFS"
    ECMWF = "ECMWF"


class EnaWeeklyTrackingVariant(StringEnum):
    ABSOLUTE = "absolute"
    PERCENTAGE = "percentage"


class EnaTrackingByVariant(StringEnum):
    BASIN = "bacia"
    SUBMARKET = "submercado"
    RESERVOIR = "reservatorio"
    RESERVOIR_EE = "reservatorioee"


class MonthlyFlowForecastVariant(StringEnum):
    ABSOLUTE_DECOMP = "absolute_decomp"
    PERCENTAGE_MLT = "percentage_mlt"
