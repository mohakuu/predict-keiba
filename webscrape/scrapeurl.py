#coding:utf-8
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select,WebDriverWait
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import NoSuchElementException
from selenium import webdriver
import sys
import re
import csv
import time

def get_urls(year, mon):
    urls = []
    options = Options()
    options.add_argument('--headless=new')
    # Selenium 4.6 以降は Selenium Manager が Chrome に合う ChromeDriver を自動で用意する
    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver,10)
    URL = "https://db.netkeiba.com/?pid=race_search_detail"
    driver.get(URL)
    time.sleep(1)
    wait.until(EC.presence_of_all_elements_located)


    start_year = year
    start_mon = mon
    end_year = year
    end_mon = mon

    start_year_element = driver.find_element(By.NAME, 'start_year')
    start_year_select = Select(start_year_element)
    start_year_select.select_by_value(str(start_year))
    start_mon_element = driver.find_element(By.NAME, 'start_mon')
    start_mon_select = Select(start_mon_element)
    start_mon_select.select_by_value(str(start_mon))
    end_year_element = driver.find_element(By.NAME, 'end_year')
    end_year_select = Select(end_year_element)
    end_year_select.select_by_value(str(end_year))
    end_mon_element = driver.find_element(By.NAME, 'end_mon')
    end_mon_select = Select(end_mon_element)
    end_mon_select.select_by_value(str(end_mon))

    for i in range(5,6):
        terms = driver.find_element(By.ID, "check_Jyo_"+ str(i).zfill(2))
        terms.click()
    # 1ページの表示件数を100件にする
    list_element = driver.find_element(By.NAME, 'list')
    list_select = Select(list_element)
    list_select.select_by_value("100")

    frm = driver.find_element(By.CSS_SELECTOR, "#db_search_detail_form > form")
    frm.submit()
    time.sleep(5)
    wait.until(EC.presence_of_all_elements_located)
    while True:
        wait.until(EC.presence_of_all_elements_located)

        try:
            all_rows = driver.find_element(By.CLASS_NAME, 'race_table_01').find_elements(By.TAG_NAME, "tr")
        except NoSuchElementException:
            break
        for row in range(1, len(all_rows)):
            race_href=all_rows[row].find_elements(By.TAG_NAME, "td")[4].find_element(By.TAG_NAME, "a").get_attribute("href")
            urls.append(race_href)
        try:
            target = driver.find_elements(By.LINK_TEXT, "次")[0]
            time.sleep(4)
            driver.execute_script("arguments[0].click();", target)
        except IndexError:
            break
    driver.quit()
    return urls
