import os
from keep_alive import keep_alive
import discord
from discord.ext import commands
import asyncio

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

# استبدل هذا الرقم بـ ID الروم الصوتي الخاص بك (تأكد أنه رقم وليس نص)
VOICE_CHANNEL_ID = 1320285780878295121

@bot.event
async def on_ready():
    print(f'✅ Logged in as {bot.user}')
    bot.loop.create_task(stay_in_voice_channel())

async def stay_in_voice_channel():
    await bot.wait_until_ready()
    channel = bot.get_channel(VOICE_CHANNEL_ID)
    
    if not channel:
        print("❌ لم يتم العثور على الروم الصوتي. تأكد من الـ ID.")
        return

    # حلقة لا نهائية لضمان بقاء البوت متصلاً
    while not bot.is_closed():
        try:
            # التحقق مما إذا كان البوت متصلاً بالفعل بسيرفر الروم
            voice_client = discord.utils.get(bot.voice_clients, guild=channel.guild)
            
            if voice_client and voice_client.is_connected():
                pass # البوت متصل ولا حاجة لفعل شيء
            else:
                await channel.connect()
                print(f"🔊 تم الدخول للروم الصوتي: {channel.name}")
        except Exception as e:
            print(f"⚠️ حدث خطأ أثناء الاتصال: {e}")
        
        # فحص حالة البوت كل 60 ثانية (لإعادته إن تم فصله)
        await asyncio.sleep(60)

@bot.event
async def on_voice_state_update(member, before, after):
    # تجاهل البوت نفسه حتى لا يشغل المقطع لنفسه عند دخوله الروم
    if member == bot.user:
        return

    # التحقق مما إذا كان الشخص قد دخل للتو إلى روم صوتي (ولم يقم فقط بكتم المايك مثلاً)
    if before.channel is None and after.channel is not None:
        
        # التحقق مما إذا كان الروم الذي دخله هو نفس الروم المتواجد فيه البوت
        if after.channel.id == VOICE_CHANNEL_ID:
            
            # جلب الاتصال الصوتي الحالي للبوت
            voice_client = discord.utils.get(bot.voice_clients, guild=member.guild)
            
            # التأكد من أن البوت متصل بالروم وأنه لا يقوم بتشغيل مقطع آخر في نفس اللحظة
            if voice_client and voice_client.is_connected():
                if not voice_client.is_playing():
                    try:
                        # تشغيل المقطع الصوتي
                        voice_client.play(discord.FFmpegPCMAudio('welcome.mp3'))
                        print(f"🎵 تم تشغيل المقطع الصوتي لدخول: {member.name}")

                    except Exception as e:
                                print(f"⚠️ حدث خطأ أثناء تشغيل الصوت: {e}")


# تأكد أن هذين السطرين في أقصى اليسار ولا توجد مسافات قبلهما
keep_alive()
bot.run(os.environ.get("DISCORD_TOKEN"))