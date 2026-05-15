import requests

url = "http://localhost:5000/load_csv"

with open(r"C:\Users\Mchap\OneDrive\Desktop\data.csv", "rb") as f:
    files = {"file": ("data.csv", f, "text/csv")}
    response = requests.post(url, files=files)
print(response)