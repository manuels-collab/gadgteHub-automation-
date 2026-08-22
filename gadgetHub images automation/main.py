from playwright.sync_api import sync_playwright
from random import randint
import os

IMAGE_DIR = "downloaded_products"
os.makedirs(IMAGE_DIR, exist_ok=True)

with sync_playwright() as p:
    human_delay = randint(150, 450)
    browser = p.chromium.launch(
        channel="chrome", 
        headless=False, 
        slow_mo=human_delay
    )
    
    browser_context = browser.new_context(
        viewport={'width': randint(1366, 1920), 'height': randint(768, 1080)},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        locale="en-US",
        timezone_id="America/New_York"
    )

    browser_context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    page = browser_context.new_page()

    page.goto("https://gadgethub-lpst.onrender.com/login")
    
    page.get_by_label('Email').fill("manuelsdesk0029@gmail.com")
    page.get_by_label('password').fill("password")
    
    page.locator(".btn.auth-btn").click()
    
    page.get_by_text("Admin", exact=True).click()
    page.get_by_role("link", name="Products").nth(1).click()
    
    
    product_row = page.locator("tbody tr")
    
    product_list = product_row.count()
    for i in range(product_list):
        product_name = product_row.nth(i).locator("td").nth(1).inner_text()
        product_price = product_row.nth(i).locator("td").nth(2).inner_text()
        #print(f"Product Name: {product_name}, Price: {product_price}")
        
        new_page = browser_context.new_page()
        
        new_page.goto('https://google.com')
        
        new_page.locator(".QS5gu.sy4vM").nth(1).click()
        search_bar = new_page.locator(".gLFyf")
        search_bar.fill(product_name)
        search_bar.press("Enter")