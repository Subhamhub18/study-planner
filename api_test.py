import requests

url = "https://openlibrary.org/search.json"

params = {
    "q": "Python programming",
    "limit": 5
}

response = requests.get(url, params=params)

print("Status:", response.status_code)

data = response.json()

for book in data.get("docs", []):

    title = book.get(
        "title",
        "Unknown title"
    )

    author = ", ".join(
        book.get("author_name", ["Unknown author"])
    )

    print(
        f"{title} - {author}"
    )