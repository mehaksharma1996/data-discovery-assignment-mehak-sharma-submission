import sys, json
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

# Example: using Selenium to extract HTML content from a URL
def main():
    payload = json.loads(sys.stdin.read() or "{}")
    url = payload.get("url")
    if not url:
        print(json.dumps({"error": "missing url"}))
        return

    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36")
    options.add_argument("--lang=en-US")
    options.add_argument("--window-size=1365,768")
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(25)

    try:
        driver.get(url)
        html = driver.page_source
        print(json.dumps({
            "url": url,
            "html": html
        }))
    except Exception as e:
        print(json.dumps({"url": url, "error": str(e)}))
    finally:
        try:
            driver.quit()
        except Exception:
            pass

if __name__ == "__main__":
    main()
