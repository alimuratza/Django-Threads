# Threads - A Social Media Platform

<p align="center">
  <img src="docs/screenshots/logo.png" alt="Threads Logo" width="200"/>
</p>

A full-featured social media application inspired by Threads/Twitter, built with Django. Features include threaded conversations, user authentication with 2FA, real-time notifications, hashtags, user profiles, and a complete REST API.

## 🚀 Features

### Core Features
- **Threads & Replies**: Create, edit, and delete threads with media attachments
- **User Authentication**: Secure login/registration with email verification
- **Two-Factor Authentication (2FA)**: Enhanced security with email-based 2FA codes
- **User Profiles**: Customizable profiles with avatars and bios
- **Follow System**: Follow/unfollow users to curate your feed
- **Likes & Reposts**: Engage with content through likes and reposts
- **Notifications**: Real-time notifications for likes, follows, replies, and mentions
- **Hashtags**: Discover content through hashtag search and trending topics
- **Search**: Find users, threads, and hashtags
- **Explore Page**: Discover trending content and suggested users

### Advanced Features
- **Account Switching**: Switch between multiple accounts seamlessly
- **Dark Mode**: Toggle between light and dark themes
- **Media Upload**: Support for images and videos in threads
- **REST API**: Full API access with Django REST Framework
- **Responsive Design**: Mobile-friendly interface

## 📸 Screenshots

### Home Feed
![Home Feed](docs/screenshots/home.png)

### User Profile
![Profile](docs/screenshots/profile.png)

### Thread Detail
![Thread](docs/screenshots/thread.png)

### Explore Page
![Explore](docs/screenshots/explore.png)

## �️ Tech Stack

- **Backend**: Django 6.0.1
- **Database**: SQLite (development) / PostgreSQL (production)
- **API**: Django REST Framework 3.16
- **Authentication**: django-allauth
- **Static Files**: WhiteNoise
- **Image Processing**: Pillow

## 📦 Installation

### Prerequisites
- Python 3.11+
- pip
- Virtual environment (recommended)

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/django-threads-app.git
   cd django-threads-app
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r thread/requirements.txt
   ```

4. **Navigate to project directory**
   ```bash
   cd thread
   ```

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create a superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Collect static files**
   ```bash
   python manage.py collectstatic
   ```

8. **Run the development server**
   ```bash
   python manage.py runserver
   ```

9. **Open your browser**
   Navigate to `http://127.0.0.1:8000`

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the `thread` directory:

```env
DEBUG=True
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///db.sqlite3
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

### Email Configuration

For development, emails are printed to the console. For production, configure your email backend in `settings.py`:

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
```

## 📚 API Documentation

The REST API is available at `/api/`. Key endpoints include:

### Threads
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/threads/` | List all threads |
| POST | `/api/threads/` | Create a new thread |
| GET | `/api/threads/{id}/` | Get thread details |
| PUT | `/api/threads/{id}/` | Update a thread |
| DELETE | `/api/threads/{id}/` | Delete a thread |
| POST | `/api/threads/{id}/like/` | Like/unlike a thread |
| POST | `/api/threads/{id}/repost/` | Repost/unrepost a thread |
| GET | `/api/threads/feed/` | Get personalized feed |
| GET | `/api/threads/trending/` | Get trending threads |

### Users
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/users/` | List all users |
| GET | `/api/users/{username}/` | Get user profile |
| GET | `/api/users/{username}/threads/` | Get user's threads |
| POST | `/api/users/{username}/follow/` | Follow a user |
| POST | `/api/users/{username}/unfollow/` | Unfollow a user |
| GET | `/api/users/{username}/followers/` | Get user's followers |
| GET | `/api/users/{username}/following/` | Get user's following |

### Notifications
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/notifications/` | List notifications |
| POST | `/api/notifications/{id}/mark_read/` | Mark as read |
| POST | `/api/notifications/mark_all_read/` | Mark all as read |
| GET | `/api/notifications/unread_count/` | Get unread count |

### Hashtags
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/hashtags/` | List all hashtags |
| GET | `/api/hashtags/{tag}/` | Get hashtag details |
| GET | `/api/hashtags/{tag}/threads/` | Get threads by hashtag |
| GET | `/api/hashtags/trending/` | Get trending hashtags |
| POST | `/api/hashtags/{tag}/follow/` | Follow a hashtag |
| POST | `/api/hashtags/{tag}/unfollow/` | Unfollow a hashtag |

### Authentication

The API uses session authentication. Log in via the web interface or use:
- `/api-auth/login/` - API login page
- `/api-auth/logout/` - API logout

## 🧪 Running Tests

```bash
cd thread
python manage.py test Threads.tests
```

For verbose output:
```bash
python manage.py test Threads.tests --verbosity=2
```

## 📁 Project Structure

```
django-threads-app/
├── thread/
│   ├── manage.py
│   ├── db.sqlite3
│   ├── requirements.txt
│   ├── thread/           # Project settings
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── Threads/          # Main app
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── forms.py
│   │   ├── signals.py
│   │   ├── urls.py
│   │   ├── views/        # Modular views
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── threads.py
│   │   │   ├── auth.py
│   │   │   ├── profile.py
│   │   │   ├── social.py
│   │   │   ├── replies.py
│   │   │   └── pages.py
│   │   ├── api/          # REST API
│   │   │   ├── __init__.py
│   │   │   ├── views.py
│   │   │   └── urls.py
│   │   └── tests/        # Unit tests
│   │       └── __init__.py
│   ├── templates/        # HTML templates
│   ├── static/           # CSS, JS, images
│   └── media/            # User uploads
├── README.md
├── requirements.txt
└── Procfile              # Heroku deployment
```

## 🚀 Deployment

### Heroku

1. Create a Heroku app
2. Add PostgreSQL addon
3. Set environment variables
4. Deploy:

```bash
heroku login
heroku create your-app-name
heroku addons:create heroku-postgresql:mini
git push heroku main
heroku run python thread/manage.py migrate
heroku run python thread/manage.py createsuperuser
```

### Docker (Coming Soon)

Docker support is planned for future releases.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Your Name**
- GitHub: [@yourusername](https://github.com/yourusername)

## 🙏 Acknowledgments

- Django community for the amazing framework
- Django REST Framework for powerful API tools
- All contributors and supporters

---

<p align="center">
  Made with ❤️ using Django
</p>
