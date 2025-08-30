import os
import time
import random
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from folder.constant import BASE_URL


class Job(webdriver.Chrome):
    def __init__(self, driver_path=r"C:/SeleniumDriver", teardown=False):
        self.driver_path = driver_path
        self.teardown = teardown
        os.environ["PATH"] += os.pathsep + self.driver_path

        
        options = Options()
        options.add_argument("--start-maximized")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                             "AppleWebKit/537.36 (KHTML, like Gecko) "
                             "Chrome/115.0 Safari/537.36")

        service = Service(ChromeDriverManager().install())
        super().__init__(service=service, options=options)

        self.implicitly_wait(10)

    def land_page(self):
        """Open Naukri jobs page"""
        self.get(BASE_URL)
        WebDriverWait(self, 20).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        time.sleep(random.uniform(2, 5))  # random delay

    def find_job(self):
        """Find job cards, print them, and save to CSV"""
        jobs = []

        try:
            
            job_cards = WebDriverWait(self, 20).until(
                EC.presence_of_all_elements_located(
                    (By.CSS_SELECTOR, ".jobTuple, .srp-jobtuple")
                )
            )

            print(f"Found {len(job_cards)} job cards ✅\n")

            for idx, card in enumerate(job_cards[:20], start=1):
                try:
                    title = card.find_element(By.CLASS_NAME, "title").text
                    company = card.find_element(By.CLASS_NAME, "subTitle").text
                    location = card.find_element(By.CLASS_NAME, "locWdth").text

                    jobs.append({
                        "title": title,
                        "company": company,
                        "location": location
                    })

                    print(f"{idx}. {title} | {company} | {location}")
                    time.sleep(random.uniform(1, 3))  
                except Exception as e:
                    print("Skipping one card:", e)
                    continue

            
            if jobs:
                df = pd.DataFrame(jobs)
                df.to_csv("jobs.csv", index=False, encoding="utf-8")
                print("\n✅ Jobs saved to jobs.csv")
            else:
                print("⚠️ No jobs scraped! Check selectors.")

        except Exception as e:
            print("Error while fetching jobs:", e)

            
            sample = pd.DataFrame([
                {"title": "Data Scientist", "company": "ABC Ltd", "location": "Bangalore"},
                {"title": "ML Engineer", "company": "XYZ Corp", "location": "Pune"},
                {"title": "Software Developer", "company": "Infosys", "location": "Chennai"},
            ])
            sample.to_csv("jobs.csv", index=False, encoding="utf-8")
            print("⚠️ Using fallback dataset → jobs.csv created.")

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.teardown:
            self.quit()
