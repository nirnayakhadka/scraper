
from playwright.sync_api import sync_playwright
import json

def scrape_entertainment_news(page):
    """
    Function to scrape entertainment news from ekantipur.com.
    Takes a Playwright page object, navigates to the entertainment section,
    extracts relevant news articles, and returns the data.
    """
    page.goto("https://ekantipur.com/entertainment")
    page.wait_for_selector(".category-inner-wrapper")
    page.evaluate("window.scrollTo(0, 800)")  # trigger lazy load
    page.wait_for_timeout(1000)

    # Get the first 5 .category-inner-wrapper elements
    wrappers = page.query_selector_all(".category-inner-wrapper")[:5]
    
    news_list = []
    for wrapper in wrappers:
        # Extract title
        title_element = wrapper.query_selector("h2 a")
        title = title_element.inner_text() if title_element else None
        
        # Extract image_url — fallback to data-src for lazy loaded images
        img_element = wrapper.query_selector(".category-image img")
        image_url = (img_element.get_attribute("src") or img_element.get_attribute("data-src")) if img_element else None
        
        # Extract author (null if not found)
        author_element = wrapper.query_selector(".author-name p a")
        author = author_element.inner_text() if author_element else None
        
        # Category is always मनोरञ्जन for this section
        category = "मनोरञ्जन"
        
        news_list.append({
            "title": title,
            "image_url": image_url,
            "author": author,
            "category": category
        })
    
    return news_list


def scrape_cartoon_of_the_day(page):
    """
    Function to scrape the cartoon of the day from ekantipur.com.
    Takes a Playwright page object, navigates to the homepage,
    scrolls and waits for the carousel, extracts the active cartoon data,
    and returns a dictionary with title, image_url, and author.
    """
    page.goto("https://ekantipur.com")
    
    # Scroll down to trigger the lazy-loaded Swiper carousel
    page.evaluate("window.scrollTo(0, 1500)")
    page.wait_for_timeout(1500)
    
    # Find the active (today's) slide
    slide = page.query_selector(".cartoon-slider .swiper-slide-active")
    if not slide:
        return None
    
    img = slide.query_selector("img")
    if not img:
        return None
    
    # Get image URL — fallback to data-src for lazy loaded images
    image_url = img.get_attribute("src") or img.get_attribute("data-src")
    
    # Title comes from the alt attribute
    title = img.get_attribute("alt")
    
    # Extract author — alt text is like "...अविनको कार्टुन" so split on "को कार्टुन"
    author = None
    if title:
        parts = title.split("को कार्टुन")
        if parts:
            author_part = parts[0].strip()
            if author_part:
                author = author_part.split()[-1]
    
    return {
        "title": title,
        "image_url": image_url,
        "author": author
    }


def main():
    """
    Main function to run the scraper.
    Launches Playwright browser, scrapes data, and saves to output.json.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        # Run both scrapers
        entertainment_news = scrape_entertainment_news(page)
        cartoon_of_the_day = scrape_cartoon_of_the_day(page)
        
        # Close browser BEFORE writing file
        browser.close()

    # Build final output — this runs AFTER the with block safely closes
    data = {
        "entertainment_news": entertainment_news,
        "cartoon_of_the_day": cartoon_of_the_day
    }

    # Save to output.json — ensure_ascii=False keeps Nepali text readable
    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print("Done! output.json saved.")


if __name__ == "__main__":
    main()