# Music Discovery API

A scalable Django backend service that provides music recommendations using the Spotify Web API. The service manages user profiles, fetches personalized song recommendations, implements caching for performance, and supports asynchronous background processing.

## Features

- ✅ RESTful API endpoints for user management and music recommendations
- ✅ Spotify Web API integration for fetching song recommendations
- ✅ Redis caching layer for improved performance
- ✅ Celery async task processing for background operations
- ✅ PostgreSQL database for data persistence
- ✅ Analytics and reporting module
- ✅ Docker containerization with docker-compose
- ✅ Rate limiting for API endpoints
- ✅ Nginx reverse proxy
- ✅ Comprehensive API documentation

## Tech Stack

- **Backend**: Python 3.11, Django 4.2, Django REST Framework
- **Database**: PostgreSQL 15
- **Cache/Broker**: Redis 7
- **Task Queue**: Celery
- **Web Server**: Nginx, Gunicorn
- **Containerization**: Docker, Docker Compose
- **Testing**: Pytest

## Prerequisites

- Docker and Docker Compose installed
- Spotify Developer Account (for API credentials)
- Make (optional, for using Makefile commands)

## Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd music-discovery-api
```

### 2. Setup Environment Variables

Copy the example environment file and configure it:

```bash
cp .env.example .env
```

Edit `.env` and add your Spotify API credentials:

```env
SPOTIFY_CLIENT_ID=your-spotify-client-id
SPOTIFY_CLIENT_SECRET=your-spotify-client-secret
```

**How to get Spotify credentials:**
1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Log in with your Spotify account
3. Click "Create App"
4. Fill in the app details and save
5. Copy the Client ID and Client Secret

### 3. Build and Start Services

Using Make (recommended):
```bash
make setup
```

Or manually with docker-compose:
```bash
docker-compose build
docker-compose up -d
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```

### 4. Access the Application

- **API Base URL**: http://localhost:8000
- **Nginx Proxy**: http://localhost:80
- **Django Admin**: http://localhost:8000/admin

## API Endpoints

### Users

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/users/` | Create or update user profile |
| GET | `/users/{user_id}/` | Retrieve user profile and preferences |
| PUT | `/users/{user_id}/` | Update user profile |

### Recommendations

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/recommendations/{user_id}/` | Get cached recommendations |
| POST | `/recommendations/{user_id}/refresh/` | Trigger async recommendation refresh |

### Activity

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/activity/` | Record user interaction (play/like/skip) |

### Analytics

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/analytics/summary/` | Overall usage and engagement stats |
| GET | `/analytics/trends/` | Trending genres and artists |
| GET | `/analytics/user/{user_id}/` | User-specific engagement summary |

## API Usage Examples

### Create a User

```bash
curl -X POST http://localhost:8000/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securepass123",
    "first_name": "John",
    "last_name": "Doe",
    "profile": {
      "favorite_genres": ["pop", "rock", "electronic"],
      "favorite_artists": ["Coldplay", "Imagine Dragons"],
      "moods": ["happy", "energetic"]
    }
  }'
```

### Get Recommendations

```bash
curl http://localhost:8000/recommendations/1/
```

### Refresh Recommendations (Async)

```bash
curl -X POST http://localhost:8000/recommendations/1/refresh/
```

### Record Activity

```bash
curl -X POST http://localhost:8000/activity/ \
  -H "Content-Type: application/json" \
  -d '{
    "user": 1,
    "track_id": "spotify_track_id",
    "track_name": "Song Name",
    "artist_name": "Artist Name",
    "activity_type": "play"
  }'
```

### Get Analytics

```bash
# Overall summary
curl http://localhost:8000/analytics/summary/

# Trending content
curl http://localhost:8000/analytics/trends/

