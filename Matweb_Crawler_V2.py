from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import NoSuchElementException
from bs4 import BeautifulSoup
import pandas as pd
import time, os

# --- CONFIGURATION ---
chrome_path = r"C:\Selenium"
profile = "Profile 2"
driver_path = r"C:\Users\Joseph G. Amador\Downloads\chromedriver-win64\chromedriver-win64\chromedriver.exe"
output_csv = "matweb_materials.csv"

# --- SETUP CHROME ---
options = Options()
options.add_argument(f"--user-data-dir={chrome_path}")
options.add_argument(f"--profile-directory={profile}")
options.add_argument("--no-first-run")
options.add_argument("--no-default-browser-check")
options.add_argument("--disable-popup-blocking")
options.add_argument("--disable-extensions")
service = Service(driver_path)
driver = webdriver.Chrome(service=service, options=options)
driver.implicitly_wait(5)
print("Chrome Started")


def login():
    driver.get("https://www.matweb.com/membership/login.aspx")
    print("Logging in...")
    time.sleep(1)
    driver.find_element(By.ID, "ctl00_ContentMain_txtUserID").send_keys("jga210000@utdallas.edu")
    driver.find_element(By.ID, "ctl00_ContentMain_txtPassword").send_keys("MrFoltz4115")
    driver.find_element(By.XPATH, """//*[@id="aspnetForm"]/div[4]/table/tbody/tr[4]/td/input""").click()
    time.sleep(4)


def go_to_search_page():
    driver.get("https://www.matweb.com/search/MaterialGroupSearch.aspx")
    time.sleep(1)
    print("Selecting Polymers → 3D Printing Polymers")
    driver.find_element(By.ID, "ctl00_ContentMain_ucMatGroupTree_msTreeViewn5").click()  # Expand Polymers
    driver.find_element(By.ID, "ctl00_ContentMain_ucMatGroupTree_msTreeViewt8").click()  # 3D Printing / Additive
    driver.find_element(By.ID, "ctl00_ContentMain_btnSubmit").click()
    print("Search results loaded.")
    time.sleep(3)


from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def extract_material_data():
    """Extracts and returns all tables as a single DataFrame from the printable or current datasheet page."""
    try:
        title = driver.find_element(By.CSS_SELECTOR, "h1").text.strip()
    except NoSuchElementException:
        title = "Unknown Material"

    try:
        # --- Try multiple link variations for the printable page ---
        wait = WebDriverWait(driver, 5)
        link_element = None
        possible_texts = ["Printable Page", "Print", "DataSheet", "Printer-friendly"]

        for text in possible_texts:
            try:
                link_element = wait.until(EC.presence_of_element_located((By.PARTIAL_LINK_TEXT, text)))
                if link_element:
                    break
            except:
                continue

        if link_element:
            link = link_element.get_attribute("href")
            driver.execute_script("window.open(arguments[0]);", link)
            driver.switch_to.window(driver.window_handles[-1])
            time.sleep(1)
            html = driver.page_source
            driver.close()
            driver.switch_to.window(driver.window_handles[0])
        else:
            print(f"No printable link found for {title}, scraping current page instead.")
            html = driver.page_source

        # --- Parse all tables ---
        tables = pd.read_html(html)
        combined = pd.concat(tables, ignore_index=True)
        combined.insert(0, "Material", title)
        return combined

    except Exception as e:
        print(f"Error extracting {title}: {e}")
        return None


def extract_material_data2():
    """Extracts and returns all tables as a single DataFrame from the printable or current datasheet page."""
    try:
        title = driver.find_element(By.CSS_SELECTOR, "h1").text.strip()
    except NoSuchElementException:
        title = "Unknown Material"

    try:
        # --- Try multiple link variations for the printable page ---
        wait = WebDriverWait(driver, 5)
        link_element = None
        possible_texts = ["Printable Page", "Print", "DataSheet", "Printer-friendly"]

        for text in possible_texts:
            try:
                link_element = wait.until(EC.presence_of_element_located((By.PARTIAL_LINK_TEXT, text)))
                if link_element:
                    break
            except:
                continue

        if link_element:
            link = link_element.get_attribute("href")
            driver.execute_script("window.open(arguments[0]);", link)
            driver.switch_to.window(driver.window_handles[-1])
            time.sleep(1)
            html = driver.page_source
            driver.close()
            driver.switch_to.window(driver.window_handles[0])
        else:
            print(f"No printable link found for {title}, scraping current page instead.")
            html = driver.page_source

        # --- Parse all tables ---
        tables = pd.read_html(html)
        combined = pd.concat(tables, ignore_index=True)
        combined.insert(0, "Material", title)
        return combined

    except Exception as e:
        print(f"Error extracting {title}: {e}")
        return None


def select_material(row_num):
    try:
        element = driver.find_element(By.XPATH, f"""//*[@id="tblResults"]/tbody/tr[{row_num}]""")
        element.click()
        return True
    except NoSuchElementException:
        return False


if __name__ == "__main__":
    all_data = []

    try:
        login()
        go_to_search_page()

        for i in range(2, 5):  # adjust range based on how many materials MatWeb lists 2 - 53
            if not select_material(i):
                print("No more materials found.")
                break

            print(f"Processing material #{i - 1}...")
            df = extract_material_data()
            if df is not None:
                all_data.append(df)

            driver.back()
            time.sleep(1)

        if all_data:
            final_df = pd.concat(all_data, ignore_index=True)
            final_df.to_csv(output_csv, index=False)
            print(f"\n✅ All data saved to {output_csv}")
        else:
            print("No data extracted.")

    except KeyboardInterrupt:
        print("Stopped by user.")
    finally:
        driver.quit()
