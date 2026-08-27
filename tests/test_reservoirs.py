import unittest

import httpx

from index_energia import IndexEnergia
from index_energia.enums import NormalizedSubmarket


class ReservoirsTests(unittest.TestCase):
    def test_earm_and_ena_tracking_deserializes_normalized_submarket(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            self.assertEqual(
                request.url.path,
                "/v1/data/ons/reservoirs/earm-and-ena-tracking",
            )
            return httpx.Response(
                200,
                json={
                    "success": True,
                    "data": {
                        "reservoirs": [
                            {
                                "basin": "IGUACU",
                                "reservoir": "GARIBALDI",
                                "submarket": "SUL",
                                "date": "2026-08-23T02:00:00",
                            }
                        ],
                        "recent_date": "2026-08-23T02:00:00",
                        "partial_forecast": {"forecast": {}},
                    },
                },
            )

        with IndexEnergia(
            "ie_live_test_secret",
            base_url="https://example.test",
            transport=httpx.MockTransport(handler),
        ) as sdk:
            result = sdk.ons.reservoirs.earm_and_ena_tracking()

        assert result.data is not None
        self.assertEqual(
            result.data.reservoirs[0].submarket,
            NormalizedSubmarket.SUL,
        )

    def test_search_serializes_structured_filters(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            self.assertEqual(
                request.url.path, "/v1/data/ons/reservoirs/hourly-tracking-search"
            )
            self.assertEqual(request.url.params["filters"], '[{"submarket":"SUDESTE"}]')
            self.assertEqual(request.url.params["limit"], "10")
            return httpx.Response(
                200,
                json={
                    "success": True,
                    "data": {
                        "reservoirs": [
                            {"reservoir": "GARIBALDI", "title": "GARIBALDI (0% SU)"}
                        ]
                    },
                },
            )

        with IndexEnergia(
            "ie_live_test_secret",
            base_url="https://example.test",
            transport=httpx.MockTransport(handler),
        ) as sdk:
            result = sdk.ons.reservoirs.search_hourly_tracking(
                filters=[{"submarket": "SUDESTE"}], limit=10
            )

        assert result.data is not None
        self.assertEqual(result.data.reservoirs[0].reservoir, "GARIBALDI")


if __name__ == "__main__":
    unittest.main()