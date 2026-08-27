import os
import unittest
from unittest.mock import patch

import httpx

from index_energia import (
    AuthenticationError,
    ConfigurationError,
    DailyHourlyPeriod,
    DailyMonthlyHourlyPeriod,
    GenerationPowerSource,
    IndexEnergia,
    Submarket,
)
from index_energia.models.v1.pricing import CmoPricingData, PldPricingData


class PricingTests(unittest.TestCase):
    def test_generation_hourly_uses_typed_defaults(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            self.assertEqual(request.url.path, "/v1/data/ons/generation/hourly")
            self.assertEqual(request.url.params["submarket"], "SU")
            self.assertEqual(request.url.params["power_source"], GenerationPowerSource.WIND.value)
            return httpx.Response(
                200,
                json={
                    "success": True,
                    "data": {
                        "last_update": "2026-08-23T02:38:00-03:00",
                        "today": [{"time": "00:00", "value": 6.46}],
                        "yesterday": [],
                        "week_ago": [],
                    },
                },
            )

        with IndexEnergia(
            "ie_live_test_secret",
            base_url="https://example.test",
            transport=httpx.MockTransport(handler),
        ) as sdk:
            result = sdk.ons.generation.hourly()

        assert result.data is not None
        self.assertEqual(result.data.today[0].value, 6.46)

    def test_pld_prices_send_auth_and_return_typed_data(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            self.assertEqual(request.url.path, "/v1/data/ccee/pld")
            self.assertEqual(request.url.params["limit"], "30")
            self.assertEqual(request.url.params["period"], "daily")
            self.assertEqual(request.url.params["submarket"], "SE")
            self.assertEqual(request.headers["Authorization"], "Bearer ie_live_test_secret")
            return httpx.Response(
                200,
                json={
                    "success": True,
                    "status_code": 200,
                    "data": {
                        "data": [
                            {
                                "date": "2026-08-23",
                                "submarket": "SUDESTE",
                                "price": 109.03,
                                "full_date": "2026-08-23 00:00",
                            }
                        ]
                    },
                },
            )

        with IndexEnergia(
            "ie_live_test_secret",
            base_url="https://example.test",
            transport=httpx.MockTransport(handler),
        ) as sdk:
            result = sdk.ccee.pld.prices(
                limit=30,
                period=DailyMonthlyHourlyPeriod.DAILY,
                submarket=Submarket.SE,
            )

        self.assertIsInstance(result.data, PldPricingData)
        assert result.data is not None
        self.assertEqual(result.data.data[0].price, 109.03)
        self.assertEqual(result.to_records()[0]["submarket"], "SUDESTE")

    def test_cmo_uses_environment_key_and_default_frequency(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            self.assertEqual(request.url.params["frequency"], DailyHourlyPeriod.HOURLY.value)
            self.assertEqual(request.headers["Authorization"], "Bearer ie_live_from_env")
            return httpx.Response(
                200,
                json={
                    "success": True,
                    "data": {
                        "recent_date": "2026-08-23",
                        "data": [
                            {
                                "date": "2026-08-23",
                                "submarket": "SUL",
                                "price": None,
                            }
                        ],
                    },
                },
            )

        with patch.dict(os.environ, {"API_KEY_SECRET": "ie_live_from_env"}), IndexEnergia(
            base_url="https://example.test",
            transport=httpx.MockTransport(handler),
        ) as sdk:
            result = sdk.ons.cmo.prices(days=7)

        self.assertIsInstance(result.data, CmoPricingData)
        self.assertIsNone(result.to_records()[0]["price"])

    def test_missing_key_fails_before_request(self) -> None:
        with patch.dict(os.environ, {}, clear=True), self.assertRaises(ConfigurationError):
            IndexEnergia()

    def test_authentication_error_preserves_contract_fields(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            return httpx.Response(
                401,
                headers={"x-request-id": "req-123"},
                json={
                    "success": False,
                    "detail": "Usuário não autenticado.",
                    "code": "unauthenticated",
                    "status_code": 401,
                },
            )

        with IndexEnergia(
            "ie_live_invalid",
            base_url="https://example.test",
            transport=httpx.MockTransport(handler),
        ) as sdk, self.assertRaises(AuthenticationError) as raised:
            sdk.ons.cmo.prices(days=1)

        self.assertEqual(raised.exception.code, "unauthenticated")
        self.assertEqual(raised.exception.request_id, "req-123")


if __name__ == "__main__":
    unittest.main()