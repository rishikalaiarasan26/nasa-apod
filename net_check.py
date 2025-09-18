import requests
print("github:", requests.get("https://api.github.com", timeout=10).status_code)
print("nasa:", requests.get("https://api.nasa.gov", timeout=10).status_code)
