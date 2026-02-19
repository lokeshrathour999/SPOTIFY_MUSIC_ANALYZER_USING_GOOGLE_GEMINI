# app.py
# Importing required libraries
import os
import spotipy
import pandas as pd
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv, find_dotenv
import google.generativeai as genai
from flask import Flask, render_template, request, redirect, url_for, Response, session
import matplotlib.pyplot as plt
import seaborn as sns
import base64
from io import BytesIO
import re

# Load environment variables
_ = load_dotenv(find_dotenv())

# Spotify API credentials
client_id = os.getenv('SPOTIFY_CLIENT_ID')
client_secret = os.getenv('SPOTIFY_CLIENT_SECRET')
redirect_uri = os.getenv('SPOTIFY_REDIRECT_URI')

# Configure Gemini AI 
genai.configure(api_key=os.getenv('GEMINI_KEY'))

# Spotify authorization scope
scope = 'user-library-read user-read-private playlist-read-private'

# Flask app setup
app = Flask(__name__)
app.secret_key = os.urandom(24)

# Token path
token_path = ".spotify_tokens"

# --- Helper Functions ---
def get_spotify_oauth():
    """Returns the SpotifyOAuth object."""
    return SpotifyOAuth(
        scope=scope,
        client_id=client_id,
        client_secret=client_secret,
        redirect_uri=redirect_uri,
        cache_path=token_path
    )

def get_spotify_client():
    """Returns an authenticated Spotify client."""
    auth_manager = get_spotify_oauth()
    return spotipy.Spotify(auth_manager=auth_manager)

def get_liked_songs():
    """Gets user's liked songs and returns a DataFrame."""
    sp = get_spotify_client()
    try:
        results = sp.current_user_saved_tracks(limit=50)
    except Exception as e:
        print(f"Error getting Spotify data: {e}")
        return None
    return process_track_data(results['items'])

def get_playlist_tracks(playlist_id):
    """Gets tracks from a playlist and returns a DataFrame."""
    sp = get_spotify_client()
    try:
        results = sp.playlist_tracks(playlist_id)
        return process_track_data(results['items'])
    except Exception as e:
        print(f"Error getting playlist data: {e}")
        return None

def process_track_data(items):
    """Process track data from Spotify API into a DataFrame."""
    track_list, artist_list, album_list, release_date_list, duration_list = [], [], [], [], []
    popularity_list, explicit_list, genre_list, artist_popularity_list = [], [], [], []
    album_type_list, track_id_list, artist_id_list, album_id_list = [], [], [], []
    sp = get_spotify_client()
    
    for item in items:
        track = item['track']
        if not track:
            continue
            
        track_list.append(track['name'])
        artist_list.append(track['artists'][0]['name'])
        album_list.append(track['album']['name'])
        release_date_list.append(track['album']['release_date'])
        duration_list.append(track['duration_ms'] / 60000)
        popularity_list.append(track['popularity'])
        explicit_list.append(track['explicit'])
        track_id_list.append(track['id'])
        artist_id_list.append(track['artists'][0]['id'])
        album_id_list.append(track['album']['id'])
        album_type_list.append(track['album']['album_type'])
        
        try:
            artist = sp.artist(track['artists'][0]['id'])
            artist_popularity_list.append(artist['popularity'])
            genre_list.append(artist['genres'])
        except Exception as e:
            artist_popularity_list.append(0)
            genre_list.append([])
            print(f"Error fetching artist data: {e}")
    
    df = pd.DataFrame({
        'track': track_list,
        'artist': artist_list,
        'album': album_list,
        'release_date': release_date_list,
        'duration (min)': duration_list,
        'popularity': popularity_list,
        'explicit': explicit_list,
        'genre': genre_list,
        'artist_popularity': artist_popularity_list,
        'album_type': album_type_list,
        'track_id': track_id_list,
        'artist_id': artist_id_list,
        'album_id': album_id_list
    })
    return df

def extract_playlist_id(playlist_url):
    """Extract playlist ID from Spotify URL."""
    # Handle different URL formats
    pattern = r'https://open\.spotify\.com/playlist/([a-zA-Z0-9]+)'
    match = re.search(pattern, playlist_url)
    if match:
        return match.group(1)
    return playlist_url  # Assume it's already an ID if no URL pattern matched

def get_completion(prompt, model="gemini-1.5-flash"):
    """Get completion from Gemini AI FREE model."""
    try:
        model = genai.GenerativeModel(model)
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        try:
            model = genai.GenerativeModel("gemini-1.0-pro")
            response = model.generate_content(prompt)
            return response.text
        except Exception as fallback_error:
            return f"Error getting AI response: {str(e)}. Fallback also failed: {str(fallback_error)}"

