import os
import json
import requests
from playwright.sync_api import sync_playwright

def main():
    # Fetch Apps Script API URL from GitHub Secrets
    APPS_SCRIPT_URL = os.environ.get("APPS_SCRIPT_URL")
    if not APPS_SCRIPT_URL:
        print("Error: APPS_SCRIPT_URL secret is not set.")
        return

    print("Launching headless browser to bypass JavaScript wall...")
    portal_url = "https://sikkimtender.gov.in/nicgep/app"
    extracted_titles = []
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        
        print(f"Navigating to {portal_url}...")
        page.goto(portal_url, wait_until="networkidle")
        page.wait_for_timeout(5000) # Wait for backend scripts to finish executing

        # Extract all tender anchor links matching GePNIC framework pattern
        links = page.locator("a[id*='DirectLink']").all()
        print(f"Found {len(links)} raw structural links. Filtering...")

        for link in links:
            title = link.inner_text().strip()
            # Basic validation to skip pagination and standard UI elements
            if len(title) > 15 and "More..." not in title:
                extracted_titles.append(title)
                
        browser.close()

    print(f"Extraction finished. Extracted {len(extracted_titles)} tenders total.")

    # 2. Transfer Data via API Call to Google Apps Script
    if extracted_titles:
        print("Sending payload to Google Apps Script Web App...")
        payload = {"tenders": extracted_titles}
        
        try:
            response = requests.post(
                APPS_SCRIPT_URL, 
                data=json.dumps(payload), 
                headers={"Content-Type": "application/json"}
            )
            print("API Response:", response.text)
        except Exception as e:
            print(f"Failed to transmit data to Apps Script: {e}")
    else:
        print("No tenders scraped. Aborting API transmission.")

if __name__ == "__main__":
    main()
