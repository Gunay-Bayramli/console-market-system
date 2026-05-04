import json
import os
import time
from datetime import datetime

# Fayl adları
USERS_FILE = 'users.json'
PRODUCTS_FILE = 'products.json'

# Faylları və ilkin məlumatları yaradan funksiya
def initialize_system():
    if not os.path.exists(USERS_FILE):
        default_users = [
            {
                "username": "admin",
                "password": "1234",
                "balance": 100.0
            }
        ]
        f = open(USERS_FILE, 'w')
        json.dump(default_users, f, indent=4)
        f.close()

    if not os.path.exists(PRODUCTS_FILE):
        default_products = {
            "Geyimlər": [
                {"id": 1, "name": "T-Shirt", "price": 12.50},
                {"id": 2, "name": "Hoodie", "price": 45.00},
                {"id": 3, "name": "Jeans", "price": 60.00}
            ],
            "Elektronika": [
                {"id": 1, "name": "Qulaqlıq", "price": 35.00},
                {"id": 2, "name": "Powerbank", "price": 25.00}
            ]
        }
        f = open(PRODUCTS_FILE, 'w')
        json.dump(default_products, f, indent=4)
        f.close()

# Log yazmaq üçün sadə funksiya
def write_log(user, action):
    file_name = "history_" + user + ".log"
    now = datetime.now()
    dt_string = now.strftime("%d/%m/%Y %H:%M:%S")
    f = open(file_name, "a", encoding="utf-8")
    f.write("[" + dt_string + "] " + action + "\n")
    f.close()

# Giriş paneli
def login_user():
    # İstifadəçiləri fayldan oxu
    f = open(USERS_FILE, 'r')
    users = json.load(f)
    f.close()

    cehd = 0
    while cehd < 3:
        print("\n--- Sisteme Giris ---")
        u_name = input("Istifadeci adi: ")
        u_pass = input("Sifre: ")

        found_user = None
        for u in users:
            if u["username"] == u_name and u["password"] == u_pass:
                found_user = u
                break
        
        if found_user:
            print("Giris ugurludur!")
            write_log(u_name, "LOGIN_SUCCESS")
            return found_user
        else:
            cehd += 1
            print("Melumatlar sehvdir! Cehd: " + str(cehd))
            write_log(u_name if u_name else "unknown", "LOGIN_FAIL")
            
            if cehd == 3:
                print("3 defe sehv daxil etdiniz. 10 saniye gozleyin...")
                for i in range(10, 0, -1):
                    print("Gozleyin: " + str(i) + " san")
                    time.sleep(1)
                cehd = 0 # Limiti sifirla ki yeniden 3 cehd versin

def categories_menu(user):
    f = open(PRODUCTS_FILE, 'r')
    all_products = json.load(f)
    f.close()

    categories = list(all_products.keys())
    
    print("\n--- Kateqoriyalar ---")
    for i in range(len(categories)):
        print(str(i+1) + ". " + categories[i])
    
    secim = int(input("Kateqoriya nomresi secin: "))
    selected_cat_name = categories[secim-1]
    
    print("\n--- " + selected_cat_name + " ---")
    category_items = all_products[selected_cat_name]
    for p in category_items:
        print("ID: " + str(p["id"]) + " | " + p["name"] + " - " + str(p["price"]) + " AZN")
    
    p_id = int(input("Mehsul ID-si daxil edin: "))
    
    # Mehsulu tapmaq
    target_prod = None
    for p in category_items:
        if p["id"] == p_id:
            target_prod = p
            break
            
    if target_prod:
        say = int(input("Nece eded? "))
        if say <= 0:
            print("Miqdar duzgun deyil.")
            return

        print("Seciminiz: " + target_prod["name"] + " | Cemi: " + str(target_prod["price"] * say) + " AZN")
        emeliyyat = input("[B] Sebete elave et | [F] Favoritlere elave et | [X] Geri: ").upper()
        
        if emeliyyat == "B":
            basket_file = "basket_" + user["username"] + ".json"
            basket = []
            if os.path.exists(basket_file):
                f = open(basket_file, 'r')
                basket = json.load(f)
                f.close()
            
            new_item = {
                "category": selected_cat_name,
                "product": target_prod["name"],
                "price": target_prod["price"],
                "qty": say,
                "total": target_prod["price"] * say
            }
            basket.append(new_item)
            
            f = open(basket_file, 'w')
            json.dump(basket, f, indent=4)
            f.close()
            print("Sebete elave olundu.")
            write_log(user["username"], "BASKET_ADD: " + target_prod["name"])

def basket_menu(user):
    basket_file = "basket_" + user["username"] + ".json"
    if not os.path.exists(basket_file):
        print("Sebetiniz bosdur.")
        return

    f = open(basket_file, 'r')
    basket = json.load(f)
    f.close()

    total_amount = 0
    print("\n--- Sebetiniz ---")
    for i in range(len(basket)):
        item = basket[i]
        print(str(i) + ". " + item["product"] + " x " + str(item["qty"]) + " = " + str(item["total"]) + " AZN")
        total_amount += item["total"]
    
    print("Umumi mebleg: " + str(total_amount) + " AZN")
    
    islem = input("Emeliyyat (checkout / clear / back): ")
    
    if islem == "checkout":
        if user["balance"] >= total_amount:
            user["balance"] -= total_amount
            
            # Balansi esas faylda da yenile
            f = open(USERS_FILE, 'r')
            all_users = json.load(f)
            f.close()
            
            for u in all_users:
                if u["username"] == user["username"]:
                    u["balance"] = user["balance"]
            
            f = open(USERS_FILE, 'w')
            json.dump(all_users, f, indent=4)
            f.close()

            # Sebeti temizle
            os.remove(basket_file)
            print("Alis ugurla tamamlandi!")
            write_log(user["username"], "CHECKOUT_SUCCESS: " + str(total_amount))
        else:
            print("Balansinizda kifayet qeder vesait yoxdur!")
            write_log(user["username"], "CHECKOUT_FAIL: Insufficient balance")

def change_pass(user):
    old = input("Kohne sifreni yazin: ")
    if old == user["password"]:
        new = input("Yeni sifre (min 4 herf): ")
        if len(new) >= 4:
            f = open(USERS_FILE, 'r')
            all_users = json.load(f)
            f.close()
            
            for u in all_users:
                if u["username"] == user["username"]:
                    u["password"] = new
            
            f = open(USERS_FILE, 'w')
            json.dump(all_users, f, indent=4)
            f.close()
            user["password"] = new
            print("Sifre deyisdi.")
            write_log(user["username"], "PASSWORD_CHANGED")
        else:
            print("Sifre cox qisadir.")
    else:
        print("Sifre duzgun deyil.")

# Esas proqram dongusu
initialize_system()
current_user = login_user()

if current_user:
    while True:
        print("\n--- Esas Menyu ---")
        print("Istifadeci: " + current_user["username"] + " | Balans: " + str(current_user["balance"]) + " AZN")
        print("1. Kateqoriyalar")
        print("2. Sebetim")
        print("3. Sifre deyis")
        print("0. Cixis")
        
        secim = input("Seciminiz: ")
        
        if secim == "1":
            categories_menu(current_user)
        elif secim == "2":
            basket_menu(current_user)
        elif secim == "3":
            change_pass(current_user)
        elif secim == "0":
            print("Sistemden cixilir...")
            break
