# Telegram Video Downloader Bot

A simple Python Telegram bot that downloads videos from YouTube and Instagram using yt-dlp.

## Features

- 🎥 Download YouTube videos and shorts
- 📱 Download Instagram posts, reels, and IGTV
- 🚀 Easy to use - just send a video URL
- 🔄 Automatic file cleanup
- 📊 Progress notifications
- ⚡ Error handling for various scenarios
- 🛡️ File size limits (50MB max)

## Setup Instructions

### 1. Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### 2. Get Telegram Bot Token

1. Open Telegram and search for `@BotFather`
2. Start a chat and send `/newbot`
3. Follow the instructions to create your bot
4. Copy the bot token (it looks like `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)
5. Paste your bot token in ./config.py file instead of `YOUR_BOT_TOKEN`

### 3. Installation

1. Clone or download this repository
2. Navigate to the project directory:
   ```bash
   cd yt-del
   ```

3. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure the bot:
   - Open `config.py`
   - Replace `"your_bot_token_here"` with your actual bot token

### 4. Run the Bot

```bash
python bot.py
```

You should see:
```
🤖 Starting Telegram Video Downloader Bot...
Press Ctrl+C to stop the bot
```

## Usage

### Bot Commands

- `/start` - Welcome message with instructions
- `/help` - Usage help and supported platforms

### Downloading Videos

1. Start your bot on Telegram
2. Send `/start` to see the welcome message
3. Send any supported video URL:
   - YouTube: `https://www.youtube.com/watch?v=VIDEO_ID`
   - YouTube Shorts: `https://youtu.be/VIDEO_ID`
   - Instagram: `https://www.instagram.com/p/POST_ID/`
   - Instagram Reels: `https://www.instagram.com/reel/REEL_ID/`

4. The bot will:
   - Show "🔄 Downloading video... Please wait."
   - Download the video
   - Show "📤 Uploading video..."
   - Send you the video file
   - Clean up temporary files automatically

## Supported Platforms

### YouTube
- Regular videos
- YouTube Shorts
- Public videos only
- First video from playlists

### Instagram
- Video posts
- Reels
- IGTV videos
- Public content only

## Configuration

You can modify settings in `config.py`:

```python
# Maximum file size (Telegram limit)
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

# Video quality settings
YT_DLP_OPTIONS = {
    'format': 'best[height<=720]/best',  # 720p max for smaller files
    # ... other options
}
```

## Error Handling

The bot handles various error scenarios:

- ❌ **Invalid URLs** - Shows supported platforms
- ❌ **Private videos** - "This video is private"
- ❌ **Age-restricted content** - "Age-restricted content cannot be downloaded"
- ❌ **Large files** - "File too large (size). Maximum allowed: 50MB"
- ❌ **Unavailable videos** - "Video is unavailable or has been removed"
- ❌ **Network issues** - "Download failed" with error details

## File Structure

```
yt-del/
├── bot.py              # Main bot code
├── config.py           # Configuration settings
├── requirements.txt    # Python dependencies
├── downloads/          # Temporary download folder
└── README.md          # This file
```

## Troubleshooting

### Common Issues

1. **"Please set your bot token in config.py"**
   - Solution: Add your bot token from @BotFather to `config.py`

2. **Bot doesn't respond**
   - Check if the bot is running (`python bot.py`)
   - Verify the bot token is correct
   - Make sure you've started the bot with `/start`

3. **"Download failed" errors**
   - Video might be private or age-restricted
   - Check your internet connection
   - Try a different video URL

4. **"File too large" errors**
   - Telegram has a 50MB file size limit
   - Try downloading shorter videos
   - The bot automatically limits quality to 720p to reduce file size

5. **Module import errors**
   - Run: `pip install -r requirements.txt`
   - Make sure you're using Python 3.8+

### Logs

The bot logs important events to the console. Look for:
- Download attempts
- Error messages
- File cleanup operations

## Security Notes

- Keep your bot token secure and never share it
- The bot only downloads public content
- Files are automatically deleted after sending
- No user data is stored permanently

## Limitations

- Maximum file size: 50MB (Telegram limit)
- No support for private or age-restricted content
- No support for live streams
- One download per user at a time
- No playlist support (downloads first video only)

## Dependencies

- `python-telegram-bot` - Telegram Bot API wrapper
- `yt-dlp` - Video downloader (youtube-dl fork)
- `requests` - HTTP library

## License

This project is for educational purposes. Make sure to comply with the terms of service of the platforms you're downloading from.

## Support

If you encounter issues:
1. Check the troubleshooting section above
2. Review the console logs for error messages
3. Ensure all dependencies are installed correctly
4. Verify your bot token is correct

---

**Note**: This bot is designed for personal use. Be respectful of content creators and platform terms of service when downloading videos.
