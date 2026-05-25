import requests

url = input("URL = ")
response = requests.get(url)

if response.status_code == 200: 
 print("ลิงก์ใช้งานได้")
else:
 print("ลิงก์ใช้งานไม่ได้")