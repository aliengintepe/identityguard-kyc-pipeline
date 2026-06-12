import os
import random
from PIL import Image, ImageDraw, ImageFont

#  1. ALGORITHMS
def calculate_mrz_checksum(data):
    chars = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    weights = [7, 3, 1]
    total = 0
    for i, char in enumerate(str(data).upper()):
        val = chars.find(char) if char in chars else 0
        total += val * weights[i % 3]
    return str(total % 10)

def mrz_cleanup(text):
    rep = {"İ": "I", "Ş": "S", "Ğ": "G", "Ü": "U", "Ö": "O", "Ç": "C"}
    for k, v in rep.items():
        text = text.replace(k, v)
    return text.upper()

#  2. SETTINGS AND FILE PATHS 
BASE_PATH = r"C:\IdentityGuide-AI" 
FRONT_TEMPLATE = os.path.join(BASE_PATH, 'front.jpg')
BACK_TEMPLATE = os.path.join(BASE_PATH, 'back.jpg')
OUTPUT_DIR = os.path.join(BASE_PATH, 'dataset')
FONT_PATH = r"C:\Windows\Fonts\arial.ttf" 


for folder in ['train', 'val', 'test_back']:
    os.makedirs(os.path.join(OUTPUT_DIR, folder), exist_ok=True)

def get_random_data():
    males = ["AHMET", "MEHMET", "MUSTAFA", "ALİ", "YUNUS EMRE", "KEREM CAN", "ÖMER FARUK", "MERT", "ABDULLAH"]
    females = ["AYŞE NUR", "FATMA GÜL", "ELİF", "SULTAN", "ZEYNEP ECE", "MERVE", "SİNEM", "PELİN"]
    surnames = ["YILMAZ", "KAYA", "DEMİR", "ŞAHİN", "ÖZTÜRK", "AYDIN", "ÖZDEMİR", "ÇELİK"]
    
    is_male = random.choice([True, False])
    ad = random.choice(males) if is_male else random.choice(females)
    cinsiyet_val = "E / M" if is_male else "K / F"
    soyad = random.choice(surnames)
    tc = str(random.randint(11111111111, 99999999999))
    
    h1 = random.choice('ABCDEFGH')
    r12 = f"{random.randint(0, 99):02d}"
    h2 = random.choice('FGHIJKL')
    r5 = f"{random.randint(0, 99999):05d}"
    seri = f"{h1}{r12}{h2}{r5}"
    
    dogum = f"{random.randint(1,28):02d}.{random.randint(1,12):02d}.19{random.randint(70,99)}"
    gecerlilik = f"{random.randint(1,28):02d}.{random.randint(1,12):02d}.20{random.randint(30,40)}"
    pen_no = str(random.randint(100000, 999999))

    return {
        'ad': ad, 'soyad': soyad, 'tc': tc, 'seri': seri,
        'anne': random.choice(females), 'baba': random.choice(males),
        'dogum': dogum, 'cinsiyet': cinsiyet_val, 'gecerlilik': gecerlilik, 'pen': pen_no
    }

#  3. GENERATION 
total_count = 1000
print(f" Generation of {total_count} matching identity data records is starting...")

for i in range(1, total_count + 1):
    p = get_random_data()
    target = 'train' if i <= 800 else 'val'
    
    # FRONT SIDE GENERATION
    with Image.open(FRONT_TEMPLATE) as img_f:
        draw_f = ImageDraw.Draw(img_f)
        f_tc = ImageFont.truetype(FONT_PATH, 210)
        f_norm = ImageFont.truetype(FONT_PATH, 160)
        
        draw_f.text((586, 3421), p['tc'], fill=(45, 45, 45), font=f_tc)
        draw_f.text((2480, 3978), p['soyad'], fill=(60, 60, 60), font=f_norm)
        draw_f.text((2468, 4434), p['ad'], fill=(60, 60, 60), font=f_norm)
        draw_f.text((2480, 4889), p['dogum'], fill=(60, 60, 60), font=f_norm)
        draw_f.text((4185, 4877), p['cinsiyet'], fill=(60, 60, 60), font=f_norm)
        draw_f.text((2480, 5345), p['seri'], fill=(60, 60, 60), font=f_norm)
        draw_f.text((2475, 5765), p['gecerlilik'], fill=(60, 60, 60), font=f_norm)
        
        
        img_f.save(os.path.join(OUTPUT_DIR, target, f"{i:03d}_front.jpg"), quality=95)

    # BACK SIDE GENERATION
    with Image.open(BACK_TEMPLATE) as img_b:
        draw_b = ImageDraw.Draw(img_b)
        f_back = ImageFont.truetype(FONT_PATH, 155)
        mrz_color = (75, 75, 75)
        draw_b.text((2079, 3143), p['anne'], fill=(65, 65, 65), font=f_back)
        draw_b.text((2076, 3551), p['baba'], fill=(65, 65, 65), font=f_back)

        pen_f = ImageFont.truetype(FONT_PATH, 180)
        txt_layer = Image.new('RGBA', (600, 200), (255, 255, 255, 0))
        ImageDraw.Draw(txt_layer).text((0, 0), p['pen'], fill=(75, 75, 75, 255), font=pen_f)
        rotated = txt_layer.rotate(-90, expand=True)
        img_b.paste(rotated, (6242, 3323), rotated)
        
        try:
            mrz_f = ImageFont.truetype("consola.ttf", 315)
        except:
            mrz_f = ImageFont.truetype(FONT_PATH, 315)

        s_no = p['seri'][:9].upper()
        c_seri = calculate_mrz_checksum(s_no)
        d_parts = p['dogum'].split(".")
        d_yy_mrz = f"{d_parts[2][2:]}{d_parts[1]}{d_parts[0]}"
        c_dogum = calculate_mrz_checksum(d_yy_mrz)
        g_parts = p['gecerlilik'].split(".")
        g_yy_mrz = f"{g_parts[2][2:]}{g_parts[1]}{g_parts[0]}"
        c_gecer = calculate_mrz_checksum(g_yy_mrz)
        sex = "M" if ("M" in p['cinsiyet'] or "E" in p['cinsiyet']) else "F"
        
        
        s1 = f"I<TUR{s_no}{c_seri}<{p['tc']}".ljust(30, "<")
        s2 = f"{d_yy_mrz}{c_dogum}{sex}{g_yy_mrz}{c_gecer}TUR".ljust(30, "<")
        s3 = f"{mrz_cleanup(p['soyad']).replace(' ', '<<')}<<{mrz_cleanup(p['ad']).replace(' ', '<<')}".ljust(30, "<")

        curr_y = 5040
        start_x = 770 
        for line in [s1, s2, s3]:
            draw_b.text((start_x, curr_y), line[:30].upper(), fill=mrz_color, font=mrz_f)
            curr_y += 335
            
        
        img_b.save(os.path.join(OUTPUT_DIR, "test_back", f"{i:03d}_back.jpg"), quality=95)

    if i % 100 == 0:
        print(f"Successfully generated {i} pairs of identity images...")

print(f"\n Process completed successfully.")