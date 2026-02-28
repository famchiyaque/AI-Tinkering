"""
ElevenLabs Audio Integration for OpenClaw Project Management
Generates audio responses using text-to-speech
Can be called from Discord bot or CLI

Usage:
    python elevenlabs_audio.py "Your text here"
    
Or import as module:
    from elevenlabs_audio import generate_audio

Environment variables required:
    ELEVENLABS_API_KEY - ElevenLabs API key
    ELEVENLABS_VOICE_ID - Voice ID to use
    DATABASE_URL - PostgreSQL connection string (optional, for logging)
"""

import os
import sys
from typing import Optional
import psycopg2
from psycopg2.extras import RealDictCursor
from elevenlabs import generate, set_api_key, voices
from dotenv import load_dotenv

# Load environment variables
load_dotenv(os.path.expanduser('~/.openclaw/.env'))

# Configuration
ELEVENLABS_API_KEY = os.getenv('ELEVENLABS_API_KEY')
ELEVENLABS_VOICE_ID = os.getenv('ELEVENLABS_VOICE_ID')
DATABASE_URL = os.getenv('DATABASE_URL')

if not ELEVENLABS_API_KEY:
    print("⚠️  Warning: ELEVENLABS_API_KEY not set - audio features disabled")
    AUDIO_ENABLED = False
else:
    set_api_key(ELEVENLABS_API_KEY)
    AUDIO_ENABLED = True


class AudioGenerator:
    """Generate audio from text using ElevenLabs"""
    
    def __init__(self):
        self.voice_id = ELEVENLABS_VOICE_ID
        if not self.voice_id:
            # Use default voice if not specified
            self.voice_id = "21m00Tcm4TlvDq8ikWAM"  # Rachel voice
            print(f"ℹ️  Using default voice ID: {self.voice_id}")
    
    def get_available_voices(self):
        """Get list of available voices"""
        if not AUDIO_ENABLED:
            return []
        
        try:
            voice_list = voices()
            return [(v.voice_id, v.name) for v in voice_list]
        except Exception as e:
            print(f"❌ Error fetching voices: {e}")
            return []
    
    def generate_audio(self, text: str, output_file: Optional[str] = None) -> Optional[bytes]:
        """
        Generate audio from text
        
        Args:
            text: Text to convert to speech
            output_file: Optional file path to save audio (MP3)
        
        Returns:
            Audio bytes if successful, None otherwise
        """
        if not AUDIO_ENABLED:
            print("❌ Audio generation is disabled (API key not set)")
            return None
        
        try:
            print(f"🎤 Generating audio ({len(text)} characters)...")
            
            audio = generate(
                text=text,
                voice=self.voice_id,
                model="eleven_monolingual_v1"
            )
            
            # Save to file if specified
            if output_file:
                with open(output_file, 'wb') as f:
                    f.write(audio)
                print(f"✅ Audio saved to: {output_file}")
            
            # Log to database if available
            if DATABASE_URL:
                self._log_audio_generation(text, output_file, len(text))
            
            return audio
            
        except Exception as e:
            print(f"❌ Error generating audio: {e}")
            return None
    
    def _log_audio_generation(self, text: str, audio_url: Optional[str], character_count: int):
        """Log audio generation to database"""
        try:
            conn = psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
            cur = conn.cursor()
            
            cur.execute(
                """INSERT INTO audio_messages 
                   (source_text, audio_url, voice_id, character_count, status)
                   VALUES (%s, %s, %s, %s, 'generated')""",
                (text[:1000], audio_url, self.voice_id, character_count)
            )
            conn.commit()
            cur.close()
            conn.close()
        except Exception as e:
            print(f"⚠️  Warning: Could not log audio generation: {e}")
    
    def generate_standup_audio(self, standup_text: str, output_file: str = "standup.mp3") -> Optional[bytes]:
        """Generate audio for standup summary"""
        # Clean up markdown formatting for better speech
        cleaned_text = standup_text.replace('#', '').replace('*', '').replace('`', '')
        cleaned_text = cleaned_text.replace('📊', '').replace('📅', '').replace('🚫', '').replace('🎯', '')
        cleaned_text = cleaned_text.replace('✅', 'checkmark: ')
        
        return self.generate_audio(cleaned_text, output_file)
    
    def generate_status_audio(self, status_text: str, output_file: str = "status.mp3") -> Optional[bytes]:
        """Generate audio for project status"""
        # Clean up formatting
        cleaned_text = status_text.replace('**', '').replace('__', '').replace('`', '')
        cleaned_text = cleaned_text.replace('•', '. ')
        
        return self.generate_audio(cleaned_text, output_file)


# Discord integration helper
async def send_audio_to_discord(channel, text: str, filename: str = "audio.mp3"):
    """
    Helper function to generate audio and send to Discord channel
    
    Args:
        channel: Discord channel object
        text: Text to convert to speech
        filename: Filename for the audio attachment
    """
    import discord
    
    generator = AudioGenerator()
    audio_bytes = generator.generate_audio(text)
    
    if audio_bytes:
        # Create Discord file
        audio_file = discord.File(fp=audio_bytes, filename=filename)
        await channel.send(file=audio_file)
        return True
    return False


# CLI interface
def main():
    """Main entry point for CLI usage"""
    if len(sys.argv) < 2:
        print("Usage: python elevenlabs_audio.py \"Your text here\"")
        print("\nOptions:")
        print("  --voices    List available voices")
        print("  --output    Specify output file (default: output.mp3)")
        sys.exit(1)
    
    generator = AudioGenerator()
    
    # Handle special commands
    if sys.argv[1] == '--voices':
        print("\n🎤 Available voices:")
        voices_list = generator.get_available_voices()
        for voice_id, name in voices_list:
            current = " (CURRENT)" if voice_id == generator.voice_id else ""
            print(f"  {voice_id}: {name}{current}")
        sys.exit(0)
    
    # Generate audio from text
    text = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2].endswith('.mp3') else "output.mp3"
    
    print(f"\n🎯 Generating audio:")
    print(f"   Text: {text[:50]}..." if len(text) > 50 else f"   Text: {text}")
    print(f"   Output: {output_file}")
    print(f"   Voice ID: {generator.voice_id}\n")
    
    audio = generator.generate_audio(text, output_file)
    
    if audio:
        print(f"\n✅ Success! Audio saved to {output_file}")
        print(f"   Size: {len(audio)} bytes")
        print(f"   Characters: {len(text)}")
    else:
        print("\n❌ Failed to generate audio")
        sys.exit(1)


if __name__ == "__main__":
    main()
