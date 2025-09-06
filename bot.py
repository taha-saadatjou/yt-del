#!/usr/bin/env python3
"""
Telegram Video Downloader Bot
Downloads videos from YouTube and Instagram using yt-dlp
"""

import os
import re
import asyncio
import logging
from urllib.parse import urlparse
from pathlib import Path

import yt_dlp
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes
)
from telegram.constants import ParseMode

from config import (
    BOT_TOKEN,
    DOWNLOAD_PATH,
    MAX_FILE_SIZE,
    YT_DLP_OPTIONS,
    SUPPORTED_PLATFORMS,
    WELCOME_MESSAGE,
    HELP_MESSAGE
)

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Ensure downloads directory exists
Path(DOWNLOAD_PATH).mkdir(exist_ok=True)


class VideoDownloaderBot:
    def __init__(self):
        self.downloading_users = set()  # Track users currently downloading
    
    def is_supported_url(self, url: str) -> bool:
        """Check if URL is from supported platforms"""
        try:
            parsed_url = urlparse(url.lower())
            domain = parsed_url.netloc.replace('www.', '')
            
            for platform, domains in SUPPORTED_PLATFORMS.items():
                if any(domain in supported_domain for supported_domain in domains):
                    return True
            return False
        except Exception:
            return False
    
    def extract_urls_from_message(self, text: str) -> list:
        """Extract URLs from message text"""
        url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\(\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        urls = re.findall(url_pattern, text)
        return [url for url in urls if self.is_supported_url(url)]
    
    async def download_video(self, url: str, user_id: int) -> dict:
        """Download video using yt-dlp"""
        try:
            # Create user-specific download options
            ydl_opts = YT_DLP_OPTIONS.copy()
            ydl_opts['outtmpl'] = f'{DOWNLOAD_PATH}%(title)s_{user_id}.%(ext)s'
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Extract info first
                info = ydl.extract_info(url, download=False)
                
                # Check file size estimate
                filesize = info.get('filesize') or info.get('filesize_approx')
                if filesize and filesize > MAX_FILE_SIZE:
                    return {
                        'success': False,
                        'error': f'File too large ({filesize / (1024*1024):.1f}MB). Maximum allowed: {MAX_FILE_SIZE / (1024*1024):.0f}MB'
                    }
                
                # Download the video
                ydl.download([url])
                
                # Find the downloaded file
                title = info.get('title', 'video')
                ext = info.get('ext', 'mp4')
                filename = f"{title}_{user_id}.{ext}"
                filepath = os.path.join(DOWNLOAD_PATH, filename)
                
                # Find actual file (yt-dlp might change filename)
                actual_files = [f for f in os.listdir(DOWNLOAD_PATH) if f.endswith(f'_{user_id}.{ext}')]
                if actual_files:
                    actual_filename = actual_files[0]
                    filepath = os.path.join(DOWNLOAD_PATH, actual_filename)
                
                if os.path.exists(filepath):
                    file_size = os.path.getsize(filepath)
                    if file_size > MAX_FILE_SIZE:
                        os.remove(filepath)
                        return {
                            'success': False,
                            'error': f'Downloaded file too large ({file_size / (1024*1024):.1f}MB). Maximum allowed: {MAX_FILE_SIZE / (1024*1024):.0f}MB'
                        }
                    
                    return {
                        'success': True,
                        'filepath': filepath,
                        'title': info.get('title', 'Video'),
                        'duration': info.get('duration'),
                        'uploader': info.get('uploader')
                    }
                else:
                    return {'success': False, 'error': 'Downloaded file not found'}
                    
        except yt_dlp.DownloadError as e:
            error_msg = str(e)
            if 'Private video' in error_msg:
                return {'success': False, 'error': 'This video is private and cannot be downloaded'}
            elif 'Video unavailable' in error_msg:
                return {'success': False, 'error': 'Video is unavailable or has been removed'}
            elif 'age-restricted' in error_msg.lower():
                return {'success': False, 'error': 'Age-restricted content cannot be downloaded'}
            else:
                return {'success': False, 'error': f'Download failed: {error_msg}'}
        except Exception as e:
            logger.error(f"Download error: {e}")
            return {'success': False, 'error': f'Unexpected error: {str(e)}'}
    
    def cleanup_file(self, filepath: str):
        """Clean up downloaded file"""
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
                logger.info(f"Cleaned up file: {filepath}")
        except Exception as e:
            logger.error(f"Error cleaning up file {filepath}: {e}")


# Initialize bot instance
bot_instance = VideoDownloaderBot()


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    await update.message.reply_text(
        WELCOME_MESSAGE,
        parse_mode=ParseMode.MARKDOWN
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    await update.message.reply_text(
        HELP_MESSAGE,
        parse_mode=ParseMode.MARKDOWN
    )


async def handle_url_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle messages containing video URLs"""
    user_id = update.effective_user.id
    message_text = update.message.text
    
    # Check if user is already downloading
    if user_id in bot_instance.downloading_users:
        await update.message.reply_text(
            "⏳ You already have a download in progress. Please wait for it to complete."
        )
        return
    
    # Extract URLs from message
    urls = bot_instance.extract_urls_from_message(message_text)
    
    if not urls:
        await update.message.reply_text(
            "❌ No supported video URLs found in your message.\n\n"
            "Supported platforms:\n"
            "• YouTube: youtube.com, youtu.be\n"
            "• Instagram: instagram.com, instagr.am\n\n"
            "Send /help for more information."
        )
        return
    
    # Process first URL only
    url = urls[0]
    
    try:
        # Add user to downloading set
        bot_instance.downloading_users.add(user_id)
        
        # Send downloading message
        status_message = await update.message.reply_text(
            "🔄 Downloading video... Please wait."
        )
        
        # Download video
        result = await bot_instance.download_video(url, user_id)
        
        if result['success']:
            # Update status
            await status_message.edit_text("📤 Uploading video...")
            
            # Send video file
            with open(result['filepath'], 'rb') as video_file:
                caption = f"🎥 **{result['title']}**"
                if result.get('uploader'):
                    caption += f"\n👤 {result['uploader']}"
                if result.get('duration'):
                    duration_min = result['duration'] // 60
                    duration_sec = result['duration'] % 60
                    caption += f"\n⏱️ {duration_min}:{duration_sec:02d}"
                
                await update.message.reply_video(
                    video=video_file,
                    caption=caption,
                    parse_mode=ParseMode.MARKDOWN
                )
            
            # Delete status message
            await status_message.delete()
            
            # Clean up file
            bot_instance.cleanup_file(result['filepath'])
            
        else:
            # Send error message
            await status_message.edit_text(
                f"❌ **Download Failed**\n\n{result['error']}"
            )
    
    except Exception as e:
        logger.error(f"Error handling URL message: {e}")
        await update.message.reply_text(
            "❌ An unexpected error occurred while processing your request. Please try again later."
        )
    
    finally:
        # Remove user from downloading set
        bot_instance.downloading_users.discard(user_id)


async def handle_other_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle other text messages"""
    await update.message.reply_text(
        "🤔 I can only download videos from supported platforms.\n\n"
        "Please send me a YouTube or Instagram video URL.\n\n"
        "Send /help for more information."
    )


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors"""
    logger.error(f"Exception while handling an update: {context.error}")
    
    if isinstance(update, Update) and update.effective_message:
        await update.effective_message.reply_text(
            "❌ An error occurred while processing your request. Please try again."
        )


def main():
    """Main function to run the bot"""
    # Check if bot token is set
    if BOT_TOKEN == "your_bot_token_here":
        print("❌ Error: Please set your bot token in config.py")
        print("Get your bot token from @BotFather on Telegram")
        return
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    
    # URL handler - matches messages containing URLs
    url_filter = filters.TEXT & filters.Regex(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\(\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+')
    application.add_handler(MessageHandler(url_filter, handle_url_message))
    
    # Other text messages handler
    application.add_handler(MessageHandler(filters.TEXT & ~url_filter, handle_other_messages))
    
    # Error handler
    application.add_error_handler(error_handler)
    
    # Start bot
    print("🤖 Starting Telegram Video Downloader Bot...")
    print("Press Ctrl+C to stop the bot")
    
    try:
        # Run bot with polling
        application.run_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True
        )
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user")
    except Exception as e:
        logger.error(f"Error running bot: {e}")
        print(f"❌ Error running bot: {e}")


if __name__ == '__main__':
    main()