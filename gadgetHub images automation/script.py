import os
import base64
from random import randint, uniform
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

load_dotenv()

IMAGE_DIR = "downloaded_products"
os.makedirs(IMAGE_DIR, exist_ok=True)

USER_PROFILE_DIR = os.path.abspath("google_trusted_profile")

email = os.getenv("email")
password = os.getenv("password")

with sync_playwright() as p:
    human_delay = randint(150, 450)
    
    browser_context = p.chromium.launch_persistent_context(
        user_data_dir=USER_PROFILE_DIR,
        channel="chrome", 
        headless=False, 
        slow_mo=human_delay,
        viewport={'width': randint(1366, 1920), 'height': randint(768, 1080)},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        locale="en-US",
        timezone_id="America/New_York"
    )

    browser_context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    page = browser_context.pages[0] if browser_context.pages else browser_context.new_page()

    page.goto("https://gadgethub-lpst.onrender.com/login")
    
    email_field = page.get_by_label('Email')
    email_field.focus()
    email_field.fill(email)
    
    password_field = page.get_by_label('password')
    password_field.focus()
    password_field.fill(password)
    
    page.locator(".btn.auth-btn").click()
    
    page.get_by_text("Admin", exact=True).click()
    page.get_by_role("link", name="Products").nth(1).click()
    
    page.wait_for_selector("tbody tr")
    product_row = page.locator("tbody tr")
    product_list = product_row.count()
    
    for i in range(product_list):
        page.wait_for_load_state("networkidle")
        
        current_row = page.locator("tbody tr").nth(i)
        cells = current_row.locator("td")
        if cells.count() < 2:
            continue
            
        product_name = cells.nth(1).text_content().strip()
        
        new_page = browser_context.new_page()
        new_page.goto('https://google.com')
        
        try:
            new_page.locator(".QS5gu.sy4vM").nth(1).click(timeout=3000)
        except:
            pass
            
        search_bar = new_page.locator(".gLFyf")
        search_bar.focus()
        search_bar.type(product_name, delay=uniform(70, 200))
        search_bar.press("Enter")
        
        try:
            new_page.get_by_role("link", name="Images").first.click()
        except:
            pass
            
        for _ in range(3):
            new_page.mouse.wheel(0, randint(200, 450))
            new_page.wait_for_load_state("domcontentloaded")
            
        safe_filename = "".join([c for c in product_name if c.isalnum() or c == ' ']).strip()
        file_path = os.path.abspath(os.path.join(IMAGE_DIR, f"{safe_filename}.jpg"))
        
        try:
            first_img = new_page.locator("img[data-atf='5']").first
            img_src = first_img.get_attribute("src")

            if not img_src:
                img_src = first_img.get_attribute("data-src")
            
            if img_src and img_src.startswith("data:image"):
                header, encoded = img_src.split(",", 1)
                with open(file_path, "wb") as f:
                    f.write(base64.b64decode(encoded))
                print(f" Downloaded Base64 image for: {product_name}")
                
            elif img_src and img_src.startswith("http"):
                response = new_page.context.request.get(img_src)
                with open(file_path, "wb") as f:
                    f.write(response.body())
                print(f" Downloaded Web URL image for: {product_name}")
                
            new_page.close()
            
            if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
                print(f" Empty file downloaded for {product_name}, skipping row.")
                continue
                
            current_row = page.locator("tbody tr").nth(i)
            edit_button = current_row.get_by_role("link", name="Edit")
            edit_button.click()
            
            page.wait_for_load_state("networkidle")
            
            file_input = page.get_by_label("Product Thumbnail").first
            file_input.set_input_files(file_path)
            print(f"Uploaded file for {product_name} successfully.")
            
            page.wait_for_timeout(1500) 
            
            page.locator(".btn.btn-primary.btn-submit").click()
            page.wait_for_timeout(2000)
            
            error_locator = page.get_by_text("Unable to update product due to a system error")
            if error_locator.is_visible():
                print(f" System error hit for {product_name}. Returning to list.")
                page.goto("https://gadgethub-lpst.onrender.com/admin/products")
                page.wait_for_load_state("networkidle")
                continue
                
            page.wait_for_load_state("networkidle")

        except Exception as e:
            print(f" Failed processing row {i+1}: {e}")
            try:
                new_page.close()
            except:
                pass
            if "products" not in page.url:
                page.goto("https://onrender.com")
                page.wait_for_load_state("networkidle")
            continue
