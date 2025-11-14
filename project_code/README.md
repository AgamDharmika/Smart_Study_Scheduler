# Smart Study Scheduler - Complete Setup Guide

## 🎯 Overview
Smart Study Scheduler is an AI-powered spaced repetition learning application that helps optimize your study schedule using machine learning predictions.

## ✨ Features
- **AI-Powered Scheduling**: Neural network predicts optimal revision timing
- **Spaced Repetition**: Implements proven learning techniques
- **Smart Notifications**: Browser push notifications for study reminders
- **Progress Tracking**: Monitor learning performance and retention
- **Modern UI**: Responsive design with Tailwind CSS
- **RESTful API**: Well-structured backend with proper error handling

## 🛠️ Prerequisites
1. **Python 3.8+** (tested with Python 3.13)
2. **MySQL Server** (local installation)
3. **Modern web browser** (Chrome, Firefox, Edge)

## 📋 Installation Steps

### 1. MySQL Database Setup

**Option A: Using existing MySQL installation**
```sql
-- Connect to MySQL as root
mysql -u root -p

-- Create database
CREATE DATABASE smart_scheduler CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Create user (optional, for security)
CREATE USER 'smartstudy'@'localhost' IDENTIFIED BY 'your_secure_password';
GRANT ALL PRIVILEGES ON smart_scheduler.* TO 'smartstudy'@'localhost';
FLUSH PRIVILEGES;
```

**Option B: Using MySQL root user**
- Ensure MySQL server is running
- Note your root password
- The application will auto-create the database

### 2. Configure Application

1. **Copy environment file:**
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` file:**
   ```env
   # MySQL Configuration
   MYSQL_HOST=localhost
   MYSQL_USER=root
   MYSQL_PASSWORD=your_mysql_password
   MYSQL_DB=smart_scheduler

   # Flask Configuration
   SECRET_KEY=your-secret-key-change-this
   DEBUG=True

   # VAPID Keys (optional for push notifications)
   VAPID_PUBLIC_KEY=
   VAPID_PRIVATE_KEY=
   ```

### 3. Install Python Dependencies
```bash
# Navigate to project directory
cd SMART_STUDY_SCHEDULER

