from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from bs4 import BeautifulSoup
import os, time
from Write_Matweb_Data import Write_Matweb_Data

chrome_path = r"C:\Users\amado\Documents\UTD Classes\Junior Year\Material Science\Selenium"
profile = "Profile 2"
driver_path = r"C:\Users\amado\Documents\UTD Classes\Junior Year\Material Science\chromedriver-win64\chromedriver.exe"
download_dir = os.path.join(os.path.expanduser("~"), "Downloads")

writer = Write_Matweb_Data()

prefs = {
    "download.default_directory": download_dir,
    "download.prompt_for_download": False,
    "download.directory_upgrade": True,
    "safebrowsing.enabled": True,
    "safebrowsing.disable_download_protection": True,
    "plugins.always_open_pdf_externally": True,
    "profile.default_content_settings.popups": 0
}

options = Options()
options.add_argument(f"--user-data-dir={chrome_path}")
options.add_argument(f"--profile-directory={profile}")
options.add_argument("--remote-debugging-port=9222")
options.add_argument("--no-first-run")
options.add_argument("--no-default-browser-check")
options.add_argument("--disable-popup-blocking")
options.add_argument("--disable-extensions")
# options.add_argument("--incognito")
options.add_experimental_option("prefs", prefs)

service = Service(driver_path)
driver = webdriver.Chrome(service=service, options=options)  # Creates an instance of chrome webdriver
driver.implicitly_wait(5)
print("Chrome Started")


def start_selenium():
    # login()
    driver.get("https://www.matweb.com/search/MaterialGroupSearch.aspx")  # URL to navigate to
    print("Webpage Loaded... Waiting")
    time.sleep(1)

    print("Selecting Polymers")
    polymers_expand = driver.find_element(By.ID, "ctl00_ContentMain_ucMatGroupTree_msTreeViewn5")
    polymers_expand.click()

    polymers_3d_add = driver.find_element(By.ID, "ctl00_ContentMain_ucMatGroupTree_msTreeViewt8")
    polymers_3d_add.click()

    find = driver.find_element(By.ID, "ctl00_ContentMain_btnSubmit")
    find.click()


def login():
    driver.get("https://www.matweb.com/membership/login.aspx")
    print("Login Page Loaded... Waiting")
    time.sleep(1)

    user_id = driver.find_element(By.ID, "ctl00_ContentMain_txtUserID")
    user_id.send_keys("jga210000@utdallas.edu")

    password = driver.find_element(By.ID, "ctl00_ContentMain_txtPassword")
    password.send_keys("MrFoltz4115")

    login_to_matweb = driver.find_element(By.XPATH, """//*[@id="aspnetForm"]/div[4]/table/tbody/tr[4]/td/input""")
    login_to_matweb.click()

    time.sleep(5)


def select_material_on_page(page_num):
    writer.new_page(page_num)
    # 2, 52
    i = 2
    while i < 52:
        if select_material(i):
            if(is_on_results_page()):
                i -=1
            else:
                scrape_material_data()

                # time.sleep(2)
                driver.back()
                time.sleep(1)
            
            while (is_on_material_page()):
                driver.back()
                time.sleep(1)

        else:
            print("No Material Found. Failed on index " + str(i))
            writer.close_page()
            return False
        
        i += 1
    
    writer.close_page()
    return True


def is_on_material_page():
    driver.implicitly_wait(1)
    try:
        driver.find_element(By.ID, "ctl00_ContentMain_ucDataSheet1_pnlMaterialData")
    except NoSuchElementException:
        driver.implicitly_wait(5)
        return False
    
    print("Got stuck on material page")
    return True


def is_on_results_page():
    driver.implicitly_wait(1)
    try:
        driver.find_element(By.ID, "ctl00_ContentMain_UcSearchResults1_pnlResultsFound")
    except NoSuchElementException:
        driver.implicitly_wait(5)
        return False
    
    print("Got stuck on results page")
    return True


def go_to_page(page_num):
    if is_on_results_page:
        page_selector = driver.find_element(By.ID, "ctl00_ContentMain_UcSearchResults1_drpPageSelect2")
        page_selector.click()

        time.sleep(2)

        desination = driver.find_element(By.XPATH, f"""//*[@id="ctl00_ContentMain_UcSearchResults1_drpPageSelect2"]/option[{page_num}]""")
        desination.click()


def select_material(material_number):
    if (is_on_material_page()):
        driver.back()
        time.sleep(1)

    try:
        material = driver.find_element(By.XPATH, f'//*[@id="tblResults"]/tbody/tr[{material_number}]//a')
        material.click()
        print(str(int(time.time())) + ": Selected Material " + str(material_number))

        return True
    except NoSuchElementException:
        return False
    except StaleElementReferenceException:
        print("Stale Element Reference")
        # This could infinitely loop
        select_material(material_number)


def scrape_material_data():
    material_data = []
    material = driver.find_element(By.XPATH, f'//*[@id="ctl00_ContentMain_ucDataSheet1_pnlMaterialData"]/table[1]/tbody/tr[1]/th')
    material_data.append(material.text)
    density = driver.find_element(By.XPATH, f'//*[@id="ctl00_ContentMain_ucDataSheet1_pnlMaterialData"]/table[2]/tbody/tr[3]/td[2]')
    material_data.append(density.text)

    writer.add_material(material_data)



if __name__ == "__main__":
    try:
        start_selenium()

        writer.new_scrape()

        page_num = 1
        while(select_material_on_page(page_num)):
            while (is_on_material_page()):
                    driver.back()
                    time.sleep(1)

            try:
                next_page = driver.find_element(By.ID, "ctl00_ContentMain_UcSearchResults1_lnkNextPage2")
            except NoSuchElementException:
                print("This is the last page")
                break
            
            next_page.click()
            page_num += 1
            print("Loaded page " + str(page_num))
        
        print("Finished scraping materials")

        time.sleep(10000)
    except KeyboardInterrupt:
        driver.close()