# User engagement
curl http://localhost:8000/analytics/user/1/
```

## Postman Collection

Import the Postman collection for easy API testing:
```
Music_Discovery_API.postman_collection.json
```

## Makefile Commands

```bash
make help              # Show all available commands
make build             # Build Docker containers
make up                # Start all services
make down              # Stop all services
make restart           # Restart services
make logs              # View all logs
make logs-web          # View web service logs
make logs-celery       # View Celery worker logs
make shell             # Open Django shell
make migrate           # Run database migrations
make makemigrations    # Create new migrations
make createsuperuser   # Create Django superuser
make test              # Run tests
make clean             # Remove containers and volumes
make setup             # Initial setup (build + start + configure)
```

## Architecture

### Database Schema

**User & UserProfile**
- Stores user information and music preferences
- One-to-one relationship between User and UserProfile

**Recommendation**
- Stores fetched Spotify recommendations per user
- Includes track metadata and Spotify URLs

**UserActivity**
- Tracks user interactions (play, like, skip)
- Used for analytics and personalization

**SpotifyCache**
- Caches Spotify API responses
- Reduces API calls and improves performance

### Asynchronous Tasks

**Celery Tasks:**
- `fetch_user_recommendations`: Fetches Spotify recommendations for a user
- `refresh_all_user_recommendations`: Periodic task to refresh all users' recommendations (runs every 6 hours)

### Caching Strategy

- Redis caching for recommendations (6-hour TTL)
- Cache-first approach for GET requests
- Automatic cache invalidation on refresh

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Django secret key | - |
| `DEBUG` | Debug mode | `True` |
| `ALLOWED_HOSTS` | Allowed hosts | `localhost,127.0.0.1` |
| `DB_NAME` | Database name | `music_discovery_db` |
| `DB_USER` | Database user | `postgres` |
| `DB_PASSWORD` | Database password | `postgres` |
| `DB_HOST` | Database host | `db` |
| `REDIS_HOST` | Redis host | `redis` |
| `SPOTIFY_CLIENT_ID` | Spotify API client ID | - |
| `SPOTIFY_CLIENT_SECRET` | Spotify API client secret | - |

### Rate Limiting

- Default: 60 requests per minute per IP
- Configurable via `RATE_LIMIT_PER_MINUTE` environment variable

## Testing

Run tests using pytest:

```bash
# Using Make
make test

# Using docker-compose
docker-compose exec web pytest

# Run specific test file
docker-compose exec web pytest users/tests.py -v
```

## Development

### Project Structure

```
music-discovery-api/
├── music_discovery/          # Django project settings
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── wsgi.py
├── users/                    # User management app
│   ├── models.py
│   ├── views.py
│   ├── serializers.py
│   └── urls.py
├── recommendations/          # Recommendations app
│   ├── models.py
│   ├── views.py
│   ├── tasks.py             # Celery tasks
│   ├── spotify_client.py    # Spotify API client
│   └── urls.py
├── activity/                 # User activity tracking app
│   ├── models.py
│   ├── views.py
│   └── urls.py
├── analytics/                # Analytics and reporting app
│   ├── views.py
│   └── urls.py
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── Makefile
└── README.md
```

### Adding New Dependencies

1. Add package to `requirements.txt`
2. Rebuild containers: `make build`
3. Restart services: `make restart`

## Troubleshooting

### Services not starting

Check service logs:
```bash
make logs
```

### Database connection errors

Ensure PostgreSQL is healthy:
```bash
docker-compose ps
```

Reset database:
```bash
make clean
make setup
```

### Celery tasks not running

Check Celery worker logs:
```bash
make logs-celery
```

Restart Celery:
```bash
docker-compose restart celery
```

### Redis connection issues

Check Redis:
```bash
docker-compose exec redis redis-cli ping
```

## Assumptions and Limitations

### Assumptions
- Users provide valid Spotify API credentials
- Genre seeds from user preferences match Spotify's available genres
- Artist names can be resolved to Spotify artist IDs
- Network connectivity to Spotify API is available

### Limitations
- Spotify API rate limits apply (see Spotify documentation)
- Free Spotify API tier has usage restrictions
- Recommendations are based on available Spotify catalog
- Cache TTL is fixed at 6 hours (configurable in code)
- No authentication/authorization implemented (add JWT/OAuth for production)

## Future Enhancements

- [ ] User authentication with JWT
- [ ] WebSocket support for real-time updates
- [ ] Advanced recommendation algorithms using ML
- [ ] Playlist creation and management
- [ ] Social features (following, sharing)
- [ ] Audio preview playback
- [ ] Mobile app integration
- [ ] Comprehensive unit and integration tests
- [ ] CI/CD pipeline
- [ ] Monitoring and logging (Prometheus, Grafana)

## License

This project is created for educational purposes as part of a coding challenge.

## Support

For issues and questions, please open an issue in the repository or contact the development team.
