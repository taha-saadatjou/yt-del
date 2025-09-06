# Telegram Bot Configuration

# Bot token from @BotFather - Replace with your actual bot token
BOT_TOKEN = "7377489942:AAGC-JAQDfAVtmk0n4MhWDmZcCbg6g6qI1A"

# Download settings
DOWNLOAD_PATH = "./downloads/"
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB limit (Telegram's limit)

# yt-dlp settings
YT_DLP_OPTIONS = {
    'format': 'best[height<=720]/best',  # Medium quality to keep file size reasonable
    'outtmpl': './downloads/%(title)s.%(ext)s',
    'noplaylist': True,  # Download only single video, not entire playlist
    'extractaudio': False,
    'audioformat': 'mp3',
    'embed_subs': False,
    'writesubtitles': False,
    'writeautomaticsub': False,
}

# Supported platforms
SUPPORTED_PLATFORMS = {
    'youtube': ['youtube.com', 'youtu.be', 'm.youtube.com', 'www.youtube.com'],
    'instagram': ['instagram.com', 'instagr.am', 'www.instagram.com']
}

# Bot messages
WELCOME_MESSAGE = """
🎥 **Welcome to Video Downloader Bot!**

I can download videos from:
• YouTube (videos, shorts)
• Instagram (posts, reels, IGTV)

**How to use:**
1. Send me any YouTube or Instagram video URL
2. I'll download and send you the video file

**Commands:**
/start - Show this welcome message
/help - Get help and usage instructions

**Note:** Files larger than 50MB cannot be sent due to Telegram limits.

Just send me a video URL to get started! 🚀
"""

HELP_MESSAGE = """
🆘 **Help & Usage Instructions**

**Supported URLs:**
• YouTube: youtube.com, youtu.be, m.youtube.com
• Instagram: instagram.com, instagr.am

**Examples:**
• https://www.youtube.com/watch?v=VIDEO_ID
• https://youtu.be/VIDEO_ID
• https://www.instagram.com/p/POST_ID/
• https://www.instagram.com/reel/REEL_ID/

**Features:**
✅ Download YouTube videos and shorts
✅ Download Instagram posts and reels
✅ Automatic file cleanup
✅ Progress notifications
✅ Error handling

**Limitations:**
❌ Files larger than 50MB
❌ Private or age-restricted content
❌ Geo-blocked content
❌ Live streams

**Commands:**
/start - Welcome message
/help - This help message

Just send any supported video URL and I'll handle the rest!
"""