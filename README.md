# Книжковий магазин

Django додаток інтернет-магазину книг. Docker + PostgreSQL.

## Що вміє

- Каталог книг з категоріями та пагінацією
- Кошик (session-based, без додаткових табличок)
- Оформлення замовлення з оплатою через Stripe
- Логін/реєстрація/профіль користувача
- Адмінка з фільтрами, пошуком, inline для OrderItem
- Debug toolbar + логування часу запитів

## Запуск

```bash
docker-compose up -d
```

Відкрий http://localhost:8000/

**Адмінка:** http://localhost:8000/admin/ (admin / admin123)

**Тестові дані:**
```bash
docker-compose exec web python manage.py create_sample_data
```

## Структура

```
apps/
  books/      — моделі Book, Category, CBV, ORM запити
  accounts/   — CustomUser, авторизація, middleware
  orders/     — Order, OrderItem, кошик, Stripe, email
```

## Stripe

Для тесту потрібні ключі від https://dashboard.stripe.com/test/apikeys. Без них checkout все одно працює — замовлення одразу позначається як оплачене.

Додай ключі в `.env`:
```
STRIPE_PUBLIC_KEY=pk_test_...
STRIPE_SECRET_KEY=sk_test_...
```

## Дімі на заметку

- `select_related` в `books/views.py` — без нього буде N+1 запит на кожну книгу
- `@transaction.atomic` в `orders/services.py` — якщо при створенні замовлення щось впаде, відкатиться все
- Кошик через сесію а не через БД — дивись `Cart` клас в `orders/services.py`
- `get_or_create` в `create_sample_data.py` — скільки не запускай, дублікатів не буде
- Вебхук від Stripe треба перевіряти по підпису, інакше хто завгодно може надіслати "оплачено"
