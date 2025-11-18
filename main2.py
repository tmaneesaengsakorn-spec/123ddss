import discord
from discord.ext import commands
from datetime import datetime

# ตั้งค่า intents
intents = discord.Intents.default()
intents.members = True
intents.guilds = True
intents.message_content = True  # เพิ่มบรรทัดนี้เพื่ออ่านคำสั่ง
intents.reactions = True  # สำหรับระบบอีโมจิ

# สร้างบอท
bot = commands.Bot(command_prefix='!', intents=intents)

# ตั้งค่า Channel ID ที่ต้องการให้บอทส่งข้อความต้อนรับ
WELCOME_CHANNEL_ID = 1440200654168522752  # เปลี่ยนเป็น Channel ID ของคุณ

@bot.event
async def on_ready():
    print(f'✅ บอทออนไลน์แล้ว: {bot.user.name}')
    print(f'ID: {bot.user.id}')
    print('------')

# ระบบรับยศด้วยอีโมจิ
ROLE_CHANNEL_ID = 1440200654168522753  # เปลี่ยนเป็น Channel ID ของห้องรับยศ

# กำหนดอีโมจิกับยศ (เปลี่ยนเป็น Role ID และ Emoji ของคุณ)
ROLE_REACTIONS = {
    '🎮': 1440202488006574110,  # Role ID ของยศ Gamer
}

@bot.event
async def on_member_join(member):
    """เมื่อมีสมาชิกใหม่เข้าเซิร์ฟเวอร์"""
    try:
        # หาช่องที่จะส่งข้อความ
        channel = bot.get_channel(WELCOME_CHANNEL_ID)
        
        if channel is None:
            print('❌ ไม่พบช่องที่กำหนด')
            return

        # สร้าง Embed สวยงาม
        embed = discord.Embed(
            title='🎉 ยินดีต้อนรับสู่เซิร์ฟเวอร์!',
            description=f'สวัสดี {member.mention}! เรายินดีต้อนรับคุณเข้าสู่ชุมชนของเรา',
            color=0x00ff88,  # สีเขียวสดใส
            timestamp=datetime.now()
        )

        # เพิ่มรูปโปรไฟล์
        embed.set_thumbnail(url=member.display_avatar.url)

        # เพิ่มข้อมูล
        embed.add_field(name='👤 ชื่อ', value=member.name, inline=True)
        embed.add_field(name='📊 สมาชิกคนที่', value=str(member.guild.member_count), inline=True)

        # เพิ่มรูปภาพใหญ่
        embed.set_image(url='https://cdn.discordapp.com/attachments/885087337397243904/1440290023575392386/Gemini_Generated_Image_3mgire3mgire3mgi-removebg-preview.png?ex=691d9e1c&is=691c4c9c&hm=0673f8cfe2cb462df2960f68cdcab93da71ab14354960c044f0eb30568e020a5&')  # เปลี่ยนเป็นรูปภาพที่ต้องการ

        # เพิ่ม footer
        embed.set_footer(
            text='เข้าร่วมเมื่อ',
            icon_url=member.guild.icon.url if member.guild.icon else None
        )

        # ส่งข้อความต้อนรับพร้อมแท็กสมาชิก
        await channel.send(content=f'👋 {member.mention}', embed=embed)
        
        print(f'✅ ส่งข้อความต้อนรับให้ {member.name} แล้ว')

    except Exception as e:
        print(f'❌ เกิดข้อผิดพลาด: {e}')

@bot.command(name='setuproles')
@commands.has_permissions(administrator=True)
async def setup_roles(ctx):
    """สร้างข้อความสำหรับรับยศ (เฉพาะ Admin)"""
    embed = discord.Embed(
        title='🎭 รับยศที่นี่!',
        description='กดอีโมจิด้านล่างเพื่อรับยศ',
        color=0xff6b6b
    )
    
    # เพิ่มรายละเอียดยศ
    role_list = []
    for emoji, role_id in ROLE_REACTIONS.items():
        role = ctx.guild.get_role(role_id)
        if role:
            role_list.append(f'{emoji} - {role.mention}')
    
    embed.add_field(name='ยศที่มี:', value='\n'.join(role_list), inline=False)
    embed.set_footer(text='กดอีโมจิรับยศ')
    
    # ส่งข้อความ
    message = await ctx.send(embed=embed)
    
    # เพิ่มอีโมจิทั้งหมด
    for emoji in ROLE_REACTIONS.keys():
        await message.add_reaction(emoji)
    
    print(f'✅ สร้างข้อความรับยศใน {ctx.channel.name}')

@bot.event
async def on_raw_reaction_add(payload):
    """เมื่อมีคนกดอีโมจิ"""
    # ข้ามถ้าเป็นบอทเอง
    if payload.member.bot:
        return
    
    # ตรวจสอบว่าเป็นช่องรับยศหรือไม่
    if payload.channel_id != ROLE_CHANNEL_ID:
        return
    
    # ตรวจสอบว่าอีโมจิอยู่ในระบบหรือไม่
    emoji = str(payload.emoji)
    if emoji not in ROLE_REACTIONS:
        return
    
    guild = bot.get_guild(payload.guild_id)
    role = guild.get_role(ROLE_REACTIONS[emoji])
    
    if role:
        try:
            await payload.member.add_roles(role)
            print(f'✅ ให้ยศ {role.name} กับ {payload.member.name}')
        except Exception as e:
            print(f'❌ ไม่สามารถให้ยศได้: {e}')

@bot.event
async def on_raw_reaction_remove(payload):
    """เมื่อมีคนลบอีโมจิ"""
    # ตรวจสอบว่าเป็นช่องรับยศหรือไม่
    if payload.channel_id != ROLE_CHANNEL_ID:
        return
    
    # ตรวจสอบว่าอีโมจิอยู่ในระบบหรือไม่
    emoji = str(payload.emoji)
    if emoji not in ROLE_REACTIONS:
        return
    
    guild = bot.get_guild(payload.guild_id)
    role = guild.get_role(ROLE_REACTIONS[emoji])
    member = guild.get_member(payload.user_id)
    
    if role and member:
        try:
            await member.remove_roles(role)
            print(f'✅ ลบยศ {role.name} จาก {member.name}')
        except Exception as e:
            print(f'❌ ไม่สามารถลบยศได้: {e}')

# เริ่มบอท
if __name__ == '__main__':
    TOKEN = 'MTM4NTkwNzQ3MTkzMDg4NDE0OA.GTrrxl.gPPTYlAAmeabYY0s9wACUyKQEEJtcfTIeAS5M8'
    bot.run(TOKEN)