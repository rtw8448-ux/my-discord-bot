import discord
from discord.ext import commands, tasks
import random
import time

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

active_challenges = {}

VALID_WORDS = [f"كلمة{i}" for i in range(1, 1001)]
VALID_WORDS.extend(["ساعة", "نجار", "نمر"])

@bot.event
async def on_ready():
    print(f"✅ {bot.user}")
    if not check_timeouts.is_running():
        check_timeouts.start()

@tasks.loop(seconds=1)
async def check_timeouts():
    current_time = time.time()
    to_delete = []
    
    for user_id, data in active_challenges.items():
        elapsed = current_time - data["start_time"]
        if elapsed >= 20:
            try:
                channel = bot.get_channel(data["channel_id"])
                if channel:
                    await channel.send("لقد انتهت بسبب عدم الرد")
            except Exception:
                pass
            to_delete.append(user_id)
            
    for user_id in to_delete:
        if user_id in active_challenges:
            del active_challenges[user_id]

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    user_id = message.author.id
    clean_text = message.content.strip()

    if clean_text == "تك":
        count_hour = random.randint(1, 4)
        count_carpenter = random.randint(1, 4)
        count_tiger = random.randint(1, 4)
        
        active_challenges[user_id] = {
            "ساعة": count_hour,
            "نجار": count_carpenter,
            "نمر": count_tiger,
            "start_time": time.time(),
            "channel_id": message.channel.id
        }
        
        challenge_message = f"ساعة ({count_hour}) نجار ({count_carpenter}) نمر ({count_tiger})"
        await message.channel.send(challenge_message)
        return

    if user_id in active_challenges:
        elapsed_time = time.time() - active_challenges[user_id]["start_time"]
        
        if elapsed_time > 18:
            return

        input_words = clean_text.split()
        required = active_challenges[user_id]
        
        user_hour = input_words.count("ساعة")
        user_carpenter = input_words.count("نجار")
        user_tiger = input_words.count("نمر")
        
        total_required_words = required["ساعة"] + required["نجار"] + required["نمر"]
        
        if (user_hour == required["ساعة"] and 
            user_carpenter == required["نجار"] and 
            user_tiger == required["نمر"] and 
            len(input_words) == total_required_words):
            
            # تنسيق الوقت ليكون رقمين بعد الفاصلة بدقة عالية
            seconds_taken = f"{elapsed_time:.2f}"
            
            if user_id in active_challenges:
                del active_challenges[user_id]
                
            await message.channel.send(f"لقد جاوبت بشكل صحيح خلال {seconds_taken} ثواني ✅")
        else:
            pass

    await bot.process_commands(message)

# ⚠️ ضع توكن البوت الجديد والنظيف هنا داخل القوسين ليعمل البوت
import os
bot.run(os.environ.get('MTUyMzMxODgwODgzMDU0NTk3MA.GRnLw3.cB52e3NLlVlyCUlYkxHlgJKRdFJrJdUPJ5lCtc'))
 


import discord
from discord.ext import commands

# إعداد صلاحيات البوت (تأكد من تفعيل Message Content Intents من موقع المطورين)
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# قائمة الكلمات الممنوعة (يمكنك إضافة أي كلمات أخرى هنا بين الفواصل)
BANNED_WORDS = ["امك", "كس", "جدتك"]

@bot.event
async def on_ready():
    print(f'تم تشغيل بوت الحماية بنجاح: {bot.user}')

@bot.event
async def on_message(message):
    # تجنب جعل البوت يرد على نفسه
    if message.author == bot.user:
        return

    # تحويل نص الرسالة إلى حروف صغيرة وإزالة المسافات الزائدة لضمان دقة الفحص
    message_content = message.content.lower()

    # الفحص إذا كانت الرسالة تحتوي على أي كلمة من القائمة الممنوعة
    if any(word in message_content for word in BANNED_WORDS):
        try:
            # حذف رسالة الشخص المسيئة فوراً
            await message.delete()
            
            # الرد عليه وتحذيره في الشات مع منشن
            await message.channel.send(f"{message.author.mention} تبي تسب الناس ياورع؟")
        except discord.Forbidden:
            # تظهر هذه الرسالة في التيرمكس إذا لم يكن للبوت صلاحية "إدارة الرسائل" في السيرفر
            print("خطأ: البوت يحتاج إلى صلاحية 'Manage Messages' لحذف الرسائل.")
        except discord.NotFound:
            pass

    # استمرار عمل الأوامر الأخرى للبوت إن وجدت
    await bot.process_commands(message)

