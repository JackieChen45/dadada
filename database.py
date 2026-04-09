import os
import sqlite3
import json
from datetime import datetime

class Database:
    def __init__(self, db_name='autoservice.db'):
        instance_path = os.path.join(os.path.dirname(__file__), 'instance')
        os.makedirs(instance_path, exist_ok=True)
        self.db_name = os.path.join(instance_path, db_name)
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Таблица пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT UNIQUE NOT NULL,
                email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица запчастей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS parts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                brand TEXT NOT NULL,
                price INTEGER NOT NULL,
                description TEXT,
                image TEXT,
                in_stock BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица заказов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                order_data TEXT NOT NULL,
                total_price INTEGER NOT NULL,
                status TEXT DEFAULT 'new',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Таблица записей на ТО
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                car_brand TEXT NOT NULL,
                car_model TEXT NOT NULL,
                car_year INTEGER NOT NULL,
                service_type TEXT NOT NULL,
                appointment_date DATE NOT NULL,
                appointment_time TEXT NOT NULL,
                additional_info TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Таблица автомобилей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_cars (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                brand TEXT NOT NULL,
                model TEXT NOT NULL,
                year INTEGER,
                vin TEXT,
                license_plate TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        ''')
        
        # Таблица чата
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                user_name TEXT,
                message TEXT NOT NULL,
                is_support BOOLEAN DEFAULT 0,
                is_read BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def init_parts_data(self):
        """Инициализация тестовых данных запчастей"""
        parts = [
            # Масла и фильтры
            {'name': 'Масло моторное 5W-40', 'category': 'oil', 'brand': 'toyota', 'price': 2500, 
             'description': 'Синтетическое масло 4л', 'image': 'https://avatars.mds.yandex.net/i?id=fdd825d05eb78862c718eab167b693570bcab7c4-5468635-images-thumbs&n=132026-02-27'},
            {'name': 'Масляный фильтр', 'category': 'oil', 'brand': 'toyota', 'price': 500, 
             'description': 'Оригинальный фильтр', 'image': 'https://avatars.mds.yandex.net/get-mpic/12523390/2a0000018dbb03657ebae6bcd47a9be76bf8/orig'},
            {'name': 'Воздушный фильтр', 'category': 'oil', 'brand': 'nissan', 'price': 800, 
             'description': 'Фильтр двигателя', 'image': 'https://avatars.mds.yandex.net/i?id=5d41c72cf5fe599f0d0336e22a674dff_l-10595928-images-thumbs&n=13'},
            
            # Тормозная система
            {'name': 'Тормозные колодки передние', 'category': 'brake', 'brand': 'hyundai', 'price': 3200, 
             'description': 'Комплект на 2 колеса', 'image': 'https://static.baza.farpost.ru/v/1708027114023_bulletin'},
            {'name': 'Тормозные диски', 'category': 'brake', 'brand': 'kia', 'price': 4500, 
             'description': 'Вентилируемые', 'image': 'https://main-cdn.sbermegamarket.ru/big1/hlr-system/926/894/299/361/837/100039492247b0.jpg'},
            {'name': 'Тормозная жидкость DOT-4', 'category': 'brake', 'brand': 'all', 'price': 600, 
             'description': '1 литр', 'image': 'https://goods-photos.static1-sima-land.com/items/7221830/0/1600.jpg?v=1680212870'},
            
            # Двигатель
            {'name': 'Ремень ГРМ', 'category': 'engine', 'brand': 'toyota', 'price': 3800, 
             'description': 'Комплект с роликами', 'image': 'https://avatars.mds.yandex.net/get-mpic/11312687/2a0000018b4e6964a3df77962ab6d51a5d37/orig'},
            {'name': 'Свечи зажигания', 'category': 'engine', 'brand': 'bmw', 'price': 2200, 
             'description': 'Комплект 4 шт', 'image': 'https://basket-18.wbbasket.ru/vol3051/part305135/305135495/images/big/1.webp'},
            {'name': 'Помпа водяная', 'category': 'engine', 'brand': 'renault', 'price': 3500, 
             'description': 'Насос охлаждения', 'image': 'https://avatars.mds.yandex.net/i?id=acff6332c46b08ed697d1f1359073633_l-5326406-images-thumbs&n=13'},
            
            # Подвеска
            {'name': 'Амортизатор передний', 'category': 'suspension', 'brand': 'toyota', 'price': 5500, 
             'description': 'Масляный', 'image': 'https://avatars.mds.yandex.net/get-mpic/12624676/2a000001951610304b95f9387a0bbf56c8c9/orig'},
            {'name': 'Шаровая опора', 'category': 'suspension', 'brand': 'nissan', 'price': 1500, 
             'description': 'Нижняя', 'image': 'https://ir.ozone.ru/s3/multimedia-1-p/7809046621.jpg'},
            {'name': 'Сайлентблок', 'category': 'suspension', 'brand': 'hyundai', 'price': 900, 
             'description': 'Переднего рычага', 'image': 'https://avatars.mds.yandex.net/get-mpic/11482776/2a0000018bf7cf49ed7ee0937f972180ea32/orig'},
            
            # Электрика
            {'name': 'Аккумулятор 60Ah', 'category': 'electrics', 'brand': 'all', 'price': 6500, 
             'description': 'Необслуживаемый', 'image': 'https://samara.akbmag.ru/files/shop_akb/1703/img/hs-60-pram-900h900-10-.jpg.webp'},
            {'name': 'Генератор', 'category': 'electrics', 'brand': 'kia', 'price': 8500, 
             'description': 'Новый', 'image': 'https://avatars.mds.yandex.net/i?id=4149a81c99b78d83b0fbab1d3591dc91_l-2815447-images-thumbs&n=13'},
            {'name': 'Стартер', 'category': 'electrics', 'brand': 'toyota', 'price': 7800, 
             'description': 'Оригинал', 'image': 'https://main-cdn.sbermegamarket.ru/big1/hlr-system/131/624/185/941/210/22/100042743130b0.jpg'},
            
            # Кузовные детали
            {'name': 'Фара левая', 'category': 'bodywork', 'brand': 'toyota', 'price': 12000, 
             'description': 'Светодиодная', 'image': 'https://avatars.mds.yandex.net/get-mpic/15434110/2a000001963ef0f65a3bce5b52b686975d92/orig'},
            {'name': 'Бампер передний', 'category': 'bodywork', 'brand': 'nissan', 'price': 15000, 
             'description': 'В цвет', 'image': 'https://static.baza.farpost.ru/v/1512032175901_bulletin'},
            {'name': 'Зеркало боковое', 'category': 'bodywork', 'brand': 'hyundai', 'price': 4500, 
             'description': 'С подогревом', 'image': 'https://avatars.mds.yandex.net/get-mpic/5236108/img_id7791087839398327281.jpeg/orig'}
        ]
        
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM parts')
        count = cursor.fetchone()[0]
        
        if count == 0:
            for part in parts:
                cursor.execute('''
                    INSERT INTO parts (name, category, brand, price, description, image, in_stock)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (part['name'], part['category'], part['brand'], part['price'], 
                      part['description'], part['image'], 1))
        
        conn.commit()
        conn.close()
    
    def get_all_parts(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM parts ORDER BY id')
        parts = cursor.fetchall()
        conn.close()
        
        return [{
            'id': p[0], 'name': p[1], 'category': p[2], 'brand': p[3],
            'price': p[4], 'description': p[5], 'image': p[6], 'in_stock': bool(p[7])
        } for p in parts]
    
    def get_part_by_id(self, part_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM parts WHERE id = ?', (part_id,))
        p = cursor.fetchone()
        conn.close()
        
        if p:
            return {'id': p[0], 'name': p[1], 'category': p[2], 'brand': p[3],
                    'price': p[4], 'description': p[5], 'image': p[6], 'in_stock': bool(p[7])}
        return None
    
    def get_or_create_user(self, name, phone, email=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE phone = ?', (phone,))
        user = cursor.fetchone()
        
        if user:
            conn.close()
            return {'id': user[0], 'name': user[1], 'phone': user[2], 'email': user[3]}
        else:
            cursor.execute('INSERT INTO users (name, phone, email) VALUES (?, ?, ?)', (name, phone, email))
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            return {'id': user_id, 'name': name, 'phone': phone, 'email': email}
    
    def update_user_profile(self, user_id, name, email):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE users SET name = ?, email = ? WHERE id = ?', (name, email, user_id))
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        return affected > 0
    
    def create_order(self, user_id, items, total_price):
        conn = self.get_connection()
        cursor = conn.cursor()
        order_data = json.dumps(items, ensure_ascii=False)
        cursor.execute('INSERT INTO orders (user_id, order_data, total_price, status) VALUES (?, ?, ?, ?)',
                      (user_id, order_data, total_price, 'new'))
        order_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return order_id
    
    def get_user_orders(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC', (user_id,))
        orders = cursor.fetchall()
        conn.close()
        
        return [{'id': o[0], 'user_id': o[1], 'items': json.loads(o[2]), 
                 'total_price': o[3], 'status': o[4], 'created_at': o[5]} for o in orders]
    
    def create_appointment(self, user_id, data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO appointments (user_id, car_brand, car_model, car_year, service_type, 
                                     appointment_date, appointment_time, additional_info, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, data['carBrand'], data['carModel'], data['carYear'], data['serviceType'],
              data['date'], data['time'], data.get('additionalInfo', ''), 'pending'))
        appointment_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return appointment_id
    
    def get_user_appointments(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM appointments WHERE user_id = ? ORDER BY appointment_date DESC', (user_id,))
        appointments = cursor.fetchall()
        conn.close()
        
        return [{'id': a[0], 'user_id': a[1], 'car_brand': a[2], 'car_model': a[3], 'car_year': a[4],
                 'service_type': a[5], 'appointment_date': a[6], 'appointment_time': a[7],
                 'additional_info': a[8], 'status': a[9], 'created_at': a[10]} for a in appointments]
    
    def cancel_appointment(self, appointment_id, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM appointments WHERE id = ? AND user_id = ? AND status = "pending"',
                      (appointment_id, user_id))
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        return affected > 0
    
    def add_user_car(self, user_id, car_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO user_cars (user_id, brand, model, year, vin, license_plate)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, car_data.get('brand'), car_data.get('model'), car_data.get('year'),
              car_data.get('vin'), car_data.get('license_plate')))
        car_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return car_id
    
    def get_user_cars(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM user_cars WHERE user_id = ? ORDER BY created_at DESC', (user_id,))
        cars = cursor.fetchall()
        conn.close()
        
        return [{'id': c[0], 'user_id': c[1], 'brand': c[2], 'model': c[3], 'year': c[4],
                 'vin': c[5], 'license_plate': c[6], 'created_at': c[7]} for c in cars]
    
    def delete_user_car(self, car_id, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM user_cars WHERE id = ? AND user_id = ?', (car_id, user_id))
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        return affected > 0
    
    def save_chat_message(self, user_id, user_name, message, is_support=False):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO chat_messages (user_id, user_name, message, is_support)
            VALUES (?, ?, ?, ?)
        ''', (user_id, user_name, message, is_support))
        message_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return message_id
    
    def get_chat_history(self, user_id, limit=50):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM chat_messages WHERE user_id = ? ORDER BY created_at ASC LIMIT ?
        ''', (user_id, limit))
        messages = cursor.fetchall()
        conn.close()
        
        return [{'id': m[0], 'user_id': m[1], 'user_name': m[2], 'message': m[3],
                 'is_support': bool(m[4]), 'is_read': bool(m[5]), 'created_at': m[6]} for m in messages]
    
    def get_unread_messages(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT COUNT(*) FROM chat_messages WHERE user_id = ? AND is_support = 1 AND is_read = 0
        ''', (user_id,))
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    def mark_messages_as_read(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE chat_messages SET is_read = 1 WHERE user_id = ? AND is_support = 1
        ''', (user_id,))
        conn.commit()
        conn.close()