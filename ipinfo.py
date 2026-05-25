import os
import sys
import time
import itertools
import threading
import requests
from colorama import Fore, Back, Style, init

init(autoreset=True)

BANNER = """
 ___               _       _ ___   
(  _ \            ( )     (_)  _ \\ 
| (_) )_   _   ___| |/ )  | | |_) )
|  _ (( ) ( )/ ___)   (   | |  __/ 
| (_) ) (_) | (___| |\ \  | | |    
(____/ \___/ \____)_) (_) (_)_)    
"""

def print_rainbow_banner():
    """โปรแกรมเช็ค ข้อมูลผ่าน IP อินเทอร์เน็ต"""
    colors = [Fore.RED, Fore.LIGHTRED_EX, Fore.YELLOW, Fore.GREEN, Fore.LIGHTGREEN_EX, 
              Fore.CYAN, Fore.LIGHTCYAN_EX, Fore.BLUE, Fore.MAGENTA, Fore.LIGHTMAGENTA_EX]
    
    color_cycle = itertools.cycle(colors)
    lines = BANNER.strip('\n').split('\n')
    
    print("\n")
    for line in lines:
        current_color = next(color_cycle)
        print(f"   {current_color}{Style.BRIGHT}{line}")
    print(f"\n   {Fore.LIGHTBLACK_EX}{'='*50}\n")

def cyber_loading(stop_event):
    """BUCK SHOP Sci-Fi BUCK SHOP"""
    chars = itertools.cycle(['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏'])
    bar_length = 20
    position = 0
    direction = 1
    
    while not stop_event.is_set():
        bar = [' '] * bar_length
        bar[position] = '■'
        if 0 <= position - direction < bar_length:
            bar[position - direction] = '▰'
            
        bar_str = "".join(bar)
        sys.stdout.write(f"\r   {Fore.CYAN}{next(chars)} {Fore.YELLOW}Fetching Encrypted Data... [{Fore.MAGENTA}{bar_str}{Fore.YELLOW}] ")
        sys.stdout.flush()
        
        position += direction
        if position >= bar_length or position < 0:
            direction *= -1
            position += direction * 2
            
        time.sleep(0.08)
    sys.stdout.write("\r" + " " * 80 + "\r")

def display_info(label, value, color):
    """BUCK SHOP"""
    clean_value = value if value else "N/A"
    print(f"   {Fore.LIGHTBLACK_EX}│  {Fore.WHITE}{label:<18} {Fore.LIGHTBLACK_EX}➔  {color}{Style.BRIGHT}{clean_value}")

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print_rainbow_banner()
    
    print(f"   {Fore.GREEN}[+] {Fore.WHITE}กรุณากรอก IP Address ที่ต้องการตรวจสอบ")
    ip_address = input(f"   {Fore.GREEN}➔ {Fore.CYAN}{Style.BRIGHT}IP Target: {Fore.WHITE}").strip()
    print()
    
    stop_loading = threading.Event()
    loader_thread = threading.Thread(target=cyber_loading, args=(stop_loading,))
    loader_thread.start()
    
    try:
        url = f"https://free.freeipapi.com/api/json/{ip_address}"
        response = requests.get(url, timeout=10)
        data = response.json()
        time.sleep(1.5) 
    except Exception as e:
        stop_loading.set()
        loader_thread.join()
        print(f"   {Fore.RED}[!] เกิดข้อผิดพลาดในการเชื่อมต่อ: {e}")
        return
    
    stop_loading.set()
    loader_thread.join()
    
    print(f"   {Fore.GREEN}┌───────────────────────────────────────────┐")
    print(f"   {Fore.GREEN}│  {Fore.LIGHTWHITE_EX}{Back.GREEN}{Style.BRIGHT} IP GEOLOCATION SUCCESS {Style.RESET_ALL}{Fore.GREEN}                 │")
    print(f"   {Fore.GREEN}├───────────────────────────────────────────┤")
    
    display_info("IP Target", data.get("ipAddress"), Fore.LIGHTCYAN_EX)
    display_info("IP Version", f"IPv{data.get('ipVersion')}", Fore.LIGHTBLUE_EX)
    display_info("Country", f"{data.get('countryName')} ({data.get('countryCode')})", Fore.LIGHTGREEN_EX)
    display_info("Region/State", data.get("regionName"), Fore.YELLOW)
    display_info("City", data.get("cityName"), Fore.LIGHTYELLOW_EX)
    display_info("Zip Code", data.get("zipCode"), Fore.MAGENTA)
    display_info("Latitude", str(data.get("latitude")), Fore.LIGHTRED_EX)
    display_info("Longitude", str(data.get("longitude")), Fore.LIGHTRED_EX)
    
    timezones = data.get("timeZones", [])
    tz_value = timezones[0] if timezones else "N/A"
    display_info("Time Zone", tz_value, Fore.CYAN)
    
    print(f"   {Fore.GREEN}└───────────────────────────────────────────┘\n")
    print(f"   {Fore.LIGHTBLACK_EX}ขอบคุณที่ใช้งานระบบ BuckIP Checker 2026\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n   {Fore.RED}[!] ยกเลิกการทำงานโดยผู้ใช้")
        sys.exit()