# 🚀 Быстрый старт Decentrathon 4.0

## Windows (рекомендуется)

1. **Запустите backend:**
   ```cmd
   run.bat
   ```

2. **Откройте frontend:**
   - Откройте файл `frontend/index.html` в браузере
   - Или используйте Live Server в VS Code

## Linux/macOS

1. **Запустите backend:**
   ```bash
   python run.py
   ```

2. **Откройте frontend:**
   - Откройте файл `frontend/index.html` в браузере

## Docker (продакшен)

```bash
docker-compose up -d
```

## 📍 Адреса

- **Frontend:** `frontend/index.html` (откройте в браузере)
- **Backend API:** http://127.0.0.1:8000
- **API Docs:** http://127.0.0.1:8000/docs
- **Admin:** http://127.0.0.1:8000 (admin@decentrathon.com / admin123)

## 🎯 Тестовые аккаунты

- **Admin:** admin@decentrathon.com / admin123
- **User 1:** john@example.com / password123
- **User 2:** jane@example.com / password123
- **User 3:** alex@example.com / password123

## 🔧 Если что-то не работает

1. Убедитесь, что Python 3.11+ установлен
2. Установите зависимости: `pip install -r backend/requirements.txt`
3. Создайте .env файл: `cp backend/env.example backend/.env`
4. Запустите миграции: `python backend/run_migrations.py`

## 📱 Функциональность

✅ **Регистрация и вход**  
✅ **Создание команд**  
✅ **Подача заявок**  
✅ **Загрузка файлов**  
✅ **Личный кабинет**  
✅ **Админка**  
✅ **API документация**  
✅ **Адаптивный дизайн**  

## 🎉 Готово!

Сайт полностью функционален и готов к использованию!