# ضع توكن البوت الجديد الخاص بك هنا (تأكد أنه التوكن الجديد بعد إعادة توليده)
import os
bot.run(os.environ.get('MTUyMzMxODgwODgzMDU0NTk3MA.GRnLw3.cB52e3NLlVlyCUlYkxHlgJKRdFJrJdUPJ5lCtc'))

import discord
from discord.ext import commands
import random
import time
import urllib.request
import re
import asyncio

# إعداد الصلاحيات الأساسية للبوت
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="", intents=intents)

# خزانة الكلمات (سيتم تعبئتها تلقائياً من الإنترنت عند التشغيل)
words_pool = []

@bot.event
async def on_ready():
    global words_pool
    print(f"Logged in as {bot.user.name}")
    print("⏳ جاري جلب الكلمات من الإنترنت لتدريب السرعة...")
    try:
        url = "https://wikipedia.org"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        html = urllib.request.urlopen(req).read().decode('utf-8')
        all_words = re.findall(r'[\u0621-\u064A]{3,6}', html)
        words_pool = list(set(all_words))
        print(f"✅ جاهز! تم جلب {len(words_pool)} كلمة متجددة.")
    except Exception as e:
        words_pool = ["طيران", "شجاعة", "ابتكار", "سرعة", "تحدي", "ليزر", "صخر", "سحاب"]
        print("⚠️ فشل الاتصال، تم تفعيل الكلمات الاحتياطية.")

@bot.command()
async def طش(ctx):
    if not words_pool:
        await ctx.send("❌ البوت لسه يجيب الكلمات، انتظر ثواني واكتبها ثانية.")
        return

    # البوت يبتكر المقطوعة ويشبك الكلمات بالفواصل
    w1 = random.choice(words_pool)
    w2 = random.choice(words_pool)
    target = f"{w1}،{w2}،"

    await ctx.send(f"👉 **{ctx.author.mention} اكتب بسرعة:**\n`{target}`")

    start_time = time.time()

    # وظيفة للتحقق أن الشخص اللي كتب "طش" هو نفسه اللي بيرد وفي نفس القناة
    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel

    try:
        # ينتظر رد العضو لمدة 15 ثانية كحد أقصى
        msg = await bot.wait_for('message', check=check, timeout=15.0)
        end_time = time.time()
        elapsed = end_time - start_time

        if msg.content.strip() == target:
            await ctx.send(f"✅ **كفو! إجابتك صحيحة**\n⏱️ سرعتك: `{elapsed:.2f}` ثانية.")
        else:
            await ctx.send(f"❌ **خطأ!** المقطوعة الصحيحة هي: `{target}`\n⏱️ وقتك كان: `{elapsed:.2f}` ثانية.")

    except asyncio.TimeoutError:
        await ctx.send(f"⏱️ **انتهى الوقت!** تأخرت في الكتابة يا {ctx.author.mention}.")

# حط التوكن حق بوتك هنا بين القوسين

import discord
from discord.ext import commands
import random
import time
import urllib.request
import re
import asyncio

# اعداد الصلاحيات
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="", intents=intents)
words_pool = []

@bot.event
async def on_ready():
    global words_pool
    print(f"Logged in as {bot.user.name}")
    try:
        url = "https://wikipedia.org"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        html = urllib.request.urlopen(req).read().decode('utf-8')
        all_words = re.findall(r'[\u0621-\u064A]{3,6}', html)
        words_pool = list(set(all_words))
        print("WORDS READY")
    except Exception:
        words_pool = ["طيران", "شجاعة", "ابتكار", "سرعة", "تحدي", "ليزر", "صخر", "سحاب"]
        print("BACKUP WORDS READY")

