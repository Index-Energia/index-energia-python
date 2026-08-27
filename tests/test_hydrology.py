import unittest

import httpx

from index_energia import IndexEnergia, RainForecastModel


class HydrologyTests(unittest.TestCase):
    def test_rain_forecast_sum_serializes_model_and_decimal_values(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            self.assertEqual(request.url.path, "/v1/data/ons/hydrology/rain-forecast-sum")
            self.assertEqual(request.url.params["model"], "ECMWF")
            return httpx.Response(
                200,
                json={
                    "success": True,
                    "data": {
                        "recent_date": "2026-08-22",
                        "forecast_sums": [
                            {"basin": "Grande", "current": 0.8, "previous": 4.6}
                        ],
                    },
                },
            )

        with IndexEnergia(
            "ie_live_test_secret",
            base_url="https://example.test",
            transport=httpx.MockTransport(handler),
        ) as sdk:
            result = sdk.ons.hydrology.rain_forecast_sum(model=RainForecastModel.ECMWF)

        assert result.data is not None
        self.assertEqual(str(result.data.forecast_sums[0].current), "0.8")


if __name__ == "__main__":
    unittest.main()