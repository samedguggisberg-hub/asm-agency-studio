from io import BytesIO
from pathlib import PurePath
import zipfile

import pandas as pd


class EmptySalesUploadError(ValueError):
    """Raised when an uploaded report has no readable header or rows."""


def parse_sales_upload(file_name: str, contents: bytes) -> pd.DataFrame:
    if not contents:
        raise EmptySalesUploadError("The uploaded file is empty.")

    suffix = PurePath(file_name).suffix.lower()
    try:
        if suffix == ".csv":
            dataframe = pd.read_csv(BytesIO(contents), encoding="utf-8-sig")
        elif suffix in {".xlsx", ".xls"}:
            dataframe = pd.read_excel(BytesIO(contents))
        else:
            raise ValueError("Upload a CSV or Excel spreadsheet.")
    except pd.errors.EmptyDataError as error:
        raise EmptySalesUploadError(
            "The CSV has no header row or data to analyze."
        ) from error
    except zipfile.BadZipFile as error:
        raise ValueError("The Excel workbook is corrupt or unreadable.") from error

    if len(dataframe.columns) == 0:
        raise EmptySalesUploadError("The spreadsheet has no columns to analyze.")
    return dataframe
