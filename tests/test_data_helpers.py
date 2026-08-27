import tempfile
import unittest
from pathlib import Path

from index_energia.models.v1.pricing import PldPricingData
from index_energia.response import SdkResponse


class DataHelperTests(unittest.TestCase):
    def setUp(self) -> None:
        self.response = SdkResponse[PldPricingData].model_validate(
            {
                "success": True,
                "data": {
                    "data": [
                        {
                            "date": "2026-08-22",
                            "submarket": "SUDESTE",
                            "price": 100.0,
                            "full_date": "2026-08-22T00:00:00-03:00",
                        },
                        {
                            "date": "2026-08-23",
                            "submarket": "SUDESTE",
                            "price": 120.0,
                            "full_date": "2026-08-23T00:00:00-03:00",
                        },
                    ]
                },
            }
        )

    def test_dataframe_and_aggregation_reuse_in_memory_records(self) -> None:
        frame = self.response.to_dataframe()
        summary = self.response.aggregate(
            group_by="submarket",
            aggregations={"price": "mean"},
        )

        self.assertEqual(frame.shape, (2, 4))
        self.assertEqual(summary.loc[0, "submarket"], "SUDESTE")
        self.assertEqual(summary.loc[0, "price"], 110.0)

    def test_excel_export_writes_selected_records(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "pld.xlsx"
            returned = self.response.to_excel(output, sheet_name="PLD")

            self.assertEqual(returned, output)
            self.assertTrue(output.is_file())
            self.assertGreater(output.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()