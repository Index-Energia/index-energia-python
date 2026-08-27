import unittest

import httpx

from index_energia import IndexEnergia, SubmarketWithSin


class LoadTests(unittest.TestCase):
    def test_decomp_monthly_summary_deserializes_normalized_submarket_keys(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            self.assertEqual(request.url.path, "/v1/data/ons/load/decomp/monthly-summary")
            return httpx.Response(
                200,
                json={
                    "success": True,
                    "data": {
                        "data": {
                            "week_1": {
                                "sin": 80087.4,
                                "sul": 13429.97,
                                "sudeste": 44078.02,
                                "nordeste": 13504.84,
                                "norte": "-",
                                "type": "decomp_verified",
                                "start_date": "2026-08-01",
                                "end_date": "2026-08-07",
                            }
                        },
                        "recent_date": "2026-08-23",
                    },
                },
            )

        with IndexEnergia(
            "ie_live_test_secret",
            base_url="https://example.test",
            transport=httpx.MockTransport(handler),
        ) as sdk:
            result = sdk.ons.load.decomp.monthly_summary()

        assert result.data is not None
        row = result.data.data["week_1"]
        self.assertEqual(str(row.sudeste), "44078.02")
        self.assertEqual(row.norte, "-")

    def test_decomp_weekly_summary_deserializes_normalized_submarket_keys(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            self.assertEqual(request.url.path, "/v1/data/ons/load/decomp/weekly-summary")
            return httpx.Response(
                200,
                json={
                    "success": True,
                    "data": {
                        "data": {
                            "sudeste": {
                                "values": [
                                    {"date": "2026-08-08", "value": 44701.65, "type": "verified"}
                                ],
                                "avg_ons": 43691.15,
                                "avg_row": 45880.03,
                                "delta": 5.01,
                            }
                        },
                        "dates": ["2026-08-08"],
                        "recent_date": "2026-08-14 23:30",
                        "weeks": [],
                    },
                },
            )

        with IndexEnergia(
            "ie_live_test_secret",
            base_url="https://example.test",
            transport=httpx.MockTransport(handler),
        ) as sdk:
            result = sdk.ons.load.decomp.weekly_summary()

        assert result.data is not None
        self.assertEqual(str(result.data.data["sudeste"].avg_row), "45880.03")

    def test_load_by_submarket_uses_path_parameter_and_typed_timeline(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            self.assertEqual(request.url.path, "/v1/data/ons/load/SIN")
            return httpx.Response(
                200,
                json={
                    "success": True,
                    "data": {
                        "last_update": "2026-08-23T02:54:00",
                        "today": [{"time": "00:00", "value": 43648.5}],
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
            result = sdk.ons.load.by_submarket(SubmarketWithSin.SIN)

        assert result.data is not None
        self.assertEqual(str(result.data.today[0].value), "43648.5")

    def test_load_range_validation_happens_before_request(self) -> None:
        with IndexEnergia(
            "ie_live_test_secret",
            base_url="https://example.test",
            transport=httpx.MockTransport(lambda _: self.fail("request should not run")),
        ) as sdk, self.assertRaisesRegex(ValueError, "days must be between 1 and 395"):
            sdk.ons.load.average_last_days(days=0)


if __name__ == "__main__":
    unittest.main()