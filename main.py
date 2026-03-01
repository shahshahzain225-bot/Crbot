import json, os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = "8688225875:AAE8B0H2fR-3Ves-EAB69bHkc7mQmbvL3VA"
ADMIN_ID = 8304906200
PROOF_CHANNEL = "@CRUNCHYROLL_PROOF"

CHANNELS = [
"https://t.me/+-JzreG3tlw45NTk1",
"https://t.me/+af2hCUkcFHExNmNl",
"https://t.me/yahaworking551",
"https://t.me/+nXHiMnRHHnkyNDNl",
"https://t.me/PREMIUMPERKS1",
"https://t.me/+ZZEY5iKRKn8wYTNl",
"https://t.me/CRUNCHYROLL_PROOF"
]

DB="db.json"

# ---------- DATABASE ----------
if not os.path.exists(DB):
    json.dump({"users":{}, "accounts":[], "vip":[]}, open(DB,"w"))

def load():
    return json.load(open(DB))

def save(data):
    json.dump(data, open(DB,"w"))

# ---------- START ----------
async def start(update:Update, context:ContextTypes.DEFAULT_TYPE):

    user=str(update.effective_user.id)
    data=load()

    if user not in data["users"]:

        data["users"][user]={"points":0,"claimed":[]}

        if context.args:
            ref=context.args[0]
            if ref in data["users"] and ref!=user:
                data["users"][ref]["points"]+=2

    save(data)

    menu=[
    [InlineKeyboardButton("👥 Refer",callback_data="refer")],
    [InlineKeyboardButton("💰 Points",callback_data="points")],
    [InlineKeyboardButton("🎁 Claim Account",callback_data="claim")]
    ]

    await update.message.reply_text(
    "🍿 Crunchyroll Rewards Bot",
    reply_markup=InlineKeyboardMarkup(menu)
    )

# ---------- BUTTON ----------
async def button(update,context):

    q=update.callback_query
    await q.answer()

    user=str(q.from_user.id)
    data=load()

    if q.data=="refer":

        link=f"https://t.me/{context.bot.username}?start={user}"

        await q.message.reply_text(
f"""👥 Your Referral Link:

{link}

Earn 2 points per referral"""
)

    elif q.data=="points":

        pts=data["users"][user]["points"]

        await q.message.reply_text(f"💰 Points: {pts}")

    elif q.data=="claim":

        need=5 if user in data["vip"] else 8

        if data["users"][user]["points"]<need:

            await q.message.reply_text(f"❌ Need {need} points")
            return

        for acc in data["accounts"]:

            if user not in acc["users"] and len(acc["users"])<3:

                acc["users"].append(user)

                data["users"][user]["points"]-=need

                save(data)

                email=acc["email"]
                password=acc["pass"]

                await q.message.reply_text(
f"""🎉 Account Delivered

Email: {email}
Password: {password}

Enjoy 🍿"""
)

                await context.bot.send_message(
PROOF_CHANNEL,
f"""🎉 Withdraw Successful

User: {user}
Service: Crunchyroll Premium"""
)

                return

        await q.message.reply_text("❌ No stock available")

# ---------- ADD ACCOUNT ----------
async def add(update,context):

    if update.effective_user.id!=ADMIN_ID:
        return

    text=context.args[0]

    email,password=text.split(":")

    data=load()

    data["accounts"].append({
        "email":email,
        "pass":password,
        "users":[]
    })

    save(data)

    await update.message.reply_text("✅ Account Added")

# ---------- VIP ----------
async def vip(update,context):

    if update.effective_user.id!=ADMIN_ID:
        return

    user_id=context.args[0]

    data=load()

    if user_id not in data["vip"]:

        data["vip"].append(user_id)

        save(data)

        await context.bot.send_message(
user_id,
"""👑 VIP Activated!

Now you need only 5 points per account

Enjoy VIP Benefits 🍿"""
)

        await update.message.reply_text("✅ VIP Added")

# ---------- BROADCAST ----------
async def msg(update,context):

    if update.effective_user.id!=ADMIN_ID:
        return

    text=update.message.text.replace("/msg ","")

    data=load()

    for u in data["users"]:

        try:
            await context.bot.send_message(u,text)
        except:
            pass

# ---------- MAIN ----------
app=ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start",start))
app.add_handler(CommandHandler("add",add))
app.add_handler(CommandHandler("vip",vip))
app.add_handler(CommandHandler("msg",msg))

app.add_handler(CallbackQueryHandler(button))

print("BOT RUNNING")

app.run_polling()