# Django + Websockets - Python Assignment

A Django REST Framework project implementing user authentication, location-based filtering, and real-time chat with WebSockets.

---

## Tasks Implemented

| Task | Description | Endpoint |
|------|-------------|----------|
| 1a | Sign-up form with AJAX (Name, Email, Mobile, Image, Password, Lat/Lng) | `POST /api/accounts/signup/` |
| 1b | OTP email verification | `POST /api/accounts/verify-otp/` |
| 1c | List all registered users | `GET /api/accounts/users/` |
| 2 | Login with JWT token authentication | `POST /api/accounts/login/` |
| 3 | Update user details (authenticated) | `PUT/PATCH /api/accounts/update/` |
| 4 | Filter users within 0-5 km radius | `GET /api/accounts/nearby/` |
| 5 | Real-time chat with WebSockets/Channels | `ws://localhost:8000/ws/chat/<room>/` |

## Tech Stack

- Django 4.2
- Django REST Framework
- SimpleJWT (JWT authentication)
- Django Channels (WebSockets)
- SQLite (development)

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create a superuser (optional)
python manage.py createsuperuser

# Run the server
python manage.py runserver
```

## HTML Pages

| Page | URL |
|------|-----|
| Sign Up Form | `http://localhost:8000/signup/` |
| User List | `http://localhost:8000/users/` |
| Chat Lobby | `http://localhost:8000/chat/` |
| Chat Room | `http://localhost:8000/chat/<room_name>/` |

## API Usage

### Task 1a -- Sign Up

```bash
curl -X POST http://localhost:8000/api/accounts/signup/ \
  -F "name=John Doe" \
  -F "email=john@example.com" \
  -F "mobile=9876543210" \
  -F "password=securepass123" \
  -F "latitude=21.1458" \
  -F "longitude=79.0882" \
  -F "profile_image=@photo.jpg"
```

### Task 1b -- Verify OTP

OTP is printed in the console (EMAIL_BACKEND is set to console for development).

```bash
curl -X POST http://localhost:8000/api/accounts/verify-otp/ \
  -H "Content-Type: application/json" \
  -d '{"email": "john@example.com", "otp": "123456"}'
```

### Task 2 -- Login (JWT)

```bash
curl -X POST http://localhost:8000/api/accounts/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "john@example.com", "password": "securepass123"}'
```

Response:
```json
{
  "message": "Login successful.",
  "access": "eyJ...",
  "refresh": "eyJ..."
}
```

### Task 3 -- Update Profile

```bash
curl -X PATCH http://localhost:8000/api/accounts/update/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "John Updated", "latitude": 21.15, "longitude": 79.09}'
```

### Task 4 -- Nearby Users (0-5 km)

```bash
curl http://localhost:8000/api/accounts/nearby/ \
  -H "Authorization: Bearer <access_token>"
```

Optional radius parameter:
```bash
curl "http://localhost:8000/api/accounts/nearby/?radius=3" \
  -H "Authorization: Bearer <access_token>"
```

### Task 5 -- Real-Time Chat

1. Go to `http://localhost:8000/chat/`
2. Enter a room name and your display name
3. Open the same room in another browser tab to test real-time messaging

## Project Structure

```
techquadra/
├── manage.py
├── requirements.txt
├── techquadra/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── accounts/
│   ├── models.py          # Custom User model with location and OTP
│   ├── serializers.py      # Signup, Login, Update, List serializers
│   ├── views.py            # All API views (Tasks 1-4)
│   ├── urls.py
│   └── admin.py
├── chat/
│   ├── models.py           # Message model
│   ├── consumers.py        # WebSocket consumer
│   ├── routing.py          # WebSocket URL routing
│   ├── views.py
│   └── urls.py
└── templates/
    ├── accounts/
    │   ├── signup.html      # Sign-up form with AJAX
    │   └── user_list.html   # Registered users table
    └── chat/
        ├── lobby.html       # Room entry page
        └── room.html        # Chat room with WebSocket
```
