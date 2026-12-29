"""
The purpose of this script is to collect data from the "Diversos" 
section of the CEAGESP website.

Workflow: open the quotes page in Chrome (using Selenium), 
select the group and yesterday’s date, extract the table from the HTML, 
and save it to data/raw/YYYY-MM-DD_raw.csv.
"""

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
    """Locate the page containing the ("DIVERSOS") table for yesterday.
    Data collection occurs only on Tuesdays, Thursdays, and Saturdays,
    to retrieve information for Monday, Wednesday, and Friday.
    """
    
    now = datetime.now().weekday()

    # Weekday: 0 = monday... , 6 = Sunday
    if now in [0, 2, 4, 6]:
        return None


    # Selenium configuration
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service)

    # Open the website
    url = "https://ceagesp.gov.br/cotacoes/#cotacao"
    driver.get(url)
    driver.maximize_window()
    driver.implicitly_wait(3)

    # Get the table "Diversos"
    select_element = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "grupo"))
    )
    select = Select(select_element)
    select.select_by_value("DIVERSOS")
    date_field = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.CLASS_NAME, "cot_data"))
    )

    # Select currate date
    date = datetime.now()
    correct_day = date - timedelta(days=1)
    formatted_date = correct_day.strftime("%d/%m/%Y")


    # Populates the date via JavaScript and triggers the "change" event,
    # so that the page detects that the value has changed
    driver.execute_script("""
    arguments[0].value = arguments[1];
    arguments[0].dispatchEvent(new Event('change'));
    """, date_field, formatted_date)

    # Click the button that checks the quote
    WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.CLASS_NAME, "d_block"))
    ).click()

    # Wait for the results table to appear
    WebDriverWait(driver, 20).until(
        EC.presence_of_element_located((By.CLASS_NAME, "contacao_lista"))
    )

    # Return the results table and close the driver
    html = driver.page_source

    driver.quit()

    return html

def html_to_raw_csv(html):
    # Transforms the HTML of the "DIVERSOS" table into a CSV file.
    df_raw = pd.read_html(StringIO(html), decimal=",", thousands=".")[0]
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

if __name__ == "__main__":
    html = get_ceagesp_page()
    if html is not None:
        html_to_raw_csv(html)