# هذا هو الحدث الذي يراقب الشات ويلقط كلمة طش بدقة بدون مشاكل اللغة
@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    # إذا كتب العضو كلمة طش
    if message.content.strip() == "طش":
        if not words_pool:
            await message.channel.send("انتظر ثواني جاري تجهيز الكلمات...")
            return

        w1 = random.choice(words_pool)
        w2 = random.choice(words_pool)
        target = f"{w1}،{w2}،"

        await message.channel.send(f"👉 {message.author.mention} **اكتب بسرعة:**\n`{target}`")
        start_time = time.time()

        def check(m):
            return m.author == message.author and m.channel == message.channel

        try:
            msg = await bot.wait_for('message', check=check, timeout=15.0)
            end_time = time.time()
            elapsed = end_time - start_time

            if msg.content.strip() == target:
                await message.channel.send(f"✅ **كفو! إجابتك صحيحة**\n⏱️ سرعتك: `{elapsed:.2f}` ثانية.")
            else:
                await message.channel.send(f"❌ **خطأ!** المقطوعة هي: `{target}`\n⏱️ وقتك: `{elapsed:.2f}` ثانية.")

        except asyncio.TimeoutError:
            await message.channel.send(f"⏱️ **انتهى الوقت!** تأخرت في الكتابة يا {message.author.mention}.")
    await bot.process_commands(message)



import discord
from discord.ext import commands
import random
import time
import asyncio


intents = discord.Intents.default()
intents.message_content = True  
bot = commands.Bot(command_prefix="!", intents=intents)

# بنك الكلمات المئة التحفيزية بنظام النقاط
قائمة_الطش = [
    "كفو.ايه.يمديك.استمر.ياوحش", "انت.سريع.جدا.واصل.يا بطل", "اضغط.على.الحروف.بسرعة.ولا.توقف", 
    "اصابعك.تطير.على.الكيبورد.يا وحش", "القمة.تنتظرك.يا اسطورة.استمر", "تحدي.السرعة.بدأ.الان.ورنا.عزمك",
    "ما.فيه.شي.يوقفك.انت.الافضل.دائما", "ركز.على.النقطة.واكتب.بلمح.البصر", "عاش.الوحش.ايه.هذا.اللعب.الصح",
    "سرعتك.خارقة.العادة.يا كينج", "تخطيت.الجميع.بسرعة.اصابعك.الذكية", "لا.تغلط.في.النقطة.وركز.يا بطل",
    "كفو.عليك.جبتها.صح.بدون.اخطاء", "استمر.يا قوي.الكل.يشوف.سرعتك", "تحدي.جديد.وجملة.اسرع.يا وحش",
    "انت.قدها.وقدود.يا بطل.اكتبها", "السرعة.تجري.في.دمك.يا اسطورة", "وحش.الملاعب.والكيبورد.محد.قدك",
    "اكتب.بسرعة.البرق.ولا.تغلط", "يا.ملك.التايبنج.استمر.ولا.توقف"
] * 5 

@bot.event
async def on_ready():
    print("=========================================")
    print(f"تم تشغيل البوت بنجاح باسم: {bot.user}")
    print("=========================================")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    # يبدأ اللعبة فوراً بمجرد كتابة "طش" وبدون تأخير
    if message.content.strip() == "طش":
        جملة_التحدي = random.choice(قائمة_الطش)
        
        # إرسال الجملة فوراً للاعب
        await message.reply(f"`{جملة_التحدي}`")
        
        # حساب وقت البداية الفعلي بدقة الملي ثانية
        وقت_البداية = time.time()

        def check(m):
            return m.author == message.author and m.channel == message.channel

        try:
            # انتظار كتابة اللاعب خلال 30 ثانية
            msg = await bot.wait_for('message', check=check, timeout=30.0)
            
            if msg.content.strip() == جملة_التحدي:
                # حساب وقت النهاية وفارق السرعة بالملي ثانية
                وقت_النهاية = time.time()
                المستغرق = round(وقت_النهاية - وقت_البداية, 2)
                
                # الرد بالنص المطلوب والوقت بدقة (مثال: 1.32)
                await msg.reply(f"لقد جاوبت على الرسالة بشكل صحيح في {المستغرق} ثانية")
            else:
                await msg.reply("❌ خطأ في الحروف والنقاط! حاول مرة أخرى.")
                
        except asyncio.TimeoutError:
            await message.channel.send(f"⏱️ انتهى الوقت! لم تكتب الجملة المطلوبة.")
        return

    await bot.process_commands(message)


