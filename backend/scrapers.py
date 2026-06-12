import time
from typing import Dict, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from backend.config import settings


class BaseScraper:
    def __init__(self):
        self.driver = None

    def _init_driver(self):
        opts = Options()
        if settings.headless_browser:
            opts.add_argument("--headless")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        opts.add_argument("--disable-gpu")
        opts.add_argument("--window-size=1920,1080")
        opts.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        if settings.chrome_driver_path:
            self.driver = webdriver.Chrome(executable_path=settings.chrome_driver_path, options=opts)
        else:
            self.driver = webdriver.Chrome(options=opts)

    def quit(self):
        if self.driver:
            self.driver.quit()
            self.driver = None


class PerplexityScraper(BaseScraper):
    BASE_URL = "https://www.perplexity.ai"

    def query(self, query_text: str, timeout: int = 40) -> Dict:
        self._init_driver()
        try:
            self.driver.get(self.BASE_URL)
            wait = WebDriverWait(self.driver, 15)
            textarea = wait.until(
                EC.presence_of_element_located((By.TAG_NAME, "textarea"))
            )
            textarea.clear()
            textarea.send_keys(query_text)
            textarea.send_keys(Keys.RETURN)
            time.sleep(timeout)
            elements = self.driver.find_elements(By.CSS_SELECTOR, "div.prose")
            answer = "\n\n".join(el.text for el in elements if el.text.strip())
            if not answer:
                body = self.driver.find_element(By.TAG_NAME, "body")
                answer = body.text
            return {
                "source": "perplexity",
                "query_text": query_text,
                "raw_response": answer[:8000],
                "response_metadata": {"scraper": "selenium"},
            }
        except Exception as e:
            return {
                "source": "perplexity",
                "query_text": query_text,
                "raw_response": f"[Perplexity scrape error: {e}]",
                "response_metadata": {"scraper": "selenium", "error": str(e)},
            }
        finally:
            self.quit()


class CopilotScraper(BaseScraper):
    BASE_URL = "https://copilot.microsoft.com"

    def query(self, query_text: str, timeout: int = 40) -> Dict:
        self._init_driver()
        try:
            self.driver.get(self.BASE_URL)
            wait = WebDriverWait(self.driver, 15)
            textarea = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "textarea, [contenteditable='true']"))
            )
            textarea.clear()
            textarea.send_keys(query_text)
            textarea.send_keys(Keys.RETURN)
            time.sleep(timeout)
            elements = self.driver.find_elements(By.CSS_SELECTOR, "div, p, article")
            answer = "\n\n".join(el.text for el in elements if el.text.strip())
            return {
                "source": "copilot",
                "query_text": query_text,
                "raw_response": answer[:8000],
                "response_metadata": {"scraper": "selenium"},
            }
        except Exception as e:
            return {
                "source": "copilot",
                "query_text": query_text,
                "raw_response": f"[Copilot scrape error: {e}]",
                "response_metadata": {"scraper": "selenium", "error": str(e)},
            }
        finally:
            self.quit()


async def run_scrapers(query_text: str) -> list:
    perplexity = PerplexityScraper()
    copilot = CopilotScraper()
    p_result = perplexity.query(query_text)
    c_result = copilot.query(query_text)
    results = []
    if not p_result["raw_response"].startswith("["):
        results.append(p_result)
    if not c_result["raw_response"].startswith("["):
        results.append(c_result)
    return results
