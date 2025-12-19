import pandas as pd
from io import StringIO
from pathlib import Path
from datetime import datetime, timedelta

def validate_raw():
    PATH_ROOT = Path(__file__).parent.parent.parent
    path_raw_csv = PATH_ROOT / "data" / "raw"
    file = f"{validate_day()}"
    df = pd.read_csv(path_raw_csv / file)
    print("head:", "\n",df.head())
    print("shape:", "\n",df.shape)
    print("info:", "\n", df.info())
    print("Null:", "\n",df.isna().sum())
    print("duplicated", "\n", df.duplicated().sum())
    print("Describe","\n",df.describe())
    
def validate_day():
    #prod
    # now_formatt = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    # test
    now_formatt = "2025-12-17_raw.csv"
    return now_formatt
validate_raw()