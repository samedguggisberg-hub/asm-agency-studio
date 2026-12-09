import pytest

from client_demos.sales_upload import EmptySalesUploadError, parse_sales_upload


def test_parse_sales_upload_strips_utf8_bom_from_csv_headers():
    dataframe = parse_sales_upload(
        "sales.csv",
        b"\xef\xbb\xbfDate,Revenue_GHS\n2026-01-01,25.50\n",
    )

    assert dataframe.columns.tolist() == ["Date", "Revenue_GHS"]
    assert dataframe.iloc[0]["Revenue_GHS"] == 25.5


@pytest.mark.parametrize("contents", [b"", b"\xef\xbb\xbf"])
def test_parse_sales_upload_reports_empty_csv(contents):
    with pytest.raises(EmptySalesUploadError):
        parse_sales_upload("sales.csv", contents)


def test_parse_sales_upload_rejects_unsupported_file_types():
    with pytest.raises(ValueError, match="CSV or Excel"):
        parse_sales_upload("sales.txt", b"not a spreadsheet")
