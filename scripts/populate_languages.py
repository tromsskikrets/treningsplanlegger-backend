import requests
import multiprocessing

def fetch_cldr_locales():
    url = "https://raw.githubusercontent.com/unicode-org/cldr-json/master/cldr-json/cldr-core/availableLocales.json"
    response = requests.get(url)
    response.raise_for_status()
    return response.json().get("availableLocales", [])

def add_language(locale, api_url):
    new_language = {"name": locale}
    response = requests.post(api_url, json=new_language)
    if response.status_code == 200:
        print(f"Added language: {locale}")
    else:
        print(f"Failed to add language {locale}: {response.status_code}")

def sync_languages():
    # Fetch existing languages from API
    api_url = "http://localhost:3000/api/languages/"
    existing_response = requests.get(api_url)
    existing_languages = existing_response.json() if existing_response.status_code == 200 else []
    
    # Get existing language codes
    existing_codes = {lang["name"] for lang in existing_languages}
    
    # Fetch CLDR locales
    cldr_locales = fetch_cldr_locales()
    cldr_codes = cldr_locales["full"]
    
    # Filter new languages to add
    new_languages = [locale for locale in cldr_codes if locale not in existing_codes]
    
    # Use multiprocessing to add languages in parallel
    with multiprocessing.Pool() as pool:
        pool.starmap(add_language, [(locale, api_url) for locale in new_languages])

if __name__ == "__main__":
    sync_languages()


