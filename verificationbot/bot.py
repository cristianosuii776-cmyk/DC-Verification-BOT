import discord
from discord.ext import commands, tasks
from discord import app_commands
from config import DISCORD_TOKEN, GUILD_ID, VERIFIED_ROLE_NAME
from database import Database
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize bot
intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.guilds = True

bot = commands.Bot(command_prefix='!', intents=intents)
db = Database()

# Store the guild object
guild_id = GUILD_ID if GUILD_ID > 0 else None


@bot.event
async def on_ready():
    """Bot startup event"""
    logger.info(f'{bot.user} has connected to Discord!')
    try:
        synced = await bot.tree.sync()
        logger.info(f"Synced {len(synced)} command(s)")
    except Exception as e:
        logger.error(f"Failed to sync commands: {e}")
    
    # Check verified role exists
    if guild_id:
        guild = bot.get_guild(guild_id)
        if guild:
            await ensure_verified_role(guild)


async def ensure_verified_role(guild):
    """Ensure the verified role exists, create if not"""
    try:
        role = discord.utils.get(guild.roles, name=VERIFIED_ROLE_NAME)
        if not role:
            role = await guild.create_role(
                name=VERIFIED_ROLE_NAME,
                reason="Verification role for verified users"
            )
            logger.info(f"Created '{VERIFIED_ROLE_NAME}' role in {guild.name}")
        return role
    except Exception as e:
        logger.error(f"Error ensuring verified role: {e}")
        return None


@bot.tree.command(name="verify", description="Get your verification link")
async def verify_command(interaction: discord.Interaction):
    """Slash command to get verification link"""
    try:
        user = db.get_user(str(interaction.user.id))
        
        if user and user['verified']:
            await interaction.response.send_message(
                "You are already verified! ✅",
                ephemeral=True
            )
            return
        
        # Generate verification link (you'll update this with your actual dashboard URL)
        dashboard_url = "http://localhost:5000"  # Change this to your actual URL
        verify_link = f"{dashboard_url}/verify?user_id={interaction.user.id}"
        
        embed = discord.Embed(
            title="Verification Required",
            description="Click the link below to verify your account",
            color=discord.Color.blue()
        )
        embed.add_field(
            name="Verification Link",
            value=f"[Click here to verify]({verify_link})",
            inline=False
        )
        embed.set_footer(text="This link is unique to you. Do not share it!")
        
        await interaction.response.send_message(
            embed=embed,
            ephemeral=True
        )
        
    except Exception as e:
        logger.error(f"Error in verify command: {e}")
        await interaction.response.send_message(
            "An error occurred. Please try again later.",
            ephemeral=True
        )


@bot.tree.command(name="verification_status", description="Check your verification status")
async def status_command(interaction: discord.Interaction):
    """Check verification status"""
    try:
        user = db.get_user(str(interaction.user.id))
        
        if not user:
            status = "Not registered"
            verified = False
        else:
            verified = bool(user['verified'])
            status = "✅ Verified" if verified else "❌ Not verified"
        
        embed = discord.Embed(
            title="Verification Status",
            color=discord.Color.green() if verified else discord.Color.red()
        )
        embed.add_field(name="Status", value=status, inline=False)
        
        if user:
            embed.add_field(name="Username", value=user['username'], inline=True)
            if user['verified_at']:
                embed.add_field(name="Verified At", value=user['verified_at'], inline=True)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
        
    except Exception as e:
        logger.error(f"Error in status command: {e}")
        await interaction.response.send_message(
            "An error occurred. Please try again later.",
            ephemeral=True
        )


async def assign_verified_role(user_id: int, guild_id: int):
    """
    Assign verified role to a user
    
    Args:
        user_id: Discord user ID
        guild_id: Discord guild ID
    """
    try:
        guild = bot.get_guild(guild_id)
        if not guild:
            logger.error(f"Guild {guild_id} not found")
            return False
        
        member = await guild.fetch_member(user_id)
        if not member:
            logger.error(f"Member {user_id} not found in guild")
            return False
        
        role = discord.utils.get(guild.roles, name=VERIFIED_ROLE_NAME)
        if not role:
            role = await ensure_verified_role(guild)
        
        if role:
            await member.add_roles(role)
            logger.info(f"Assigned {VERIFIED_ROLE_NAME} role to {member.display_name}")
            return True
        
        return False
        
    except Exception as e:
        logger.error(f"Error assigning verified role: {e}")
        return False


async def remove_verified_role(user_id: int, guild_id: int):
    """Remove verified role from a user"""
    try:
        guild = bot.get_guild(guild_id)
        if not guild:
            return False
        
        member = await guild.fetch_member(user_id)
        if not member:
            return False
        
        role = discord.utils.get(guild.roles, name=VERIFIED_ROLE_NAME)
        if role and role in member.roles:
            await member.remove_roles(role)
            return True
        
        return False
        
    except Exception as e:
        logger.error(f"Error removing verified role: {e}")
        return False


def run_bot():
    """Run the Discord bot"""
    if not DISCORD_TOKEN:
        raise ValueError("DISCORD_TOKEN not found in environment variables")
    
    bot.run(DISCORD_TOKEN)


if __name__ == "__main__":
    run_bot()
