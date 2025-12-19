from selenium import webdriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By   
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import Select
import pandas as pd
from datetime import datetime, timedelta
from io import StringIO
from pathlib import Path

def get_ceagesp_page():
    # Acess page of ceagesp and return the HTML of "DIVERSOS" table
    now = datetime.now().weekday()
    # 1 3 5
    if now in [0, 2, 4, 6]:
        return None

    url = "https://ceagesp.gov.br/cotacoes/#cotacao"
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service)
    driver.get(url)
    driver.maximize_window()
    driver.implicitly_wait(3)
    select_element = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "grupo"))
    )
    select = Select(select_element)
    select.select_by_value("DIVERSOS")
    date_field = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.CLASS_NAME, "cot_data"))
    )
    date = datetime.now()
    correct_day = date - timedelta(days=1)
    formatted_date = correct_day.strftime("%d/%m/%Y")

    driver.execute_script("""
    arguments[0].value = arguments[1];
    arguments[0].dispatchEvent(new Event('change'));
    """, date_field, formatted_date)

    WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.CLASS_NAME, "d_block"))
    ).click()

    WebDriverWait(driver, 20).until(
        EC.presence_of_element_located((By.CLASS_NAME, "contacao_lista"))
    )

    html = driver.page_source

    driver.quit()

    return html

def html_to_raw_csv(html):
    # Transforms the HTML of the "DIVERSOS" table into a CSV file.
    df_raw = pd.read_html(StringIO(html))[0]
    df = df_raw.copy()
    df.columns = df.iloc[1]

    df = df.iloc[2:].reset_index(drop=True)

    df = df.loc[:, ~df.columns.duplicated()]

    df = df.dropna(axis=1, how="all")

    df = df[df["Produto"].notna()]

    print(df)
    d = datetime.now()
    correct_day = d - timedelta(days=1)
    d = correct_day.strftime("%Y-%m-%d")
    
    PATH_ROOT = Path(__file__).parent.parent.parent

    folder = PATH_ROOT / "data" / "raw"

    file_name = f"{d}_raw.csv"

    folder.mkdir(parents=True, exist_ok=True)

    final_path = folder / file_name

    df.to_csv(final_path, index=False)

if get_ceagesp_page() is not None:
    html_to_raw_csv(get_ceagesp_page)