def generate_genre_chart(df):
    """Generate a genre distribution chart and return base64 encoded image."""
    if len(df) == 0 or 'genre' not in df:
        return None
        
    plt.figure(figsize=(10, 6))
    all_genres = [genre for sublist in df['genre'] for genre in sublist]
    if not all_genres:
        return None
        
    genre_series = pd.Series(all_genres)
    top_genres = genre_series.value_counts().head(10)
    if len(top_genres) == 0:
        return None
        
    sns.barplot(x=top_genres.index, y=top_genres.values, palette='viridis')
    plt.title('Top 10 Music Genres', fontsize=16)
    plt.xlabel('Genre', fontsize=12)
    plt.ylabel('Count', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    
    buf = BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    image_data = base64.b64encode(buf.getvalue()).decode('utf-8')
    plt.close()
    return image_data

def get_dashboard_data(df):
    """Extract dashboard metrics from DataFrame."""
    if df is None or len(df) == 0:
        return {
            'total_tracks': 0,
            'unique_artists': 0,
            'unique_genres': 0,
            'avg_popularity': "0/100"
        }
    
    total_tracks = len(df)
    unique_artists = df['artist'].nunique()
    
    # Handle genres
    if 'genre' in df and not df['genre'].explode().empty:
        unique_genres = df['genre'].explode().nunique()
    else:
        unique_genres = 0
        
    avg_popularity = df['popularity'].mean()
    
    return {
        'total_tracks': total_tracks,
        'unique_artists': unique_artists,
        'unique_genres': unique_genres,
        'avg_popularity': f"{avg_popularity:.1f}/100"
    }

# --- Flask Routes ---
@app.route('/')
def home():
    auth_manager = get_spotify_oauth()
    token_info = auth_manager.get_cached_token()
    
    # Check if we have a valid token
    if token_info and not auth_manager.is_token_expired(token_info):
        return render_template('dashboard.html')
    else:
        # If no token, show login page
        auth_url = auth_manager.get_authorize_url()
        return render_template('login.html', auth_url=auth_url)

@app.route('/logout')
def logout():
    """Clear the authentication token."""
    if os.path.exists(token_path):
        os.remove(token_path)
    return redirect(url_for('home'))

@app.route('/callback')
def callback():
    """Handles the redirect from Spotify login."""
    auth_manager = get_spotify_oauth()
    try:
        auth_manager.get_access_token(request.args['code'])
        return redirect(url_for('home'))
    except Exception as e:
        print(f"Error in callback: {e}")
        return redirect(url_for('home'))

@app.route('/analyze_liked')
def analyze_liked():
    """Analyze user's liked songs."""
    # Check if user is authenticated
    auth_manager = get_spotify_oauth()
    token_info = auth_manager.get_cached_token()
    if not token_info or auth_manager.is_token_expired(token_info):
        return redirect(url_for('home'))
    
    # Get Spotify data
    df = get_liked_songs()
    if df is None or len(df) == 0:
        return render_template('error.html', message="No liked songs found or error fetching data.")
    
    # Create dashboard data
    dashboard_data = get_dashboard_data(df)
    
    # Generate genre chart
    image_data = generate_genre_chart(df)
    
    # Generate AI analysis - UPDATED PROMPT FOR DETAILED ANALYSIS
    prompt = f"""
Act as a music analyst expert. Provide a comprehensive analysis of this Spotify dataset with the following sections:

1.  MUSIC TASTE OVERVIEW:
   - Overall genre distribution and dominant styles
   - Era/decade analysis based on release dates
   - Mood and energy level assessment
   - Cultural influences observed

2.  ARTIST DIVERSITY ANALYSIS:
   - Most frequent artists and their genres
   - Artist popularity range analysis
   - Discovery vs mainstream ratio
   - Artist collaboration patterns

3.  TRACK CHARACTERISTICS:
   - Average song duration patterns
   - Popularity score analysis (0-100 scale)
   - Explicit content percentage
   - Album type distribution (album/single/compilation)

4.  PERSONALITY INSIGHTS:
   - What the music preferences suggest about personality traits
   - Listening habits and musical openness
   - Emotional connection with music
   - Potential cultural and social influences

5.  RECOMMENDATIONS & DISCOVERY:
   - 5-7 new artists to explore with similar styles
   - 3-5 genres to experiment with based on current taste
   - Suggested Spotify playlists or radio stations
   - Upcoming concerts or events related to favorite artists

6.  UNIQUE OBSERVATIONS:
   - Any unusual patterns or interesting findings
   - Comparison with general music trends
   - Potential for musical growth and exploration

Be detailed, insightful, and professional. Use data-driven observations. Format with clear section headings and bullet points for readability.

Spotify dataset: {df.to_string()}
"""
    ai_analysis = get_completion(prompt)
    
    # Store data in session for export
    session['current_data'] = df.to_json()
    session['data_type'] = 'liked_songs'
    
    # Render the results page
    return render_template('results.html', title='Your Liked Songs Analysis', 
                          dashboard=dashboard_data, analysis=ai_analysis, image_data=image_data)

@app.route('/analyze_playlist', methods=['GET', 'POST'])
def analyze_playlist():
    """Analyze a Spotify playlist."""
    # Check if user is authenticated
    auth_manager = get_spotify_oauth()
    token_info = auth_manager.get_cached_token()
    if not token_info or auth_manager.is_token_expired(token_info):
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        playlist_url = request.form['playlist_url']
        if not playlist_url:
            return render_template('playlist.html', error="Please enter a playlist URL")
        
        # Extract playlist ID from URL
        playlist_id = extract_playlist_id(playlist_url)
        
        # Get playlist data
        df = get_playlist_tracks(playlist_id)
        if df is None or len(df) == 0:
            return render_template('playlist.html', error="Could not fetch playlist data. Please check the URL.")
        
        # Create dashboard data
        dashboard_data = get_dashboard_data(df)
        
        # Generate genre chart
        image_data = generate_genre_chart(df)
        
        # Generate AI analysis - UPDATED PROMPT FOR DETAILED ANALYSIS
        prompt = f"""
Act as a music analyst expert. Provide a comprehensive analysis of this Spotify playlist with the following sections:

1.  PLAYLIST THEME & VIBE:
   - Overall mood and energy assessment (chill/energetic/emotional)
   - Primary genre composition and style analysis
   - Cohesiveness and flow between tracks
   - Target audience and listening context

2.  CONTENT BREAKDOWN:
   - Artist distribution and most featured artists
   - Era/decade representation and temporal patterns
   - Track duration patterns and consistency
   - Popularity distribution among tracks

3.  UNIQUE CHARACTERISTICS:
   - What makes this playlist distinctive and special
   - Emotional journey and narrative flow
   - Production quality and audio characteristics
   - Cultural and social relevance

4.  COMPARATIVE ANALYSIS:
   - How it compares to similar playlists in the same genre
   - Strengths and potential gaps in the selection
   - Consistency with playlist title/description (if available)
   - Originality vs mainstream trends

5.  ENHANCEMENT RECOMMENDATIONS:
   - 5-7 tracks that would perfectly complement this playlist
   - Suggested sequencing improvements for better flow
   - Alternative similar playlists to explore
   - Potential thematic expansions or variations

6.  CREATOR INSIGHTS:
   - Analysis of playlist curator's taste and expertise
   - Selection criteria and musical knowledge
   - Potential for personal connection with the audience
   - Overall rating and quality assessment

Be detailed, insightful, and professional. Use data-driven observations. Format with clear section headings and bullet points for readability.

Spotify playlist dataset: {df.to_string()}
"""
        ai_analysis = get_completion(prompt)
        
        # Store data in session for export
        session['current_data'] = df.to_json()
        session['data_type'] = 'playlist'
        
        # Render the results page
        return render_template('results.html', title='Playlist Analysis', 
                              dashboard=dashboard_data, analysis=ai_analysis, image_data=image_data)
    
    return render_template('playlist.html')

@app.route('/export')
def export_data():
    """Export data as CSV or JSON."""
    if 'current_data' not in session:
        return "No data to export", 400
        
    format_type = request.args.get('format', 'csv')
    data = pd.read_json(session['current_data'])
    
    if format_type == 'csv':
        csv_data = data.to_csv(index=False)
        filename = f"spotify_{session.get('data_type', 'data')}.csv"
        return Response(
            csv_data,
            mimetype="text/csv",
            headers={"Content-disposition": f"attachment; filename={filename}"}
        )
    elif format_type == 'json':
        json_data = data.to_json(indent=2, orient='records')
        filename = f"spotify_{session.get('data_type', 'data')}.json"
        return Response(
            json_data,
            mimetype="application/json",
            headers={"Content-disposition": f"attachment; filename={filename}"}
        )
    else:
        return "Invalid format", 400

# --- Run the app ---
if __name__ == '__main__':
    app.run(debug=True)