import discord
from discord.ext import commands
import random
import time
import asyncio

# ضع هنا توكن ديسكورد الخاص بالبوت
DISCORD_TOKEN = "MTUyMzMxODgwODgzMDU0NTk3MA.GRnLw3.cB52e3NLlVlyCUlYkxHlgJKRdFJrJdUPJ5lCtc"

intents = discord.Intents.all()  
bot = commands.Bot(command_prefix="!", intents=intents)

# تم كتابة الكلمات بنظام اليونيكود أو الإنجليزي لتفادي مشاكل الحروف المقلوبة في تيرمكس
قائمة_الطش = [
    "\u0643\u0641\u0648.\u0627\u064a\u0647.\u064a\u0645\u062f\u064a\u0643.\u0627\u0633\u062a\u0645\u0631.\u064a\u0627\u0648\u062d\u0634", # كفو.ايه.يمديك.استمر.ياوحش
    "\u0627\u0646\u062a.\u0633\u0631\u064a\u0639.\u062c\u062f\u0627.\u0648\u0627\u0635\u0644.\u064a\u0627\u0628\u0637\u0644", # انت.سريع.جدا.واصل.يابطل
    "\u0627\u0636\u063a\u0637.\u0639\u0644\u0649.\u0627\u0644\u062d\u0631\u0648\u0641.\u0628\u0633\u0631\u0639\u0629.\u0648\u0644\u0627.\u062a\u0648\u0642\u0641", # اضغط.على.الحروف.بسرعة.ولا.توقف
    "\u0627\u0635\u0627\u0628\u0639\u0643.\u062a\u0637\u064a\u0631.\u0639\u0644\u0649.\u0627\u0644\u0643\u064a\u0628\u0648\u0631\u062f.\u064a\u0627\u0648\u062d\u0634" # اصابعك.تطير.على.الكيبورد.ياوحش
] * 25 # تكرار لتصبح 100 جملة عشوائية

@bot.event
async def on_ready():
    print("=========================================")
    print("Bot is Online and Ready!")
    print("=========================================")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    # كلمة "طش" باليونيكود لتفادي مشاكل الكتابة العربية في تيرمكس
    if message.content.strip() == "\u0637\u0634": 
        جملة_التحدي = random.choice(قائمة_الطش)
        await message.reply(f"`{جملة_التحدي}`")
        
        وقت_البداية = time.time()

        def check(m):
            return m.author == message.author and m.channel == message.channel

        try:
            msg = await bot.wait_for('message', check=check, timeout=30.0)
            
            if msg.content.strip() == جملة_التحدي:
                وقت_النهاية = time.time()
                المستغرق = round(وقت_النهاية - وقت_البداية, 2)
                await msg.reply(f"\u0644\u0642\u062f \u062c\u0627\u0648\u0628\u062a \u0639\u0644\u0649 \u0627\u0644\u0631\u0633\u0627\u0644\u0629 \u0628\u0634\u0643\u0644 \u0635\u062d\u064a\u062d \u0641\u064a {المستغرق} \u062b\u0627\u0646\u064a\u0629")
            else:
                await msg.reply("\u274c \u062e\u0637\u0623 \u0641\u064a \u0627\u0644\u062d\u0631\u0648\u0641 \u0648\u0627\u0644\u0646\u0642\u0627\u0637\u0621 \u062d\u0627\u0648\u0644 \u0645\u0631\u0629 \u0623\u062e\u0631\u0649.")
                
        except asyncio.TimeoutError:
            await message.channel.send("Time out!")
        return

    await bot.process_commands(message)

bot.run(os.environ.get('MTUyMzMxODgwODgzMDU0NTk3MA.GRnLw3.cB52e3NLlVlyCUlYkxHlgJKRdFJrJdUPJ5lCtc'))
