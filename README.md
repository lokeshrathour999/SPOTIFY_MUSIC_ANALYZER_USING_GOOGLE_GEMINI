# 🎵 Spotify Music Analyzer

A Flask web application that analyzes your Spotify listening habits using the **Spotify Web API** and provides **AI-powered insights** through **Google's Gemini AI**.

---

## 🌟 Features
- **User Authentication:** Secure OAuth 2.0 login with Spotify  
- **Liked Songs Analysis:** Analyze your Spotify liked songs library  
- **Playlist Analysis:** Analyze any Spotify playlist by URL  
- **AI-Powered Insights:** Get personalized music analysis using Gemini AI  
- **Data Visualization:** Interactive charts showing your top genres  
- **Data Export:** Download your music data as CSV or JSON  
- **Responsive Design:** Works beautifully on desktop and mobile devices  

---

## 🛠️ Technologies Used
- **Python 3** – Backend programming language  
- **Flask** – Web framework  
- **Spotify Web API** – Music data access  
- **Google Gemini AI** – AI-powered analysis  
- **Pandas** – Data manipulation and analysis  
- **Matplotlib / Seaborn** – Data visualization  
- **HTML5 / CSS3** – Frontend presentation  
- **OAuth 2.0** – Secure authentication  

---

## 📦 Installation

### **1. Clone the repository**
```bash
git clone <your-repo-url>
cd spotify-music-analyzer
```

---

### **2. Create a virtual environment**
```bash
python -m venv venv
```

**Windows:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

---

### **3. Install dependencies**
```bash
pip install -r requirements.txt
```

---

### **4. Set up environment variables**

Create a `.env` file in the root folder and add this:
```
SPOTIFY_CLIENT_ID=your_spotify_client_id
SPOTIFY_CLIENT_SECRET=your_spotify_client_secret
SPOTIFY_REDIRECT_URI=http://localhost:5000/callback
GEMINI_KEY=your_gemini_ai_api_key
FLASK_SECRET=your_random_secret_key
```

---

### **5. Run the app**
```bash
python app.py
```

Open your browser and navigate to:  
```
http://localhost:5000
```

---

## 🎯 Usage
1. **Connect with Spotify** by clicking the "Connect with Spotify" button.  
2. Analyze:
   - Your liked songs, OR  
   - Any Spotify playlist by pasting its URL.  
3. View:
   - AI-powered personalized music insights.  
   - Charts showing your top genres.  
4. Export your data:
   - Download as **CSV** or **JSON**.

---

## 📁 Project Structure
```
spotify-music-analyzer/
│
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── .gitignore             # Ignored files (env, venv, etc.)
├── .env                    # Environment variables (not pushed to GitHub)
│
├── static/
│   └── styles.css          # CSS stylesheets
│
└── templates/
    ├── index.html          # Home page
    ├── dashboard.html      # Dashboard
    ├── results.html        # Analysis results
    ├── playlist.html       # Playlist input page
    └── error.html          # Error page
```

---
## Project Visualization

## Project Screenshots

### AI Insight
![AI Insight](assets/aiinsight.png)

### Dashboard
![Dashboard](assets/dashboard.png)

### Login Page
![Login Page](assets/login_page.png)

### Page
![Page](assets/page.png)

## 🙏 Acknowledgments
- [Spotify Web API](https://developer.spotify.com/) for providing music data access  
- [Google Gemini AI](https://ai.google.dev/) for AI-powered insights  
- [Flask](https://flask.palletsprojects.com/) community for excellent documentation  
- [Matplotlib](https://matplotlib.org/) and [Seaborn](https://seaborn.pydata.org/) for data visualization  

---

## ⚠️ Disclaimer
This application is for **educational and personal use only**.  
It does **not store any user data permanently** and only accesses Spotify data with explicit user permission.  
Some features may require a **Spotify Premium account**.

