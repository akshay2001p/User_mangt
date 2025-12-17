# User Management Flask Application - Render Deployment Guide

## 🚀 Deploying to Render

### Prerequisites
- GitHub account
- Render account (sign up at https://render.com)
- Project pushed to GitHub repository

---

## 📋 Deployment Steps

### 1. **Prepare Your GitHub Repository**

```bash
# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit
git commit -m "Prepare for Render deployment"

# Add remote repository
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# Push to GitHub
git push -u origin main
```

### 2. **Configure Render**

1. Go to https://render.com and sign in
2. Click **"New +"** → **"Web Service"**
3. Connect your GitHub repository
4. Configure the service:

   **Basic Settings:**
   - **Name**: `user-management-flask` (or your preferred name)
   - **Region**: Choose closest to your users (e.g., Oregon, Frankfurt)
   - **Branch**: `main`
   - **Runtime**: `Python 3`

   **Build & Deploy:**
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`

   **Plan:**
   - Select **"Free"** tier (or paid for better performance)

### 3. **Set Environment Variables**

In Render dashboard, go to **Environment** tab and add these variables:

| Key | Value | Notes |
|-----|-------|-------|
| `FLASK_ENV` | `production` | Production mode |
| `SECRET_KEY` | (Generate strong key) | Use Render's "Generate" button |
| `DB_PATH` | `/opt/render/project/src/users.db` | Database location |
| `DEFAULT_ADMIN_EMAIL` | `admin@example.com` | Change to your email |
| `DEFAULT_ADMIN_FIRSTNAME` | `Admin` | Admin first name |
| `DEFAULT_ADMIN_LASTNAME` | `User` | Admin last name |
| `DEFAULT_ADMIN_PASSWORD` | (Strong password) | **Keep this secret!** |
| `DEFAULT_ADMIN_PHONE` | `0000000000` | Admin phone |
| `PBKDF2_ITERATIONS` | `100000` | Hash iterations |
| `SALT_LENGTH` | `32` | Salt length |
| `MIN_PASSWORD_LENGTH` | `8` | Min password chars |
| `MIN_NAME_LENGTH` | `2` | Min name chars |
| `MAX_NAME_LENGTH` | `50` | Max name chars |

**Important:** Generate a strong `SECRET_KEY` using:
```python
import secrets
print(secrets.token_hex(32))
```

### 4. **Deploy**

1. Click **"Create Web Service"**
2. Render will automatically:
   - Clone your repository
   - Install dependencies from `requirements.txt`
   - Start your app with Gunicorn
3. Wait for build to complete (~2-3 minutes)
4. Your app will be live at: `https://your-app-name.onrender.com`

---

## 🔧 Configuration Files Explained

### `render.yaml` (Blueprint for Infrastructure as Code)
```yaml
services:
  - type: web
    name: user-management-flask
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn app:app
```

**Purpose:** Automates deployment configuration

### `requirements.txt` (Updated)
```
Flask==3.1.0
python-dotenv==1.0.1
gunicorn==21.2.0  # Added for production server
```

**Gunicorn:** Production-grade WSGI server (replaces Flask development server)

---

## ⚠️ Important Notes

### **Database Persistence**
- SQLite database on Render's free tier is **ephemeral** (resets on restart)
- For production, consider upgrading to:
  - **Render Persistent Disk** (paid feature)
  - **PostgreSQL** database (Render provides free tier)

### **Free Tier Limitations**
- App "spins down" after 15 minutes of inactivity
- First request after spin-down takes ~30 seconds
- 750 hours/month free
- No custom domain on free tier

### **Security Best Practices**
1. ✅ Use strong, unique `SECRET_KEY`
2. ✅ Use strong `DEFAULT_ADMIN_PASSWORD`
3. ✅ Never commit `.env` file to Git
4. ✅ Keep environment variables secret
5. ✅ Change default admin password after first login

---

## 🔄 Updating Your Deployment

```bash
# Make changes to your code
git add .
git commit -m "Update feature"
git push

# Render automatically detects push and redeploys
```

**Auto-deploy:** Render automatically redeploys on every push to `main` branch

---

## 📊 Monitoring & Logs

1. **View Logs:**
   - Render Dashboard → Your Service → "Logs" tab
   - Real-time application logs

2. **Check Status:**
   - Dashboard shows service status (Live/Building/Failed)

3. **Metrics:**
   - CPU usage, memory, request count (on paid plans)

---

## 🐛 Troubleshooting

### Build Fails
```bash
# Check logs in Render dashboard
# Common issues:
- Missing dependency in requirements.txt
- Python version mismatch
- Syntax errors
```

### App Crashes
```bash
# Check logs for error messages
# Common issues:
- Missing environment variables
- Database connection issues
- Import errors
```

### Database Not Persisting
```bash
# Solution 1: Use Render Persistent Disk (paid)
# Solution 2: Migrate to PostgreSQL:
# - Add PostgreSQL service in Render
# - Update database.py to use PostgreSQL
# - Add psycopg2-binary to requirements.txt
```

---

## 🚀 Upgrade to PostgreSQL (Recommended for Production)

### Step 1: Add PostgreSQL Service
1. Render Dashboard → "New +" → "PostgreSQL"
2. Name: `user-management-db`
3. Region: Same as web service
4. Plan: Free or paid

### Step 2: Get Connection String
- Copy "Internal Database URL" from PostgreSQL dashboard

### Step 3: Update Environment Variable
- Add `DATABASE_URL` with the connection string

### Step 4: Update Code (if needed)
- Modify `database.py` to support PostgreSQL
- Install: `pip install psycopg2-binary`

---

## 📱 Access Your Application

Once deployed, your app will be available at:
```
https://your-app-name.onrender.com
```

**Default Login:**
- Email: Value of `DEFAULT_ADMIN_EMAIL`
- Password: Value of `DEFAULT_ADMIN_PASSWORD`

**⚠️ Change the default admin password immediately after first login!**

---

## 🎉 Success Checklist

- [ ] Code pushed to GitHub
- [ ] Render service created
- [ ] All environment variables set
- [ ] Build completed successfully
- [ ] App accessible at Render URL
- [ ] Admin login works
- [ ] Database initializes with admin user
- [ ] User registration works
- [ ] Admin can approve users
- [ ] Changed default admin password

---

## 📚 Additional Resources

- **Render Docs:** https://render.com/docs
- **Flask Deployment:** https://flask.palletsprojects.com/en/latest/deploying/
- **Gunicorn Docs:** https://docs.gunicorn.org/

---

## 💡 Tips for Production

1. **Use PostgreSQL** for persistent data
2. **Enable HTTPS** (Render provides free SSL)
3. **Set up custom domain** (on paid plans)
4. **Monitor logs** regularly
5. **Set up email notifications** for build failures
6. **Use environment-specific configs** (already implemented in `config.py`)
7. **Regular backups** if using persistent disk

---

**Good luck with your deployment! 🚀**
