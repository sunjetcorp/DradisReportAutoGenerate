import requests
import urllib3
from urllib3.exceptions import InsecureRequestWarning

# Suppress only the InsecureRequestWarning
urllib3.disable_warnings(category=InsecureRequestWarning)
dradis_pat= "dradis_pat_diVZxq_2-VrwCs703n4dqsxSaV5_9otGIn-4C_P"
session = requests.Session()
session.verify = False # Disable SSL verification for all session requests


url = "https://10.1.99.51/pro/api/projects/35"
auth_header = "Token token=" + '"' + dradis_pat + '"' 

print(auth_header)

headers = {
    "Content-Type": "application/json",
    "Authorization": auth_header
}

response = session.get(url, headers=headers)


data=response.json()

# Iterate through the JSON data
for key, value in data.items():
    print(f"{key}: {value}")

