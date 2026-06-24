import tkinter as tk
from tkinter import messagebox
import json
import os
import folium
import webbrowser
import tempfile
from geopy.geocoders import Nominatim

USERS_FILE = "users.json"
EVENTS_FILE = "events.json"

def load_data(filename, default):
    if os.path.exists(filename):
        with open(filename, "r", encoding="utf-8") as f:
            return json.load(f)
    return default

def save_data(data, filename):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

class SportApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Спортивные события")
        self.root.geometry("500x650")
        self.root.configure(bg='#2b2b2b')
        
        self.geolocator = Nominatim(user_agent="sport_app")
        self.current_user = None
        self.show_auth()
    
    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()
    
    def show_auth(self):
        self.clear()
        tk.Label(self.root, text="СПОРТИВНЫЕ СОБЫТИЯ", font=("Arial", 18, "bold"), bg='#2b2b2b', fg='white').pack(pady=50)
        tk.Button(self.root, text="Регистрация", command=self.reg_screen, bg='#3c3c3c', fg='white', font=("Arial", 12), width=25, height=2).pack(pady=10)
        tk.Button(self.root, text="Вход", command=self.login_screen, bg='#3c3c3c', fg='white', font=("Arial", 12), width=25, height=2).pack(pady=10)
    
    def reg_screen(self):
        self.clear()
        tk.Label(self.root, text="РЕГИСТРАЦИЯ", font=("Arial", 16, "bold"), bg='#2b2b2b', fg='white').pack(pady=30)
        
        tk.Label(self.root, text="Логин:", bg='#2b2b2b', fg='white', font=("Arial", 12)).pack()
        self.reg_login = tk.Entry(self.root, font=("Arial", 12), bg='#3c3c3c', fg='white', insertbackground='white', width=30)
        self.reg_login.pack(pady=5)
        
        tk.Label(self.root, text="Пароль:", bg='#2b2b2b', fg='white', font=("Arial", 12)).pack()
        self.reg_pass = tk.Entry(self.root, font=("Arial", 12), show="*", bg='#3c3c3c', fg='white', insertbackground='white', width=30)
        self.reg_pass.pack(pady=5)
        
        tk.Button(self.root, text="Зарегистрироваться", command=self.register, bg='#4caf50', fg='white', font=("Arial", 12), width=20).pack(pady=20)
        tk.Button(self.root, text="Назад", command=self.show_auth, bg='#3c3c3c', fg='white', font=("Arial", 12), width=20).pack()
    
    def register(self):
        login = self.reg_login.get().strip()
        pwd = self.reg_pass.get().strip()
        
        if not login or not pwd:
            messagebox.showerror("Ошибка", "Заполните все поля")
            return
        
        users = load_data(USERS_FILE, {})
        if login in users:
            messagebox.showerror("Ошибка", "Логин занят")
            return
        
        users[login] = pwd
        save_data(users, USERS_FILE)
        messagebox.showinfo("Успех", "Регистрация прошла успешно")
        self.show_auth()
    
    def login_screen(self):
        self.clear()
        tk.Label(self.root, text="ВХОД", font=("Arial", 16, "bold"), bg='#2b2b2b', fg='white').pack(pady=30)
        
        tk.Label(self.root, text="Логин:", bg='#2b2b2b', fg='white', font=("Arial", 12)).pack()
        self.login_login = tk.Entry(self.root, font=("Arial", 12), bg='#3c3c3c', fg='white', insertbackground='white', width=30)
        self.login_login.pack(pady=5)
        
        tk.Label(self.root, text="Пароль:", bg='#2b2b2b', fg='white', font=("Arial", 12)).pack()
        self.login_pass = tk.Entry(self.root, font=("Arial", 12), show="*", bg='#3c3c3c', fg='white', insertbackground='white', width=30)
        self.login_pass.pack(pady=5)
        
        tk.Button(self.root, text="Войти", command=self.login, bg='#2196f3', fg='white', font=("Arial", 12), width=20).pack(pady=20)
        tk.Button(self.root, text="Назад", command=self.show_auth, bg='#3c3c3c', fg='white', font=("Arial", 12), width=20).pack()
    
    def login(self):
        login = self.login_login.get().strip()
        pwd = self.login_pass.get().strip()
        
        users = load_data(USERS_FILE, {})
        if users.get(login) == pwd:
            self.current_user = login
            messagebox.showinfo("Успех", f"Добро пожаловать, {login}")
            self.show_main()
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль")
    
    def show_main(self):
        self.clear()
        tk.Label(self.root, text=f"Привет, {self.current_user}", font=("Arial", 14, "bold"), bg='#2b2b2b', fg='white').pack(pady=20)
        
        btns = [
            ("Создать событие", self.create_event),
            ("Список событий", self.list_events),
            ("Записаться", self.join_event),
            ("Карта", self.show_map),
            ("Мои события", self.my_events),
            ("Выйти", self.logout)
        ]
        
        for text, cmd in btns:
            tk.Button(self.root, text=text, command=cmd, bg='#3c3c3c', fg='white', font=("Arial", 12), width=25, height=1).pack(pady=8)
    
    def create_event(self):
        self.clear()
        tk.Label(self.root, text="СОЗДАТЬ СОБЫТИЕ", font=("Arial", 16, "bold"), bg='#2b2b2b', fg='white').pack(pady=20)
        
        frame = tk.Frame(self.root, bg='#2b2b2b')
        frame.pack(pady=10)
        
        tk.Label(frame, text="Вид спорта:", bg='#2b2b2b', fg='white', font=("Arial", 11)).grid(row=0, column=0, pady=8, sticky='e')
        self.sport = tk.Entry(frame, bg='#3c3c3c', fg='white', insertbackground='white', width=30, font=("Arial", 11))
        self.sport.grid(row=0, column=1, pady=8, padx=10)
        
        tk.Label(frame, text="Время:", bg='#2b2b2b', fg='white', font=("Arial", 11)).grid(row=1, column=0, pady=8, sticky='e')
        self.time = tk.Entry(frame, bg='#3c3c3c', fg='white', insertbackground='white', width=30, font=("Arial", 11))
        self.time.grid(row=1, column=1, pady=8, padx=10)
        
        tk.Label(frame, text="Название места:", bg='#2b2b2b', fg='white', font=("Arial", 11)).grid(row=2, column=0, pady=8, sticky='e')
        self.place = tk.Entry(frame, bg='#3c3c3c', fg='white', insertbackground='white', width=30, font=("Arial", 11))
        self.place.grid(row=2, column=1, pady=8, padx=10)
        
        tk.Label(frame, text="Адрес:", bg='#2b2b2b', fg='white', font=("Arial", 11)).grid(row=3, column=0, pady=8, sticky='e')
        self.address = tk.Entry(frame, bg='#3c3c3c', fg='white', insertbackground='white', width=30, font=("Arial", 11))
        self.address.grid(row=3, column=1, pady=8, padx=10)
        
        tk.Label(frame, text="Пример: Москва, Красная площадь, 1", bg='#2b2b2b', fg='gray', font=("Arial", 8)).grid(row=4, column=1, sticky='w')
        
        tk.Label(self.root, text="Событие создастся в любом случае", bg='#2b2b2b', fg='orange', font=("Arial", 9)).pack(pady=5)
        
        tk.Button(self.root, text="Создать событие", command=self.save_event, bg='#4caf50', fg='white', font=("Arial", 12), width=20).pack(pady=10)
        tk.Button(self.root, text="Назад", command=self.show_main, bg='#3c3c3c', fg='white', font=("Arial", 12), width=20).pack()
    
    def save_event(self):
        sport = self.sport.get().strip()
        time = self.time.get().strip()
        place = self.place.get().strip()
        address = self.address.get().strip()
        
        if not sport or not time or not place:
            messagebox.showerror("Ошибка", "Заполните вид спорта, время и название места")
            return
        
        if not address:
            messagebox.showerror("Ошибка", "Введите адрес")
            return
        
        # Пытаемся найти координаты
        lat = 55.751244  # координаты Москвы по умолчанию
        lon = 37.618423
        address_found = False
        
        try:
            location = self.geolocator.geocode(address)
            if location:
                lat = location.latitude
                lon = location.longitude
                address_found = True
        except:
            pass
        
        # Создаем событие
        events = load_data(EVENTS_FILE, [])
        
        event = {
            "id": len(events),
            "sport": sport,
            "time": time,
            "place": place,
            "address": address,
            "lat": lat,
            "lon": lon,
            "creator": self.current_user,
            "participants": [self.current_user]
        }
        
        events.append(event)
        save_data(events, EVENTS_FILE)
        
        # Показываем сообщение
        if address_found:
            messagebox.showinfo("Успех", f"Событие создано!\nМесто найдено на карте")
        else:
            messagebox.showwarning("Внимание", f"Событие создано!\nНо адрес '{address}' не найден на карте.\nСобытие отмечено в центре Москвы.\nВы можете исправить адрес позже.")
        
        self.show_main()
    
    def list_events(self):
        self.clear()
        tk.Label(self.root, text="ВСЕ СОБЫТИЯ", font=("Arial", 16, "bold"), bg='#2b2b2b', fg='white').pack(pady=20)
        
        events = load_data(EVENTS_FILE, [])
        
        if not events:
            tk.Label(self.root, text="Нет событий", bg='#2b2b2b', fg='red', font=("Arial", 12)).pack(pady=30)
        else:
            for e in events:
                frame = tk.Frame(self.root, bg='#3c3c3c', relief="ridge", bd=2)
                frame.pack(fill="x", padx=10, pady=5)
                text = f"{e['id']}. {e['sport']} | {e['time']} | {e['place']}\n   Адрес: {e['address']}\n   Участников: {len(e['participants'])}"
                tk.Label(frame, text=text, bg='#3c3c3c', fg='white', font=("Arial", 10), justify="left").pack(pady=5, padx=10)
        
        tk.Button(self.root, text="Назад", command=self.show_main, bg='#3c3c3c', fg='white', font=("Arial", 12), width=20).pack(pady=20)
    
    def join_event(self):
        self.clear()
        tk.Label(self.root, text="ЗАПИСАТЬСЯ", font=("Arial", 16, "bold"), bg='#2b2b2b', fg='white').pack(pady=20)
        
        events = load_data(EVENTS_FILE, [])
        
        if not events:
            tk.Label(self.root, text="Нет событий", bg='#2b2b2b', fg='red', font=("Arial", 12)).pack(pady=30)
            tk.Button(self.root, text="Назад", command=self.show_main, bg='#3c3c3c', fg='white', font=("Arial", 12), width=20).pack()
            return
        
        tk.Label(self.root, text="Введите ID события:", bg='#2b2b2b', fg='white', font=("Arial", 12)).pack()
        self.join_id = tk.Entry(self.root, bg='#3c3c3c', fg='white', insertbackground='white', font=("Arial", 12), width=10)
        self.join_id.pack(pady=5)
        
        tk.Label(self.root, text="Доступные события:", bg='#2b2b2b', fg='white', font=("Arial", 12)).pack(pady=10)
        
        for e in events:
            tk.Label(self.root, text=f"{e['id']}. {e['sport']} | {e['time']} | {e['place']}", 
                    bg='#2b2b2b', fg='lightblue', font=("Arial", 10)).pack()
        
        tk.Button(self.root, text="Записаться", command=self.do_join, bg='#ff9800', fg='white', font=("Arial", 12), width=20).pack(pady=15)
        tk.Button(self.root, text="Назад", command=self.show_main, bg='#3c3c3c', fg='white', font=("Arial", 12), width=20).pack()
    
    def do_join(self):
        try:
            eid = int(self.join_id.get().strip())
        except:
            messagebox.showerror("Ошибка", "Введите число")
            return
        
        events = load_data(EVENTS_FILE, [])
        
        for e in events:
            if e['id'] == eid:
                if self.current_user in e['participants']:
                    messagebox.showinfo("Инфо", "Вы уже записаны")
                else:
                    e['participants'].append(self.current_user)
                    save_data(events, EVENTS_FILE)
                    messagebox.showinfo("Успех", f"Вы записались на {e['sport']}")
                self.show_main()
                return
        
        messagebox.showerror("Ошибка", "Событие не найдено")
    
    def show_map(self):
        events = load_data(EVENTS_FILE, [])
        
        if not events:
            messagebox.showwarning("Внимание", "Нет событий")
            return
        
        m = folium.Map(location=[55.751244, 37.618423], zoom_start=10)
        
        colors = {
            'баскетбол': 'orange',
            'бег': 'green',
            'йога': 'purple',
            'футбол': 'darkgreen',
            'волейбол': 'red'
        }
        
        for e in events:
            color = colors.get(e['sport'], 'blue')
            popup = f"{e['sport']} | {e['time']} | {e['place']}\n{e['address']}"
            folium.Marker([e['lat'], e['lon']], popup=popup, icon=folium.Icon(color=color)).add_to(m)
        
        temp = tempfile.NamedTemporaryFile(suffix='.html', delete=False)
        m.save(temp.name)
        webbrowser.open(f'file://{temp.name}')
        messagebox.showinfo("Карта", f"Открыто {len(events)} событий")
    
    def my_events(self):
        self.clear()
        tk.Label(self.root, text="МОИ СОБЫТИЯ", font=("Arial", 16, "bold"), bg='#2b2b2b', fg='white').pack(pady=20)
        
        events = load_data(EVENTS_FILE, [])
        my = [e for e in events if self.current_user in e['participants']]
        
        if not my:
            tk.Label(self.root, text="Вы никуда не записаны", bg='#2b2b2b', fg='red', font=("Arial", 12)).pack(pady=30)
        else:
            for e in my:
                frame = tk.Frame(self.root, bg='#3c3c3c', relief="ridge", bd=2)
                frame.pack(fill="x", padx=10, pady=5)
                text = f"{e['sport']} | {e['time']} | {e['place']}\n   Адрес: {e['address']}"
                tk.Label(frame, text=text, bg='#3c3c3c', fg='white', font=("Arial", 10)).pack(pady=5, padx=10)
        
        tk.Button(self.root, text="Назад", command=self.show_main, bg='#3c3c3c', fg='white', font=("Arial", 12), width=20).pack(pady=20)
    
    def logout(self):
        self.current_user = None
        self.show_auth()

root = tk.Tk()
app = SportApp(root)
root.mainloop()