# Install dependencies
pip install Flask==2.2.5 Flask-SQLAlchemy==3.0.5 Flask-Cors==4.0.1 Flask-APScheduler==1.13.1 python-dotenv==1.0.0 pywebpush==1.13.0 cryptography==40.0.2 mysql-connector-python==8.1.0 torch numpy scikit-learn
```

### 4. Train ML Model (Optional)
```bash
# Train the machine learning model
python backend/model/train_model.py
```

### 5. Start Application
```bash
# Start the Flask server
python backend/app.py
```

The application will be available at: **http://127.0.0.1:5000**

## 🚀 Usage Guide

### First Time Setup
1. **Open http://127.0.0.1:5000**
2. **Enter your name** (email optional)
3. **Click "Create Account"**
4. **Enable notifications** (optional but recommended)
5. **Go to Dashboard** to start adding topics

### Adding Study Topics
1. Navigate to the Dashboard
2. Fill in topic details:
   - **Name**: What you're studying (e.g., "Python Functions")
   - **Description**: Brief explanation (optional)
   - **Difficulty**: 1 (easy) to 5 (very hard)
3. Click "Create Topic"

### Daily Study Routine
1. **Check "Today's Revisions"** section
2. **Study the topic** as planned
3. **Enter study time** (in hours)
4. **Rate your understanding** (0-1 scale)
5. **Mark as done** - AI will schedule next revision

### Understanding the AI
- **High retention scores** → longer intervals between reviews
- **High difficulty** → more frequent reviews
- **Poor performance** → shorter review intervals
- **System learns** from your study patterns over time

## 🔧 API Endpoints

### Users
- `POST /api/create_user` - Create new user
- `GET /api/users/{id}` - Get user details
- `POST /api/users/{id}/subscribe` - Subscribe to push notifications

### Topics
- `POST /api/topics` - Create new topic
- `GET /api/users/{id}/topics` - Get all user topics
- `GET /api/users/{id}/topics/today` - Get today's revisions
- `POST /api/topics/{id}/revise` - Mark topic as revised
- `DELETE /api/topics/{id}` - Delete topic

### Analytics
- `POST /api/predict_revision` - Get AI revision prediction
- `GET /api/study_stats/{user_id}` - Get study statistics
- `GET /api/health` - API health check

## 📊 Database Schema

### Users Table
- `id`, `name`, `email`, `created_at`, `push_subscription`, `is_active`

### Topics Table
- `id`, `user_id`, `name`, `description`, `difficulty`, `study_hours`, `total_study_time`, `retention_score`, `last_studied`, `next_revision`, `revision_count`, `is_completed`, `created_at`, `updated_at`

### Study Sessions Table
- `id`, `topic_id`, `user_id`, `study_time`, `performance_score`, `notes`, `session_date`

### Notifications Table
- `id`, `user_id`, `topic_id`, `title`, `message`, `scheduled_time`, `sent_at`, `is_sent`, `created_at`

## 🔔 Push Notifications Setup (Optional)

1. **Generate VAPID keys** at https://vapidkeys.com/
2. **Add to `.env` file:**
   ```env
   VAPID_PUBLIC_KEY=your_public_key
   VAPID_PRIVATE_KEY=your_private_key
   ```
3. **Restart application**
4. **Enable notifications** in browser when prompted

## 🧠 Machine Learning Model

### Features Used
- Study time per session
- Topic difficulty (1-5)
- Current retention score (0-1)
- Days since last study

### Model Architecture
- **Neural Network**: 4-input → 16-hidden → 8-hidden → 1-output
- **Activation**: ReLU + Sigmoid
- **Training**: 1000 samples with early stopping
- **Output**: Revision urgency probability (0-1)

### Spaced Repetition Logic
- **Score > 0.8**: Review today
- **Score > 0.6**: Review in 2-3 days
- **Score > 0.4**: Review in 1 week
- **Score ≤ 0.4**: Review in 2+ weeks

## 🐛 Troubleshooting

### Database Connection Issues
```
Error: Access denied for user 'root'@'localhost'
```
**Solutions:**
1. Check MySQL is running: `sudo systemctl status mysql`
2. Verify credentials in `.env` file
3. Reset MySQL root password if needed
4. Check MySQL port (default 3306)

### Application Won't Start
```
ImportError: No module named 'flask'
```
**Solution:** Install dependencies:
```bash
pip install -r backend/requirements.txt
```

### Push Notifications Not Working
1. **Check HTTPS**: Notifications require HTTPS (except localhost)
2. **Browser support**: Ensure modern browser
3. **Permissions**: Check notification permissions in browser settings
4. **Service Worker**: Check browser dev tools → Application → Service Workers

### ML Model Predictions Seem Off
1. **Retrain model**: `python backend/model/train_model.py`
2. **Check data quality**: Ensure honest performance ratings
3. **More data**: Model improves with more study sessions

## 🔄 Updates and Maintenance

### Update Dependencies
```bash
pip install --upgrade -r backend/requirements.txt
```

### Backup Database
```bash
mysqldump -u root -p smart_scheduler > backup.sql
```

### Restore Database
```bash
mysql -u root -p smart_scheduler < backup.sql
```

## 🚀 Production Deployment

### Security Enhancements
1. **Change default passwords**
2. **Use environment variables** for secrets
3. **Enable HTTPS** for push notifications
4. **Use production WSGI server** (Gunicorn)
5. **Set up firewall rules**

### Performance Optimization
1. **Use connection pooling** for database
2. **Enable caching** for static files
3. **Optimize database indexes**
4. **Monitor resource usage**

## 📞 Support

### Common Issues Resolution
- **Database connectivity**: Check MySQL service status
- **Missing dependencies**: Run `pip install -r requirements.txt`
- **Permission errors**: Ensure proper file permissions
- **Port conflicts**: Change port in `app.py` if needed

### Getting Help
1. **Check logs** in terminal output
2. **Use browser dev tools** for frontend issues
3. **Verify database** structure matches schema
4. **Test API endpoints** individually

---

## 🎉 You're Ready to Go!

Your Smart Study Scheduler is now fully configured and ready to help optimize your learning journey. The AI will learn from your study patterns and provide increasingly accurate revision recommendations over time.

**Happy Studying! 🧠📚**