from flask import Flask, request, render_template
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus

app = Flask(__name__)

# ===== Blueprint headers (from lecture) =====
headers = {
    "User-Agent":
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/91.0.4472.124 Safari/537.36",
    "Accept":
        "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}


def safe_get(url):
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.RequestException:
        return ""


# ===== Scraping functions =====
def scrape_berlinstartupjobs(term):
    url = f"https://berlinstartupjobs.com/skill-areas/{quote_plus(term)}/"
    html = safe_get(url)
    if not html:
        return []

    soup = BeautifulSoup(html, "html.parser")
    jobs = []

    for a in soup.select("a"):
        title = a.get_text(strip=True)
        link = a.get("href", "")

        if title and link.startswith("http"):
            jobs.append({
                "source": "berlinstartupjobs",
                "title": title,
                "link": link
            })

    return jobs[:20]


def scrape_web3career(term):
    base_url = "https://web3.career"
    url = f"{base_url}/{quote_plus(term)}-jobs"
    html = safe_get(url)
    if not html:
        return []

    soup = BeautifulSoup(html, "html.parser")
    jobs = []

    for a in soup.select('a[href^="/jobs/"]'):
        title = a.get_text(strip=True)
        link = base_url + a.get("href")

        if title:
            jobs.append({
                "source": "web3.career",
                "title": title,
                "link": link
            })

    return jobs[:20]


# ===== Routes =====
@app.route("/")
def home():
    return render_template("home.html")


@app.route("/search")
def search():
    term = request.args.get("term", "").strip()
    jobs = []

    if term:
        jobs.extend(scrape_berlinstartupjobs(term))
        jobs.extend(scrape_web3career(term))

    return render_template(
        "results.html",
        term=term,
        jobs=jobs,
        total=len(jobs)
    )


if __name__ == "__main__":
    app.run(debug=True)
