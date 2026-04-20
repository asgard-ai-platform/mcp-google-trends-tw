"""Unit tests for pytrends connector helpers (no network)."""

from __future__ import annotations

import unittest

import pandas as pd

from connectors.pytrends_client import dataframe_to_payload


class TestDataframeToPayload(unittest.TestCase):
    def test_empty_dataframe(self) -> None:
        out = dataframe_to_payload(pd.DataFrame())
        self.assertEqual(out["rows"], [])
        self.assertEqual(out["columns"], [])

    def test_series(self) -> None:
        s = pd.Series(["a", "b"], name="title")
        out = dataframe_to_payload(s)
        self.assertEqual(len(out["rows"]), 2)

    def test_multiindex_columns(self) -> None:
        arrays = [["foo", "foo", "bar", "bar"], ["one", "two", "one", "two"]]
        df = pd.DataFrame([[1, 2, 3, 4]], columns=pd.MultiIndex.from_arrays(arrays))
        out = dataframe_to_payload(df)
        self.assertEqual(len(out["columns"]), 5)  # index + 4 flattened


if __name__ == "__main__":
    unittest.main()
