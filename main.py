import csv
from datetime import datetime
import flet as ft
import requests

# ================= ১. ক্লাউড ও সিস্টেম কনফিগারেশন =================
THINGSPEAK_CHANNEL_ID = "YOUR_CHANNEL_ID"
THINGSPEAK_READ_KEY = "YOUR_READ_API_KEY"

PRIMARY_DARK = "#071E14"
PRIMARY_ACCENT = "#15803D"
EMERALD_BTN = "#10B981"
BG_SURFACE = "#EEFBF3"
CARD_BG = "#FFFFFF"
BORDER_COLOR = "#CBD5E1"
TEXT_MUTED = "#475569"

BENGALI_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")


def parse_num(raw: str, default: float) -> float:
    try:
        cleaned = (raw or "").strip().translate(BENGALI_DIGITS)
        return float(cleaned)
    except ValueError:
        return default


# ================= ২. ফসল, সবজি, ফলমূল, মসলা ও ঔষধি গাছের ডেটাবেস =================
RAW_CROPS_BY_CATEGORY = {
    "দানাদার ফসল": [
        ("বোরো ধান (Boro Rice)", 5.8, 7.0, 65, 30, 50, 45, "৬.৫ টন/হেক্টর"),
        ("আমন ধান (Aman Rice)", 5.5, 6.8, 50, 25, 40, 40, "৫.২ টন/হেক্টর"),
        ("আউশ ধান (Aus Rice)", 5.5, 6.8, 45, 22, 35, 38, "৪.৫ টন/হেক্টর"),
        ("হাইব্রিড ধান (Hybrid Rice)", 5.8, 7.0, 75, 35, 55, 45, "৮.০ টন/হেক্টর"),
        ("সুগন্ধি কালিজিরা ধান (Aromatic Rice)", 5.5, 6.8, 40, 20, 35, 38, "৩.৫ টন/হেক্টর"),
        ("ব্রি ধান-২৮ (BRRI dhan28)", 5.8, 7.0, 60, 28, 45, 42, "৬.০ টন/হেক্টর"),
        ("ব্রি ধান-২৯ (BRRI dhan29)", 5.8, 7.0, 68, 32, 50, 45, "৭.২ টন/হেক্টর"),
        ("ব্রি ধান-৮৯ (BRRI dhan89)", 5.8, 7.0, 70, 32, 52, 45, "৭.৮ টন/হেক্টর"),
        ("বিনা ধান-৭ (Bina dhan7)", 5.5, 6.8, 52, 25, 40, 40, "৫.৫ টন/হেক্টর"),
        ("গম (Wheat)", 6.0, 7.2, 60, 32, 45, 30, "৪.২ টন/হেক্টর"),
        ("ভুট্টা (Maize)", 5.8, 7.2, 80, 38, 60, 32, "৮.৫ টন/হেক্টর"),
        ("খই ভুট্টা (Popcorn Maize)", 5.8, 7.0, 70, 35, 55, 30, "৫.৫ টন/হেক্টর"),
        ("মিষ্টি ভুট্টা (Sweet Corn)", 6.0, 7.0, 75, 35, 55, 34, "১২.০ টন/হেক্টর"),
        ("যব / বার্লি (Barley)", 6.0, 7.5, 45, 25, 35, 25, "৩.২ টন/হেক্টর"),
        ("কাউন (Foxtail Millet)", 5.5, 7.0, 35, 20, 25, 22, "২.৫ টন/হেক্টর"),
        ("চিনা (Proso Millet)", 5.5, 7.0, 35, 20, 25, 22, "২.৪ টন/হেক্টর"),
        ("বাজরা (Pearl Millet)", 5.8, 7.2, 40, 22, 30, 22, "২.৮ টন/হেক্টর"),
        ("জোয়ার (Sorghum)", 5.8, 7.2, 45, 24, 32, 24, "৩.৫ টন/হেক্টর"),
        ("ওটস (Oats)", 6.0, 7.0, 50, 25, 35, 28, "৩.৮ টন/হেক্টর"),
        ("বাকহুইট (Buckwheat)", 5.5, 6.8, 35, 20, 25, 24, "২.০ টন/হেক্টর"),
    ],
    "শাকসবজি": [
        ("আলু (Potato)", 5.2, 6.4, 85, 45, 90, 35, "২৬.০ টন/হেক্টর"),
        ("ডায়মন্ড আলু (Diamond Potato)", 5.2, 6.4, 85, 45, 90, 35, "২৮.০ টন/হেক্টর"),
        ("কার্ডিনাল আলু (Cardinal Potato)", 5.2, 6.4, 85, 45, 90, 35, "২৭.০ টন/হেক্টর"),
        ("মিষ্টি আলু (Sweet Potato)", 5.5, 6.5, 55, 30, 65, 30, "২২.০ টন/হেক্টর"),
        ("টমেটো (Tomato)", 6.0, 6.8, 70, 42, 75, 36, "৩২.০ টন/হেক্টর"),
        ("চেরি টমেটো (Cherry Tomato)", 6.0, 6.8, 65, 40, 70, 35, "২২.০ টন/হেক্টর"),
        ("বেগুন (Brinjal / Eggplant)", 5.8, 6.8, 75, 40, 65, 35, "২৮.০ টন/হেক্টর"),
        ("তাল বেগুন (Round Brinjal)", 5.8, 6.8, 75, 40, 65, 35, "৩০.০ টন/হেক্টর"),
        ("ফুলকপি (Cauliflower)", 6.0, 7.0, 75, 40, 65, 38, "২৫.০ টন/হেক্টর"),
        ("বাঁধাকপি (Cabbage)", 6.0, 7.0, 80, 40, 70, 38, "৩০.০ টন/হেক্টর"),
        ("লাল বাঁধাকপি (Red Cabbage)", 6.0, 7.0, 78, 40, 68, 38, "২৬.০ টন/হেক্টর"),
        ("ব্রোকলি (Broccoli)", 6.0, 6.8, 75, 40, 65, 36, "১৮.০ টন/হেক্টর"),
        ("ক্যাপসিকাম (Capsicum / Bell Pepper)", 6.0, 6.8, 70, 40, 70, 35, "২০.০ টন/হেক্টর"),
        ("শসা (Cucumber)", 6.0, 7.0, 60, 35, 55, 38, "২০.০ টন/হেক্টর"),
        ("ক্ষীরা (Short Cucumber)", 6.0, 7.0, 58, 32, 52, 36, "১৮.০ টন/হেক্টর"),
        ("লাউ (Bottle Gourd)", 6.0, 7.0, 60, 35, 55, 36, "২৫.০ টন/হেক্টর"),
        ("মিষ্টি কুমড়া (Sweet Pumpkin)", 5.8, 6.8, 55, 32, 50, 32, "২৪.০ টন/হেক্টর"),
        ("চালকুমড়া (Ash Gourd / Wax Gourd)", 6.0, 7.0, 55, 32, 50, 34, "২২.০ টন/হেক্টর"),
        ("করলা (Bitter Gourd)", 6.0, 6.8, 60, 35, 55, 35, "১৮.০ টন/হেক্টর"),
        ("উচ্ছে (Small Bitter Gourd)", 6.0, 6.8, 58, 32, 52, 34, "১৫.০ টন/হেক্টর"),
        ("পটল (Pointed Gourd)", 6.0, 7.0, 65, 35, 55, 35, "২০.০ টন/হেক্টর"),
        ("ঝিঙা (Ridge Gourd)", 6.0, 6.8, 58, 32, 50, 34, "১৬.০ টন/হেক্টর"),
        ("চিচিঙ্গা (Snake Gourd)", 6.0, 6.8, 58, 32, 50, 34, "১৭.০ টন/হেক্টর"),
        ("ধুন্দল (Sponge Gourd)", 6.0, 6.8, 55, 30, 48, 34, "১৬.০ টন/হেক্টর"),
        ("কাঁকরোল (Teasle Gourd)", 5.8, 6.8, 60, 35, 55, 35, "১৪.০ টন/হেক্টর"),
        ("ঢেঁড়স (Okra / Lady Finger)", 6.0, 6.8, 60, 32, 50, 34, "১৬.০ টন/হেক্টর"),
        ("শিম (Country Bean)", 6.0, 7.0, 30, 35, 45, 32, "১৫.০ টন/হেক্টর"),
        ("বরবটি (Yardlong Bean)", 6.0, 6.8, 32, 35, 45, 32, "১৪.০ টন/হেক্টর"),
        ("মটরশুঁটি (Garden Pea)", 6.0, 7.0, 28, 35, 42, 30, "১২.০ টন/হেক্টর"),
        ("ফ্রেঞ্চ বিন / ঝাড় শিম (French Bean)", 6.0, 6.8, 35, 35, 45, 32, "১৩.০ টন/হেক্টর"),
        ("মুলা (Radish)", 6.0, 7.0, 65, 35, 60, 35, "২৮.০ টন/হেক্টর"),
        ("গাজর (Carrot)", 6.0, 6.8, 60, 38, 70, 34, "২২.০ টন/হেক্টর"),
        ("শালগম (Turnip)", 6.0, 7.0, 60, 35, 60, 34, "২০.০ টন/হেক্টর"),
        ("বিট (Beetroot)", 6.0, 7.2, 62, 36, 68, 34, "১৮.০ টন/হেক্টর"),
        ("ওলকপি (Kohlrabi)", 6.0, 7.0, 65, 35, 60, 35, "২২.০ টন/হেক্টর"),
        ("লাল শাক (Red Amaranth)", 6.0, 7.0, 55, 25, 40, 38, "১২.০ টন/হেক্টর"),
        ("পালং শাক (Spinach)", 6.0, 7.0, 60, 28, 45, 38, "১৪.০ টন/হেক্টর"),
        ("পুঁই শাক (Malabar Spinach)", 5.8, 7.0, 60, 30, 48, 38, "২৫.০ টন/হেক্টর"),
        ("কলমি শাক (Water Spinach)", 5.8, 7.0, 55, 25, 40, 42, "২০.০ টন/হেক্টর"),
        ("ডাটা শাক (Stem Amaranth)", 6.0, 7.0, 60, 28, 45, 36, "২২.০ টন/হেক্টর"),
        ("পাট শাক (Jute Leaf)", 5.8, 7.0, 50, 22, 38, 36, "১০.০ টন/হেক্টর"),
        ("লাউ শাক (Bottle Gourd Leaf)", 6.0, 7.0, 58, 30, 48, 36, "১৮.০ টন/হেক্টর"),
        ("মুলা শাক (Radish Leaf)", 6.0, 7.0, 55, 25, 42, 35, "১৪.০ টন/হেক্টর"),
        ("সরিষা শাক (Mustard Greens)", 6.0, 7.0, 52, 25, 40, 34, "১২.০ টন/হেক্টর"),
        ("বথুয়া শাক (Bathua Greens)", 6.0, 7.2, 45, 22, 35, 32, "১০.০ টন/হেক্টর"),
        ("হেলেঞ্চা শাক (Hingcha Greens)", 5.8, 7.0, 45, 20, 35, 42, "১১.০ টন/হেক্টর"),
        ("কচু / মুখীকচু (Taro / Eddoe)", 5.5, 6.8, 65, 35, 65, 38, "২০.০ টন/হেক্টর"),
        ("পানি কচু ও কচুর লতি (Swamp Taro)", 5.5, 6.8, 65, 35, 65, 45, "২৪.০ টন/হেক্টর"),
        ("ওল কচু (Elephant Foot Yam)", 5.8, 6.8, 70, 38, 75, 35, "২৮.০ টন/হেক্টর"),
        ("মান কচু (Giant Taro)", 5.8, 6.8, 68, 35, 70, 36, "২৫.০ টন/হেক্টর"),
        ("সজনে ডাটা (Drumstick / Moringa)", 6.0, 7.5, 50, 30, 50, 28, "১৮.০ টন/হেক্টর"),
        ("কাঁচকলা (Plantain / Green Banana)", 6.0, 7.2, 85, 40, 90, 40, "৩০.০ টন/হেক্টর"),
        ("পেঁপে সবজি (Green Papaya)", 6.0, 7.0, 75, 40, 80, 36, "৩৮.০ টন/হেক্টর"),
        ("লেটুস (Lettuce)", 6.0, 6.8, 55, 28, 45, 36, "১৫.০ টন/হেক্টর"),
        ("চাইনিজ ক্যাবেজ (Chinese Cabbage)", 6.0, 7.0, 70, 35, 60, 36, "২৪.০ টন/হেক্টর"),
        ("স্কোয়াশ (Zucchini / Squash)", 6.0, 6.8, 62, 35, 55, 35, "২২.০ টন/হেক্টর"),
        ("মাশরুম কম্পোস্ট বেড (Mushroom)", 6.2, 7.2, 40, 25, 35, 65, "১০.০ টন/হেক্টর"),
    ],
    "ফলমূল": [
        ("আম — সাধারণ (Mango)", 5.5, 7.0, 65, 35, 70, 30, "১৫.০ টন/হেক্টর"),
        ("হিমসাগর আম (Himsagar Mango)", 5.5, 7.0, 65, 35, 72, 30, "১৪.০ টন/হেক্টর"),
        ("ফজলি আম (Fazli Mango)", 5.5, 7.0, 68, 35, 75, 30, "১৬.০ টন/হেক্টর"),
        ("ল্যাংড়া আম (Langra Mango)", 5.5, 7.0, 65, 35, 70, 30, "১৪.৫ টন/হেক্টর"),
        ("আম্রপালি আম (Amrapali Mango)", 5.5, 7.0, 65, 35, 72, 30, "১৫.৫ টন/হেক্টর"),
        ("হাড়িভাঙা আম (Haribhanga Mango)", 5.5, 6.8, 66, 35, 72, 32, "১৬.০ টন/হেক্টর"),
        ("গোপালভোগ আম (Gopalbhog Mango)", 5.5, 7.0, 64, 34, 70, 30, "১৩.৫ টন/হেক্টর"),
        ("কাঁঠাল (Jackfruit)", 5.5, 6.8, 60, 30, 65, 30, "২২.০ টন/হেক্টর"),
        ("লিচু (Litchi)", 5.5, 6.8, 65, 35, 70, 32, "১২.০ টন/হেক্টর"),
        ("চায়না-৩ লিচু (China-3 Litchi)", 5.5, 6.8, 68, 36, 72, 32, "১৩.০ টন/হেক্টর"),
        ("বোম্বাই লিচু (Bombai Litchi)", 5.5, 6.8, 65, 35, 70, 32, "১২.৫ টন/হেক্টর"),
        ("কলা — সাগর (Sagar Banana)", 6.0, 7.2, 85, 40, 95, 42, "৩৫.০ টন/হেক্টর"),
        ("সবরি কলা (Sabri Banana)", 6.0, 7.2, 82, 38, 90, 40, "৩০.০ টন/হেক্টর"),
        ("চম্পা কলা (Champa Banana)", 5.8, 7.2, 80, 38, 88, 40, "৩২.০ টন/হেক্টর"),
        ("পেঁপে — পাকা (Ripe Papaya)", 6.0, 7.0, 75, 40, 80, 36, "৪০.০ টন/হেক্টর"),
        ("পেয়ারা (Guava)", 5.5, 7.2, 65, 35, 65, 32, "২০.০ টন/হেক্টর"),
        ("থাই পেয়ারা (Thai Guava)", 5.5, 7.2, 68, 36, 68, 32, "২৪.০ টন/হেক্টর"),
        ("আনারস (Pineapple)", 4.8, 5.8, 70, 30, 80, 34, "২৮.০ টন/হেক্টর"),
        ("জায়ান্ট কিউ আনারস (Giant Kew Pineapple)", 4.8, 5.8, 72, 32, 82, 34, "৩০.০ টন/হেক্টর"),
        ("তরমুজ (Watermelon)", 5.8, 6.8, 65, 38, 70, 34, "৩০.০ টন/হেক্টর"),
        ("বাঙ্গি (Muskmelon)", 6.0, 7.0, 60, 35, 65, 32, "২২.০ টন/হেক্টর"),
        ("ড্রাগন ফল (Dragon Fruit)", 5.5, 6.8, 60, 40, 75, 28, "১৮.০ টন/হেক্টর"),
        ("মাল্টা (Sweet Orange / Malta)", 5.5, 6.8, 65, 35, 65, 32, "১৬.০ টন/হেক্টর"),
        ("কমলা (Mandarin Orange)", 5.5, 6.5, 65, 35, 65, 32, "১৪.০ টন/হেক্টর"),
        ("কাগজি লেবু (Kagzi Lemon)", 5.5, 6.8, 60, 32, 60, 32, "১৫.০ টন/হেক্টর"),
        ("জাম্বুরা / বাতাবি লেবু (Pomelo)", 5.5, 6.8, 60, 32, 62, 32, "১৮.০ টন/হেক্টর"),
        ("বরই / আপেল কুল (Apple Kul / Jujube)", 6.0, 7.5, 55, 30, 60, 28, "১৫.০ টন/হেক্টর"),
        ("বাউ কুল (BAU Kul)", 6.0, 7.5, 58, 32, 62, 28, "১৬.০ টন/হেক্টর"),
        ("নারিকেল (Coconut)", 5.5, 7.5, 65, 35, 85, 35, "১০,০০০ টি/হেক্টর"),
        ("সুপারি (Betel Nut / Areca Nut)", 5.5, 7.0, 60, 30, 70, 35, "৪.৫ টন/হেক্টর"),
        ("তাল (Palmyra Palm)", 5.5, 7.5, 50, 25, 60, 30, "১৫.০ টন/হেক্টর"),
        ("খেজুর (Date Palm)", 6.0, 7.8, 55, 30, 65, 26, "১২.০ টন/হেক্টর"),
        ("কালোজাম (Blackberry / Jamun)", 5.5, 7.0, 50, 25, 55, 30, "১০.০ টন/হেক্টর"),
        ("জামরুল (Wax Apple)", 5.5, 6.8, 55, 30, 60, 32, "১৪.০ টন/হেক্টর"),
        ("আমড়া (Hog Plum)", 5.5, 7.0, 55, 28, 58, 30, "১৬.০ টন/হেক্টর"),
        ("জলপাই (Indian Olive)", 5.5, 7.0, 52, 28, 55, 30, "১৪.০ টন/হেক্টর"),
        ("কামরাঙা (Star Fruit)", 5.5, 6.8, 55, 28, 58, 32, "১৫.০ টন/হেক্টর"),
        ("আতা ও শরিফা (Custard Apple)", 6.0, 7.2, 55, 30, 60, 28, "১২.০ টন/হেক্টর"),
        ("ডালিম / বেদানা (Pomegranate)", 6.0, 7.5, 60, 35, 65, 28, "১৪.০ টন/হেক্টর"),
        ("সফেদা (Sapodilla)", 6.0, 7.5, 58, 30, 62, 30, "১৫.০ টন/হেক্টর"),
        ("লটকন (Burmese Grape)", 5.2, 6.5, 55, 30, 60, 34, "১২.০ টন/হেক্টর"),
        ("বেল (Wood Apple / Bael)", 6.0, 7.8, 50, 25, 55, 26, "১৪.০ টন/হেক্টর"),
        ("কদবেল (Elephant Apple)", 6.0, 7.5, 48, 25, 52, 26, "১২.০ টন/হেক্টর"),
        ("তেঁতুল (Tamarind)", 5.5, 7.5, 45, 25, 50, 26, "১০.০ টন/হেক্টর"),
        ("স্ট্রবেরি (Strawberry)", 5.5, 6.5, 65, 40, 70, 35, "১২.০ টন/হেক্টর"),
        ("আঙুর (Grapes)", 6.0, 7.0, 65, 38, 72, 30, "১৪.০ টন/হেক্টর"),
        ("রাম্বুটান (Rambutan)", 5.0, 6.5, 62, 35, 68, 35, "১০.০ টন/হেক্টর"),
        ("প্যাশন ফল (Passion Fruit)", 5.5, 6.8, 60, 35, 65, 32, "১৪.০ টন/হেক্টর"),
    ],
    "মসলা জাতীয়": [
        ("পেঁয়াজ (Onion)", 6.0, 7.0, 65, 40, 65, 32, "১৪.০ টন/হেক্টর"),
        ("তাহেরপুরী পেঁয়াজ (Taherpuri Onion)", 6.0, 7.0, 65, 40, 65, 32, "১৩.৫ টন/হেক্টর"),
        ("মুড়িকাটা পেঁয়াজ (Set Onion)", 6.0, 7.0, 68, 42, 68, 34, "১৫.০ টন/হেক্টর"),
        ("রসুন (Garlic)", 6.0, 7.0, 65, 40, 65, 30, "১০.০ টন/হেক্টর"),
        ("কাঁচা মরিচ (Green Chili)", 5.8, 6.8, 65, 38, 60, 32, "১১.০ টন/হেক্টর"),
        ("বগুড়ার মরিচ (Bogura Chili)", 5.8, 6.8, 65, 38, 60, 32, "১০.৫ টন/হেক্টর"),
        ("নাগা মরিচ / বোম্বাই মরিচ (Naga Chili)", 5.5, 6.5, 62, 36, 58, 34, "৮.০ টন/হেক্টর"),
        ("আদা (Ginger)", 5.5, 6.5, 70, 40, 75, 35, "১৮.০ টন/হেক্টর"),
        ("হলুদ (Turmeric)", 5.5, 6.5, 70, 40, 75, 35, "২০.০ টন/হেক্টর"),
        ("ধনিয়া (Coriander)", 6.0, 7.0, 45, 25, 35, 28, "২.০ টন/হেক্টর"),
        ("বিলাতি ধনিয়া (Culantro)", 5.8, 6.8, 50, 28, 40, 32, "৮.০ টন/হেক্টর"),
        ("জিরা (Cumin)", 6.2, 7.5, 40, 25, 35, 24, "১.২ টন/হেক্টর"),
        ("কালোজিরা (Black Cumin / Nigella)", 6.0, 7.2, 42, 25, 35, 25, "১.৪ টন/হেক্টর"),
        ("মেথি (Fenugreek)", 6.0, 7.2, 35, 28, 35, 25, "১.৬ টন/হেক্টর"),
        ("মৌরি (Fennel)", 6.0, 7.2, 42, 25, 35, 25, "১.৫ টন/হেক্টর"),
        ("তেজপাতা (Bay Leaf)", 5.5, 6.8, 55, 28, 45, 32, "৬.০ টন/হেক্টর"),
        ("দারুচিনি (Cinnamon)", 5.5, 6.8, 55, 28, 48, 32, "৩.৫ টন/হেক্টর"),
        ("এলাচ (Cardamom)", 5.2, 6.5, 60, 35, 60, 36, "১.৫ টন/হেক্টর"),
        ("গোলমরিচ (Black Pepper)", 5.5, 6.5, 62, 35, 65, 35, "২.৫ টন/হেক্টর"),
        ("পান (Betel Leaf)", 5.8, 6.8, 70, 35, 65, 38, "১৫.০ টন/হেক্টর"),
        ("পুদিনা পাতা (Mint)", 6.0, 7.0, 55, 28, 45, 36, "১০.০ টন/হেক্টর"),
        ("লেমন গ্রাস (Lemon Grass)", 5.8, 7.0, 50, 25, 40, 32, "১২.০ টন/হেক্টর"),
    ],
    "ডাল ও তেলবীজ": [
        ("মসুর ডাল (Lentil)", 6.0, 7.5, 20, 30, 35, 24, "১.৬ টন/হেক্টর"),
        ("বারি মসুর-৮ (BARI Masur-8)", 6.0, 7.5, 22, 32, 36, 24, "১.৯ টন/হেক্টর"),
        ("মুগ ডাল (Mungbean)", 6.2, 7.2, 20, 28, 32, 25, "১.৫ টন/হেক্টর"),
        ("মাষকলাই (Black Gram)", 6.0, 7.2, 20, 28, 32, 25, "১.৫ টন/হেক্টর"),
        ("ছোলা (Chickpea)", 6.0, 7.5, 20, 30, 30, 22, "১.৭ টন/হেক্টর"),
        ("খেসারি ডাল (Grass Pea)", 5.8, 7.2, 18, 25, 28, 25, "১.৬ টন/হেক্টর"),
        ("অড়হর ডাল (Pigeon Pea)", 5.8, 7.2, 22, 28, 32, 24, "১.৮ টন/হেক্টর"),
        ("ফেলন ডাল (Cowpea)", 5.8, 7.0, 22, 28, 32, 25, "১.৫ টন/হেক্টর"),
        ("সরিষা — টরি-৭ (Mustard Tori-7)", 6.0, 7.2, 55, 30, 40, 28, "১.৬ টন/হেক্টর"),
        ("বারি সরিষা-১৪ (BARI Sarisha-14)", 6.0, 7.2, 58, 32, 42, 28, "১.৯ টন/হেক্টর"),
        ("রাই সরিষা (Indian Mustard)", 6.0, 7.2, 58, 32, 42, 28, "১.৮ টন/হেক্টর"),
        ("তিল (Sesame)", 5.8, 7.2, 45, 25, 35, 25, "১.৪ টন/হেক্টর"),
        ("তিসি (Linseed / Flax)", 6.0, 7.2, 42, 25, 32, 25, "১.২ টন/হেক্টর"),
        ("সূর্যমুখী (Sunflower)", 6.0, 7.5, 50, 30, 40, 28, "২.২ টন/হেক্টর"),
        ("সয়াবিন (Soybean)", 6.0, 7.0, 25, 35, 45, 28, "২.১ টন/হেক্টর"),
        ("চিনাবাদাম (Groundnut)", 5.8, 6.8, 25, 35, 45, 25, "২.৪ টন/হেক্টর"),
        ("কুসুম ফুল (Safflower)", 6.0, 7.5, 45, 25, 35, 24, "১.৫ টন/হেক্টর"),
        ("রেড়ি / ভেরেন্ডা (Castor)", 5.8, 7.5, 45, 25, 35, 24, "১.৮ টন/হেক্টর"),
    ],
    "অর্থকরী ফসল": [
        ("তোষা পাট (Tossa Jute)", 5.8, 7.0, 55, 20, 45, 35, "৩.২ টন/হেক্টর"),
        ("দেশি পাট (White Jute)", 5.5, 7.0, 52, 20, 42, 38, "২.৮ টন/হেক্টর"),
        ("কেনাফ (Kenaf)", 5.5, 7.0, 52, 20, 42, 36, "৩.০ টন/হেক্টর"),
        ("মেস্তা (Mesta)", 5.5, 7.0, 50, 20, 40, 35, "২.৭ টন/হেক্টর"),
        ("আখ (Sugarcane)", 6.0, 7.5, 85, 45, 75, 40, "৮৫.০ টন/হেক্টর"),
        ("চা (Tea)", 4.5, 5.5, 70, 25, 50, 40, "২.৫ টন/হেক্টর"),
        ("কফি (Coffee)", 5.0, 6.2, 65, 30, 60, 35, "১.৮ টন/হেক্টর"),
        ("আমেরিকান তুলা (Upland Cotton)", 6.0, 7.5, 65, 35, 55, 30, "৩.৫ টন/হেক্টর"),
        ("পাহাড়ি তুলা (Hill Cotton)", 5.5, 6.8, 60, 30, 50, 30, "২.৮ টন/হেক্টর"),
        ("রাবার (Rubber)", 4.8, 6.0, 60, 30, 55, 35, "২.২ টন/হেক্টর"),
        ("তামাক (Tobacco)", 5.5, 6.5, 65, 35, 70, 30, "২.৪ টন/হেক্টর"),
        ("তুঁত গাছ / রেশম (Mulberry)", 6.0, 7.0, 65, 30, 50, 34, "২০.০ টন পাতা"),
        ("আগর গাছ (Agarwood)", 5.0, 6.5, 50, 25, 45, 32, "বনজ অর্থকরী"),
        ("বাঁশ বাগান (Bamboo)", 5.5, 7.0, 55, 25, 50, 34, "৩০.০ টন/হেক্টর"),
        ("বেত বাগান (Rattan / Cane)", 5.5, 6.8, 50, 25, 45, 40, "১২.০ টন/হেক্টর"),
    ],
    "ফুল ও বাগান": [
        ("গোলাপ (Rose)", 5.8, 6.8, 65, 40, 65, 34, "৩,০০,০০০ স্টিক"),
        ("গাঁদা ফুল (Marigold)", 6.0, 7.0, 55, 32, 50, 32, "১৮.০ টন/হেক্টর"),
        ("রজনীগন্ধা (Tuberose)", 6.0, 7.2, 65, 38, 60, 34, "২,৫০,০০০ স্টিক"),
        ("গ্ল্যাডিওলাস (Gladiolus)", 6.0, 7.0, 65, 40, 65, 34, "২,০০,০০০ স্টিক"),
        ("জারবেরা (Gerbera)", 5.8, 6.5, 68, 42, 70, 35, "২,৮০,০০০ স্টিক"),
        ("চন্দ্রমল্লিকা (Chrysanthemum)", 6.0, 6.8, 60, 35, 58, 33, "১৫.০ টন/হেক্টর"),
        ("বেলি ফুল (Arabian Jasmine)", 5.8, 7.0, 55, 30, 50, 32, "৮.০ টন/হেক্টর"),
        ("জুঁই ও চামেলি (Jasmine)", 5.8, 7.0, 55, 30, 50, 32, "৭.৫ টন/হেক্টর"),
        ("জবা (Hibiscus)", 5.8, 6.8, 55, 30, 55, 32, "বাগান ফসল"),
        ("অর্কিড (Orchid)", 5.2, 6.2, 50, 35, 55, 40, "গ্রিনহাউস ফসল"),
        ("সূর্যমুখী বাগান (Ornamental Sunflower)", 6.0, 7.2, 50, 30, 40, 30, "১,৫০,০০০ স্টিক"),
        ("ডালিয়া (Dahlia)", 6.0, 6.8, 58, 35, 55, 33, "শীতকালীন ফুল"),
    ],
    "ঔষধি ও পশুখাদ্য": [
        ("ঘৃতকুমারী / অ্যালোভেরা (Aloe Vera)", 6.0, 7.5, 50, 30, 55, 25, "৪৫.০ টন/হেক্টর"),
        ("তুলসী (Holy Basil / Tulsi)", 6.0, 7.2, 48, 25, 40, 30, "১০.০ টন/হেক্টর"),
        ("নিম গাছ (Neem)", 6.0, 7.8, 45, 25, 45, 26, "বনজ ও ঔষধি"),
        ("অর্জুন গাছ (Arjuna)", 5.8, 7.2, 48, 25, 45, 30, "ছাল ও ঔষধি"),
        ("বাসক (Malabar Nut / Vasaka)", 5.8, 7.2, 48, 25, 42, 30, "১২.০ টন/হেক্টর"),
        ("কালোমেঘ (Kalmegh)", 5.8, 7.0, 45, 25, 40, 30, "৪.০ টন/হেক্টর"),
        ("অশ্বগন্ধা (Ashwagandha)", 6.2, 7.8, 45, 25, 40, 24, "১.৫ টন/হেক্টর"),
        ("শতমূলী (Shatavari)", 6.0, 7.2, 50, 28, 45, 28, "৮.০ টন/হেক্টর"),
        ("থানকুনি (Gotu Kola)", 5.5, 6.8, 50, 25, 40, 40, "১০.০ টন/হেক্টর"),
        ("হরীতকী ও বহেড়া (Myrobalan)", 5.5, 7.0, 45, 25, 45, 28, "ফল ও ঔষধি"),
        ("আমলকী (Indian Gooseberry / Amla)", 5.8, 7.5, 52, 28, 52, 28, "১৪.০ টন/হেক্টর"),
        ("নেপিয়ার ঘাস (Napier Fodder Grass)", 5.8, 7.2, 75, 30, 55, 36, "১২০.০ টন/হেক্টর"),
        ("পাড়া ঘাস (Para Grass)", 5.5, 7.2, 70, 28, 50, 42, "১০০.০ টন/হেক্টর"),
        ("জার্মান ঘাস (German Grass)", 5.5, 7.2, 70, 28, 50, 42, "১১০.০ টন/হেক্টর"),
        ("ধইঞ্চা — সবুজ সার (Dhaincha)", 5.5, 7.5, 20, 25, 30, 34, "জৈব সার ফসল"),
    ],
}

CROP_STANDARDS = {}
for category, items in RAW_CROPS_BY_CATEGORY.items():
    for name, ph_min, ph_max, n, p, k, m, yld in items:
        CROP_STANDARDS[name] = {
            "cat": category,
            "ph": (ph_min, ph_max),
            "N": n,
            "P": p,
            "K": k,
            "M": m,
            "yield": yld,
        }

state = {"ph": 7.0, "n": 20.0, "p": 10.0, "k": 45.0, "m": 15.0, "ec": 320.0}

gps_points = [
    {"zone": "উত্তর কোণা (Zone A)", "lat": 23.8612, "lon": 90.0014, "ph": 5.3, "n": 24, "status": "অম্লীয়/ঘাটতি", "color": "#EF4444"},
    {"zone": "মাঝের জমি (Zone B)", "lat": 23.8615, "lon": 90.0018, "ph": 6.4, "n": 58, "status": "উর্বর মাটি", "color": "#10B981"},
    {"zone": "দক্ষিণ কোণা (Zone C)", "lat": 23.8610, "lon": 90.0021, "ph": 5.9, "n": 42, "status": "মাঝারি", "color": "#F59E0B"},
]


def main(flet_page: ft.Page):
    page = flet_page
    page.title = "মাটির ডাক্তার — Smart Soil Doctor"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.bgcolor = BG_SURFACE

    all_categories = ["সব ক্যাটাগরি (All)"] + list(RAW_CROPS_BY_CATEGORY.keys())

    crop_dropdown = ft.Dropdown(
        label="ফসল / সবজি / ফল নির্বাচন করুন",
        options=[ft.dropdown.Option(c) for c in CROP_STANDARDS.keys()],
        value="বোরো ধান (Boro Rice)",
        bgcolor=CARD_BG,
        border_color=BORDER_COLOR,
        border_radius=10,
        expand=True,
    )

    def update_crop_list(e=None):
        selected_cat = category_dropdown.value
        query = (crop_search.value or "").strip().lower()
        filtered = [
            name
            for name, info in CROP_STANDARDS.items()
            if ((selected_cat == "সব ক্যাটাগরি (All)") or (info["cat"] == selected_cat))
            and ((query in name.lower()) or (query in info["cat"].lower()))
        ]
        if filtered:
            crop_dropdown.options = [ft.dropdown.Option(c) for c in filtered]
            if crop_dropdown.value not in filtered:
                crop_dropdown.value = filtered[0]
        else:
            crop_dropdown.options = [ft.dropdown.Option("কোনো ফসল পাওয়া যায়নি")]
            crop_dropdown.value = "কোনো ফসল পাওয়া যায়নি"
        if crop_dropdown.page:
            crop_dropdown.update()

    category_dropdown = ft.Dropdown(
        label="📂 ফসলের ক্যাটাগরি বেছে নিন",
        options=[ft.dropdown.Option(cat) for cat in all_categories],
        value="সব ক্যাটাগরি (All)",
        on_select=update_crop_list,
        bgcolor="#ECFDF5",
        border_color=EMERALD_BTN,
        border_radius=10,
        expand=True,
    )

    crop_search = ft.TextField(
        label="🔍 ফসল বা ফলের নাম লিখুন (যেমন: আম, আলু, গোলাপ, ধান)",
        on_change=update_crop_list,
        bgcolor=CARD_BG,
        border_color=EMERALD_BTN,
        border_radius=10,
        text_size=13,
    )

    land_area = ft.TextField(
        label="জমির পরিমাণ (শতাংশ)",
        value="10",
        keyboard_type=ft.KeyboardType.NUMBER,
        bgcolor=CARD_BG,
        border_color=BORDER_COLOR,
        border_radius=10,
    )

    land_length_in = ft.TextField(
        label="জমির দৈর্ঘ্য (ফুট)",
        value="66",
        keyboard_type=ft.KeyboardType.NUMBER,
        expand=True,
        bgcolor=CARD_BG,
        border_color=BORDER_COLOR,
        border_radius=10,
    )
    land_width_in = ft.TextField(
        label="জমির প্রস্থ (ফুট)",
        value="66",
        keyboard_type=ft.KeyboardType.NUMBER,
        expand=True,
        bgcolor=CARD_BG,
        border_color=BORDER_COLOR,
        border_radius=10,
    )
    land_measure_result = ft.Column()

    def make_metric_input(label, val):
        return ft.TextField(
            label=label,
            value=str(val),
            expand=True,
            bgcolor=CARD_BG,
            border_color=BORDER_COLOR,
            border_radius=10,
            text_size=13,
            content_padding=10,
        )

    ph_in = make_metric_input("pH মাত্রা", state["ph"])
    m_in = make_metric_input("আর্দ্রতা (%)", state["m"])
    ec_in = make_metric_input("EC (µS)", state["ec"])
    n_in = make_metric_input("N (mg/kg)", state["n"])
    p_in = make_metric_input("P (mg/kg)", state["p"])
    k_in = make_metric_input("K (mg/kg)", state["k"])

    zone_in = ft.TextField(
        label="জমির অংশের নাম (যেমন: পূর্ব কোণা)",
        value="পূর্ব কোণা (Zone D)",
        bgcolor=CARD_BG,
        border_color=BORDER_COLOR,
        border_radius=10,
    )
    lat_in = ft.TextField(
        label="Latitude",
        value="23.8618",
        expand=True,
        bgcolor=CARD_BG,
        border_color=BORDER_COLOR,
        border_radius=10,
    )
    lon_in = ft.TextField(
        label="Longitude",
        value="90.0025",
        expand=True,
        bgcolor=CARD_BG,
        border_color=BORDER_COLOR,
        border_radius=10,
    )

    export_msg = ft.Text("", size=12, color=PRIMARY_ACCENT, weight=ft.FontWeight.BOLD)
    status_badge = ft.Text(
        f"● অফলাইন BLE সক্রিয় ({len(CROP_STANDARDS)}+ ফসল)",
        color="#A7F3D0",
        size=11,
        weight=ft.FontWeight.W_600,
    )
    last_sync_txt = ft.Text(
        f"আপডেট: {datetime.now().strftime('%I:%M %p')}",
        color="#CBD5E1",
        size=11,
    )

    current_tab_index = 0
    tab_content_area = ft.Column(scroll=ft.ScrollMode.AUTO, spacing=12, expand=True)

    animated_switcher = ft.AnimatedSwitcher(
        content=tab_content_area,
        transition=ft.AnimatedSwitcherTransition.FADE,
        duration=200,
        reverse_duration=120,
        expand=True,
    )

    def calculate_land_area(e=None):
        length_ft = parse_num(land_length_in.value, -1)
        width_ft = parse_num(land_width_in.value, -1)
        if length_ft <= 0 or width_ft <= 0:
            land_measure_result.controls = [
                ft.Text("⚠️ দয়া করে দৈর্ঘ্য ও প্রস্থের ঘরে ০-এর বেশি সঠিক সংখ্যা দিন।", color="#DC2626")
            ]
            land_measure_result.update()
            return

        area_sqft = length_ft * width_ft
        decimals = round(area_sqft / 435.6, 2)
        bigha = round(decimals / 33.0, 2)
        katha = round(area_sqft / 720.0, 2)

        def apply_to_rx(ev):
            land_area.value = str(decimals)
            switch_tab(2)

        land_measure_result.controls = [
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text("📐 জমির পরিমাপের ফলাফল", size=14, weight=ft.FontWeight.BOLD, color=PRIMARY_DARK),
                        ft.Divider(),
                        ft.Row(
                            [
                                ft.Container(
                                    content=ft.Column(
                                        [
                                            ft.Text("মোট শতাংশ", size=11, color=TEXT_MUTED),
                                            ft.Text(f"{decimals} শতাংশ", size=17, weight=ft.FontWeight.BOLD, color="#15803D"),
                                        ]
                                    ),
                                    expand=True,
                                    padding=10,
                                    bgcolor="#F0FDF4",
                                    border_radius=8,
                                ),
                                ft.Container(
                                    content=ft.Column(
                                        [
                                            ft.Text("মোট বিঘা", size=11, color=TEXT_MUTED),
                                            ft.Text(f"{bigha} বিঘা", size=17, weight=ft.FontWeight.BOLD, color="#0369A1"),
                                        ]
                                    ),
                                    expand=True,
                                    padding=10,
                                    bgcolor="#F0F9FF",
                                    border_radius=8,
                                ),
                            ],
                            spacing=8,
                        ),
                        ft.Text(f"• মোট কাঠা: {katha} কাঠা | ক্ষেত্রফল: {int(area_sqft)} বর্গফুট", size=12, color=TEXT_MUTED),
                        ft.Button(
                            "✅ এই মাপ প্রেসক্রিপশনে ব্যবহার করুন",
                            on_click=apply_to_rx,
                            bgcolor=EMERALD_BTN,
                            color="white",
                            height=42,
                        ),
                    ],
                    spacing=8,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
                padding=14,
                bgcolor=CARD_BG,
                border_radius=12,
                border=ft.Border.all(1.5, EMERALD_BTN),
            )
        ]
        land_measure_result.update()

    def sync_cloud(e):
        status_badge.value = "● ক্লাউড সিঙ্ক হচ্ছে..."
        page.update()
        try:
            url = f"https://api.thingspeak.com/channels/{THINGSPEAK_CHANNEL_ID}/feeds/last.json?api_key={THINGSPEAK_READ_KEY}"
            res = requests.get(url, timeout=5).json()
            ph_in.value = str(res.get("field1", state["ph"]))
            n_in.value = str(res.get("field2", state["n"]))
            p_in.value = str(res.get("field3", state["p"]))
            k_in.value = str(res.get("field4", state["k"]))
            m_in.value = str(res.get("field5", state["m"]))
            ec_in.value = str(res.get("field7", state["ec"]))
            status_badge.value = "● গ্লোবাল ক্লাউড সিঙ্ক সম্পন্ন (Live)"
            last_sync_txt.value = f"আপডেট: {datetime.now().strftime('%I:%M %p')}"
        except Exception:
            status_badge.value = f"● অফলাইন মোড ({len(CROP_STANDARDS)}+ ফসল)"
            last_sync_txt.value = f"আপডেট: {datetime.now().strftime('%I:%M %p')}"
        render_tab(current_tab_index)

    def stat_card(title, value, unit, status, color_hex):
        return ft.Container(
            content=ft.Column(
                [
                    ft.Text(title, size=11, color=TEXT_MUTED, weight=ft.FontWeight.W_600, max_lines=1),
                    ft.Row(
                        [
                            ft.Text(str(value), size=16, weight=ft.FontWeight.BOLD, color="#0F172A"),
                            ft.Text(unit, size=10, color=TEXT_MUTED),
                        ],
                        spacing=2,
                        vertical_alignment=ft.CrossAxisAlignment.END,
                    ),
                    ft.Container(
                        content=ft.Text(status, size=9, color=color_hex, weight=ft.FontWeight.BOLD, max_lines=1),
                        bgcolor=f"{color_hex}18",
                        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                        border_radius=5,
                    ),
                ],
                spacing=4,
            ),
            expand=True,
            padding=10,
            bgcolor=CARD_BG,
            border_radius=12,
            border=ft.Border.all(1.2, BORDER_COLOR),
        )

    def home_tile(title, icon_data, tab_idx, accent_color="#15803D", variant="emerald"):
        palettes = {
            "emerald": (["#22C55E", "#6EE7B7", "#ECFDF5"], "#064E3B"),
            "mint": (["#4ADE80", "#BBF7D0", "#F0FDF4"], "#14532D"),
            "teal": (["#2DD4BF", "#99F6E4", "#F0FDFA"], "#134E4A"),
        }
        colors, border_hex = palettes.get(variant, palettes["emerald"])
        return ft.Container(
            content=ft.Stack(
                [
                    ft.Container(
                        gradient=ft.LinearGradient(
                            begin=ft.Alignment(0, -1),
                            end=ft.Alignment(0, 1),
                            colors=colors,
                        ),
                        border_radius=14,
                    ),
                    ft.Container(
                        content=ft.Row(
                            [
                                ft.Container(
                                    content=ft.Icon(icon_data, size=18, color=accent_color),
                                    bgcolor=f"{accent_color}16",
                                    padding=6,
                                    border_radius=10,
                                ),
                                ft.Text(
                                    title,
                                    size=14,
                                    weight=ft.FontWeight.BOLD,
                                    color="#0F172A",
                                    max_lines=1,
                                ),
                            ],
                            spacing=7,
                            alignment=ft.MainAxisAlignment.CENTER,
                        ),
                        bgcolor="rgba(255, 255, 255, 0.94)",
                        padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                        border_radius=20,
                        shadow=ft.BoxShadow(
                            spread_radius=0,
                            blur_radius=8,
                            color="rgba(6, 78, 59, 0.14)",
                            offset=ft.Offset(0, 3),
                        ),
                        alignment=ft.Alignment(0, 0),
                    ),
                ]
            ),
            height=116,
            expand=True,
            border_radius=14,
            border=ft.Border.all(1.8, border_hex),
            on_click=lambda _, idx=tab_idx: switch_tab(idx),
        )

    def build_home_grid():
        ph_val = parse_num(ph_in.value, 7.0)
        m_val = parse_num(m_in.value, 15.0)
        crop_short = (crop_dropdown.value or "বোরো ধান").split(" (")[0]

        quick_strip = ft.Container(
            content=ft.Row(
                [
                    ft.Text(f"🌱 {crop_short}", size=11, weight=ft.FontWeight.BOLD, color="#065F46"),
                    ft.Text(f"pH: {ph_val}", size=11, weight=ft.FontWeight.BOLD, color="#0F172A"),
                    ft.Text(f"আর্দ্রতা: {m_val}%", size=11, weight=ft.FontWeight.BOLD, color="#0369A1"),
                ],
                alignment=ft.MainAxisAlignment.SPACE_AROUND,
            ),
            bgcolor="#DCFCE7",
            padding=ft.Padding.symmetric(horizontal=10, vertical=7),
            border_radius=10,
            border=ft.Border.all(1, "#86EFAC"),
        )

        sky_tile_style = {
            "gradient": ft.LinearGradient(
                begin=ft.Alignment(0, -1),
                end=ft.Alignment(0, 1),
                colors=["#38BDF8", "#BAE6FD", "#E0F2FE"],
            ),
            "border": ft.Border.all(2, "#0C4A6E"),
            "shadow": ft.BoxShadow(
                spread_radius=0,
                blur_radius=8,
                color="rgba(12, 74, 110, 0.14)",
                offset=ft.Offset(0, 3),
            ),
        }

        def sky_grid_tile(title, icon_data, tab_idx, icon_color="#0C4A6E"):
            return ft.Container(
                content=ft.Container(
                    content=ft.Row(
                        [
                            ft.Container(
                                content=ft.Icon(icon_data, size=18, color=icon_color),
                                bgcolor="rgba(255, 255, 255, 0.72)",
                                padding=6,
                                border_radius=10,
                            ),
                            ft.Text(
                                title,
                                size=26,
                                weight=ft.FontWeight.BOLD,
                                color="#0F172A",
                                max_lines=1,
                            ),
                        ],
                        spacing=7,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    bgcolor="rgba(255, 255, 255, 0.88)",
                    padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                    border_radius=20,
                    alignment=ft.Alignment(0, 0),
                ),
                height=116,
                expand=True,
                border_radius=12,
                on_click=lambda _, idx=tab_idx: switch_tab(idx),
                **sky_tile_style,
            )

        return [
            quick_strip,
            ft.Row(
                [
                    sky_grid_tile("ট্র্যাকার", ft.Icons.SHOW_CHART, 1, "#0369A1"),
                    sky_grid_tile("প্রেসক্রিপশন", ft.Icons.MEDICAL_SERVICES, 2, "#0F766E"),
                ],
                spacing=10,
            ),
            ft.Row(
                [
                    sky_grid_tile("সেচ", ft.Icons.WATER_DROP, 3, "#0284C7"),
                    sky_grid_tile("জমি মাপা", ft.Icons.SQUARE_FOOT, 4, "#0C4A6E"),
                ],
                spacing=10,
            ),
            ft.Row(
                [
                    sky_grid_tile("হিটম্যাপ", ft.Icons.MAP, 5, "#0369A1"),
                    sky_grid_tile("ফলন", ft.Icons.ANALYTICS, 6, "#1D4ED8"),
                ],
                spacing=10,
            ),
            ft.Container(
                content=ft.Row(
                    [
                        ft.Icon(ft.Icons.VERIFIED_USER, size=30, color="#0C4A6E"),
                        ft.Text(
                            "আদর্শ মান",
                            size=26,
                            weight=ft.FontWeight.BOLD,
                            color="#0F172A",
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=8,
                ),
                height=56,
                border_radius=12,
                on_click=lambda _: switch_tab(7),
                **sky_tile_style,
            ),
        ]

    def build_tracker_view():
        ph = parse_num(ph_in.value, 7.0)
        n = parse_num(n_in.value, 20.0)
        p = parse_num(p_in.value, 10.0)
        k = parse_num(k_in.value, 45.0)
        m = parse_num(m_in.value, 15.0)
        ec = parse_num(ec_in.value, 320.0)

        ph_stat = "অম্লীয়" if ph < 5.8 else ("ক্ষারীয়" if ph > 7.2 else "আদর্শ")
        ph_col = "#DC2626" if ph < 5.8 or ph > 7.2 else "#16A34A"

        return [
            ft.Text("লাইভ মৃত্তিকা প্যারামিটার (7-in-1 Probe)", size=14, weight=ft.FontWeight.BOLD, color="#1E293B"),
            ft.Row(
                [
                    stat_card("মাটির pH", ph, "pH", ph_stat, ph_col),
                    stat_card("আর্দ্রতা", m, "%", "সেচ জরুরি" if m < 30 else "স্বাভাবিক", "#D97706" if m < 30 else "#16A34A"),
                    stat_card("লবণাক্ততা", ec, "µS", "নিরাপদ" if ec < 2000 else "বেশি", "#16A34A"),
                ],
                spacing=8,
            ),
            ft.Row(
                [
                    stat_card("নাইট্রোজেন", n, "mg/kg", "ঘাটতি" if n < 50 else "পর্যাপ্ত", "#DC2626" if n < 50 else "#16A34A"),
                    stat_card("ফসফরাস", p, "mg/kg", "ঘাটতি" if p < 25 else "পর্যাপ্ত", "#DC2626" if p < 25 else "#16A34A"),
                    stat_card("পটাশিয়াম", k, "mg/kg", "ঘাটতি" if k < 45 else "পর্যাপ্ত", "#D97706" if k < 45 else "#16A34A"),
                ],
                spacing=8,
            ),
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text("ম্যানুয়াল / ব্লুটুথ ডেটা ইনপুট", size=14, weight=ft.FontWeight.BOLD, color="#0F172A"),
                        ft.Row([ph_in, m_in, ec_in], spacing=8),
                        ft.Row([n_in, p_in, k_in], spacing=8),
                        ft.Button(
                            "ডেটা আপডেট ও প্রেসক্রিপশন দেখুন",
                            on_click=lambda _: switch_tab(2),
                            bgcolor=EMERALD_BTN,
                            color="white",
                            height=44,
                        ),
                    ],
                    spacing=10,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
                padding=14,
                bgcolor=CARD_BG,
                border_radius=12,
                border=ft.Border.all(1.2, BORDER_COLOR),
            ),
        ]

    def build_prescription_view():
        crop = crop_dropdown.value
        selector_box = ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [
                            ft.Text("🩺 ডিজিটাল প্রেসক্রিপশন", size=15, weight=ft.FontWeight.BOLD, color=PRIMARY_ACCENT),
                            ft.Container(
                                content=ft.Text(
                                    CROP_STANDARDS[crop]["cat"] if crop in CROP_STANDARDS else "ফসল",
                                    size=10,
                                    color="white",
                                    weight=ft.FontWeight.BOLD,
                                ),
                                bgcolor=PRIMARY_ACCENT,
                                padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                                border_radius=6,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    category_dropdown,
                    crop_search,
                    crop_dropdown,
                    ft.Row(
                        [
                            ft.Container(content=land_area, expand=True),
                            ft.Button("📐 জমি মাপুন", on_click=lambda _: switch_tab(4), bgcolor="#0284C7", color="white", height=48),
                        ],
                        spacing=8,
                    ),
                    ft.Button(
                        "প্রেসক্রিপশন আপডেট করুন",
                        on_click=lambda _: render_tab(2),
                        bgcolor=PRIMARY_DARK,
                        color="white",
                        height=42,
                    ),
                ],
                spacing=10,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
            padding=14,
            bgcolor=CARD_BG,
            border_radius=12,
            border=ft.Border.all(1.2, BORDER_COLOR),
        )

        if crop not in CROP_STANDARDS:
            return [selector_box, ft.Text("⚠️ অনুগ্রহ করে তালিকা থেকে একটি সঠিক ফসল নির্বাচন করুন।", color="#DC2626")]

        area = max(0.1, parse_num(land_area.value, 10.0))
        ph = parse_num(ph_in.value, 7.0)
        n = parse_num(n_in.value, 20.0)
        p = parse_num(p_in.value, 10.0)
        k = parse_num(k_in.value, 45.0)
        std = CROP_STANDARDS[crop]

        rx_items = []
        if ph < std["ph"][0]:
            lime = round(0.8 * area, 2)
            rx_items.append(("ডলোমাইট চুন", f"{lime} কেজি", f"আদর্শ pH ({std['ph'][0]}-{std['ph'][1]}) আনতে জমি তৈরির ৭ দিন আগে দিন।", "#DC2626"))
        elif ph > std["ph"][1]:
            gyp = round(1.0 * area, 2)
            rx_items.append(("জিপসাম সার", f"{gyp} কেজি", "মাটির অতিরিক্ত ক্ষারত্ব কমাতে প্রয়োগ করুন।", "#D97706"))

        if n < std["N"]:
            urea = round((std["N"] - n) * 0.045 * area, 2)
            rx_items.append(("ইউরিয়া সার (N)", f"{urea} কেজি", "সমান ৩ কিস্তিতে জমিতে প্রয়োগ করুন।", "#16A34A"))

        if p < std["P"]:
            tsp = round((std["P"] - p) * 0.04 * area, 2)
            rx_items.append(("টিএসপি সার (P)", f"{tsp} কেজি", "শেষ চাষের সময় মাটিতে মিশিয়ে দিন।", "#0284C7"))

        if k < std["K"]:
            mop = round((std["K"] - k) * 0.035 * area, 2)
            rx_items.append(("এমওপি সার (K)", f"{mop} কেজি", "দানা/ফল পুষ্ট ও রোগ প্রতিরোধ বাড়াতে প্রয়োগ করুন।", "#7C3AED"))

        if not rx_items:
            rx_items.append(("সুষম মাটি", "০ কেজি", "মাটিতে সব পুষ্টি উপাদান পর্যাপ্ত রয়েছে।", "#16A34A"))

        cards = [
            ft.Container(
                content=ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Text(title, weight=ft.FontWeight.BOLD, size=14, color="#0F172A"),
                                ft.Container(
                                    content=ft.Text(qty, weight=ft.FontWeight.BOLD, size=12, color="white"),
                                    bgcolor=accent,
                                    padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                                    border_radius=8,
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.Text(desc, size=12, color=TEXT_MUTED),
                    ],
                    spacing=6,
                ),
                padding=14,
                bgcolor=CARD_BG,
                border_radius=12,
                border=ft.Border.all(1.5, accent),
            )
            for title, qty, desc, accent in rx_items
        ]

        return [
            selector_box,
            ft.Text(f"{crop} ({area} শতাংশ জমির জন্য সুপারিশ):", weight=ft.FontWeight.BOLD, size=13, color="#0F172A"),
            *cards,
        ]

    def build_irrigation_view():
        crop = crop_dropdown.value if crop_dropdown.value in CROP_STANDARDS else "বোরো ধান (Boro Rice)"
        std = CROP_STANDARDS[crop]
        current_m = parse_num(m_in.value, 15.0)
        area = max(0.1, parse_num(land_area.value, 10.0))
        target_m = std["M"]

        if current_m < target_m * 0.75:
            status = "জরুরি সেচ প্রয়োজন"
            color = "#DC2626"
            liters = int(round((target_m - current_m) * 18 * area))
            advice = f"মাটির আর্দ্রতা ({current_m}%) ফসলের আদর্শ ({target_m}%) মাত্রার নিচে। আজই পরিমিত সেচ দিন।"
        elif current_m < target_m:
            status = "স্বল্প সেচ উপযোগী"
            color = "#D97706"
            liters = int(round((target_m - current_m) * 12 * area))
            advice = "আগামী ২৪-৪৮ ঘণ্টার মধ্যে সেচ দিলে গাছের বৃদ্ধি ভালো থাকবে।"
        else:
            status = "আর্দ্রতা যথেষ্ট"
            color = "#16A34A"
            liters = 0
            advice = "বর্তমানে অতিরিক্ত সেচের প্রয়োজন নেই; জলাবদ্ধতা এড়িয়ে চলুন।"

        return [
            ft.Container(
                content=ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Text("💧 স্মার্ট সেচ নির্দেশিকা", size=15, weight=ft.FontWeight.BOLD, color="#0369A1"),
                                ft.Container(
                                    content=ft.Text(status, size=11, color="white", weight=ft.FontWeight.BOLD),
                                    bgcolor=color,
                                    padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                                    border_radius=8,
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.Text(f"নির্বাচিত ফসল: {crop} | জমির পরিমাণ: {area} শতাংশ", size=12, color=TEXT_MUTED),
                        ft.Row(
                            [
                                stat_card("বর্তমান আর্দ্রতা", current_m, "%", "সেন্সর মান", color),
                                stat_card("আদর্শ আর্দ্রতা", target_m, "%", "ফসলের মান", "#0284C7"),
                                stat_card("আনুমানিক পানি", liters, "লিটার", f"{area} শতাংশে", "#0369A1"),
                            ],
                            spacing=8,
                        ),
                        ft.Text(advice, size=12, color="#0F172A"),
                    ],
                    spacing=10,
                ),
                padding=14,
                bgcolor=CARD_BG,
                border_radius=12,
                border=ft.Border.all(1.5, color),
            )
        ]

    def build_land_measure_view():
        return [
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text("📐 জমির মাপ ক্যালকুলেটর (শতাংশ, কাঠা ও বিঘা)", size=14, weight=ft.FontWeight.BOLD, color=PRIMARY_DARK),
                        ft.Row([land_length_in, land_width_in], spacing=8),
                        ft.Button(
                            "হিসাব করুন",
                            on_click=calculate_land_area,
                            bgcolor=EMERALD_BTN,
                            color="white",
                            height=42,
                        ),
                    ],
                    spacing=10,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
                padding=14,
                bgcolor=CARD_BG,
                border_radius=12,
                border=ft.Border.all(1.2, BORDER_COLOR),
            ),
            land_measure_result,
        ]

    def add_gps_zone(e):
        ph_val = parse_num(ph_in.value, 6.5)
        n_val = parse_num(n_in.value, 45.0)
        lat_val = parse_num(lat_in.value, 23.8618)
        lon_val = parse_num(lon_in.value, 90.0025)
        name_val = (zone_in.value or "").strip() or f"নতুন জোন ({len(gps_points) + 1})"

        if ph_val < 5.6 or n_val < 30:
            st_txt, col_hex = "অম্লীয়/ঘাটতি", "#EF4444"
        elif n_val >= 50 and 5.8 <= ph_val <= 7.2:
            st_txt, col_hex = "উর্বর মাটি", "#10B981"
        else:
            st_txt, col_hex = "মাঝারি", "#F59E0B"

        gps_points.append(
            {
                "zone": name_val,
                "lat": lat_val,
                "lon": lon_val,
                "ph": ph_val,
                "n": n_val,
                "status": st_txt,
                "color": col_hex,
            }
        )
        render_tab(5)

    def build_heatmap_view():
        zone_cards = [
            ft.Container(
                content=ft.Row(
                    [
                        ft.Column(
                            [
                                ft.Text(pt["zone"], size=13, weight=ft.FontWeight.BOLD, color="#0F172A"),
                                ft.Text(
                                    f"GPS: {pt['lat']:.4f}, {pt['lon']:.4f} | pH: {pt['ph']} | N: {pt['n']} mg/kg",
                                    size=11,
                                    color=TEXT_MUTED,
                                ),
                            ],
                            spacing=2,
                            expand=True,
                        ),
                        ft.Container(
                            content=ft.Text(pt["status"], size=11, color="white", weight=ft.FontWeight.BOLD),
                            bgcolor=pt["color"],
                            padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                            border_radius=8,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                padding=12,
                bgcolor=CARD_BG,
                border_radius=10,
                border=ft.Border.all(1.2, pt["color"]),
            )
            for pt in gps_points
        ]

        return [
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text("🗺️ জমির GPS হিটম্যাপ জোন", size=14, weight=ft.FontWeight.BOLD, color=PRIMARY_DARK),
                        zone_in,
                        ft.Row([lat_in, lon_in], spacing=8),
                        ft.Button(
                            "+ বর্তমান সেন্সর ডেটা দিয়ে জোন যুক্ত করুন",
                            on_click=add_gps_zone,
                            bgcolor=PRIMARY_ACCENT,
                            color="white",
                            height=40,
                        ),
                    ],
                    spacing=10,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
                padding=14,
                bgcolor=CARD_BG,
                border_radius=12,
                border=ft.Border.all(1.2, BORDER_COLOR),
            ),
            *zone_cards,
        ]

    def export_csv_report(e):
        crop = crop_dropdown.value if crop_dropdown.value in CROP_STANDARDS else "বোরো ধান (Boro Rice)"
        area = max(0.1, parse_num(land_area.value, 10.0))
        filename = f"matir_doctor_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        try:
            with open(filename, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(["ফসল", "জমি (শতাংশ)", "pH", "আর্দ্রতা (%)", "EC (µS)", "N (mg/kg)", "P (mg/kg)", "K (mg/kg)", "গড় ফলন"])
                writer.writerow([
                    crop,
                    area,
                    parse_num(ph_in.value, 7.0),
                    parse_num(m_in.value, 15.0),
                    parse_num(ec_in.value, 320.0),
                    parse_num(n_in.value, 20.0),
                    parse_num(p_in.value, 10.0),
                    parse_num(k_in.value, 45.0),
                    CROP_STANDARDS[crop]["yield"],
                ])
            export_msg.value = f"✅ রিপোর্ট সংরক্ষিত হয়েছে: {filename}"
        except Exception as ex:
            export_msg.value = f"⚠️ এক্সপোর্ট ব্যর্থ: {ex}"
        export_msg.update()

    def build_yield_view():
        crop = crop_dropdown.value if crop_dropdown.value in CROP_STANDARDS else "বোরো ধান (Boro Rice)"
        std = CROP_STANDARDS[crop]
        area = max(0.1, parse_num(land_area.value, 10.0))
        ton_per_ha = parse_num(std["yield"].split()[0], 0.0)
        est_kg = round((ton_per_ha * 1000.0 / 247.1) * area, 1) if ton_per_ha > 0 else 0.0

        return [
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text("📈 আনুমানিক ফলন ও রিপোর্ট", size=15, weight=ft.FontWeight.BOLD, color="#1D4ED8"),
                        ft.Text(f"ফসল: {crop} ({std['cat']})", size=13, weight=ft.FontWeight.BOLD, color="#0F172A"),
                        ft.Row(
                            [
                                stat_card("গড় ফলন মান", std["yield"], "", "তথ্যসূত্র", "#1D4ED8"),
                                stat_card(
                                    f"{area} শতাংশে ফলন",
                                    f"{est_kg}" if est_kg > 0 else std["yield"],
                                    "কেজি" if est_kg > 0 else "",
                                    "আনুমানিক",
                                    "#15803D",
                                ),
                            ],
                            spacing=8,
                        ),
                        ft.Button(
                            "💾 CSV রিপোর্ট সেভ করুন",
                            on_click=export_csv_report,
                            bgcolor=PRIMARY_DARK,
                            color="white",
                            height=42,
                        ),
                        export_msg,
                    ],
                    spacing=10,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
                padding=14,
                bgcolor=CARD_BG,
                border_radius=12,
                border=ft.Border.all(1.2, BORDER_COLOR),
            )
        ]

    def build_ideal_standards_view():
        crop = crop_dropdown.value if crop_dropdown.value in CROP_STANDARDS else "বোরো ধান (Boro Rice)"
        std = CROP_STANDARDS[crop]
        return [
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text("🎯 ফসলের আদর্শ মৃত্তিকা মান", size=15, weight=ft.FontWeight.BOLD, color="#0369A1"),
                        category_dropdown,
                        crop_search,
                        crop_dropdown,
                        ft.Button(
                            "নির্বাচিত ফসলের মান দেখুন",
                            on_click=lambda _: render_tab(7),
                            bgcolor="#0284C7",
                            color="white",
                            height=40,
                        ),
                    ],
                    spacing=10,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
                padding=14,
                bgcolor=CARD_BG,
                border_radius=12,
                border=ft.Border.all(1.2, BORDER_COLOR),
            ),
            ft.Row(
                [
                    stat_card("আদর্শ pH", f"{std['ph'][0]}–{std['ph'][1]}", "", crop.split(" (")[0], "#0284C7"),
                    stat_card("আদর্শ আর্দ্রতা", std["M"], "%", "মাটির মান", "#0D9488"),
                    stat_card("গড় ফলন", std["yield"], "", "মানদণ্ড", "#15803D"),
                ],
                spacing=8,
            ),
            ft.Row(
                [
                    stat_card("নাইট্রোজেন (N)", std["N"], "mg/kg", "আদর্শ", "#16A34A"),
                    stat_card("ফসফরাস (P)", std["P"], "mg/kg", "আদর্শ", "#0284C7"),
                    stat_card("পটাশিয়াম (K)", std["K"], "mg/kg", "আদর্শ", "#7C3AED"),
                ],
                spacing=8,
            ),
        ]

    sub_nav_bar = ft.Container(
        content=ft.Row(
            [
                ft.TextButton("« হোম", on_click=lambda _: switch_tab(0)),
                ft.TextButton("ট্র্যাকার", on_click=lambda _: switch_tab(1)),
                ft.TextButton("প্রেসক্রিপশন", on_click=lambda _: switch_tab(2)),
                ft.TextButton("সেচ", on_click=lambda _: switch_tab(3)),
                ft.TextButton("জমি মাপা", on_click=lambda _: switch_tab(4)),
                ft.TextButton("হিটম্যাপ", on_click=lambda _: switch_tab(5)),
                ft.TextButton("ফলন", on_click=lambda _: switch_tab(6)),
                ft.TextButton("আদর্শ মান", on_click=lambda _: switch_tab(7)),
            ],
            scroll=ft.ScrollMode.AUTO,
            spacing=2,
        ),
        bgcolor="#E6F7EC",
        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
        border=ft.Border.only(bottom=ft.BorderSide(1, BORDER_COLOR)),
        visible=False,
    )

    def render_tab(idx: int):
        nonlocal current_tab_index
        current_tab_index = idx
        sub_nav_bar.visible = idx != 0

        builders = {
            0: build_home_grid,
            1: build_tracker_view,
            2: build_prescription_view,
            3: build_irrigation_view,
            4: build_land_measure_view,
            5: build_heatmap_view,
            6: build_yield_view,
            7: build_ideal_standards_view,
        }
        tab_content_area.controls = builders.get(idx, build_home_grid)()
        page.update()

    def switch_tab(idx: int):
        render_tab(idx)

    header = ft.Container(
        content=ft.Row(
            [
                ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Icon(ft.Icons.ECO, color="#FBBF24", size=22),
                                ft.Text(
                                    "মাটির ডাক্তার",
                                    size=20,
                                    weight=ft.FontWeight.BOLD,
                                    color="white",
                                ),
                            ],
                            spacing=6,
                        ),
                        status_badge,
                        last_sync_txt,
                    ],
                    spacing=3,
                    expand=True,
                ),
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Icon(ft.Icons.CLOUD_SYNC, color="white", size=16),
                            ft.Text("সিঙ্ক", color="white", size=13, weight=ft.FontWeight.BOLD),
                        ],
                        spacing=5,
                    ),
                    bgcolor=EMERALD_BTN,
                    padding=ft.Padding.symmetric(horizontal=14, vertical=9),
                    border_radius=20,
                    shadow=ft.BoxShadow(
                        spread_radius=0,
                        blur_radius=8,
                        color="rgba(16, 185, 129, 0.35)",
                        offset=ft.Offset(0, 2),
                    ),
                    on_click=sync_cloud,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor=PRIMARY_DARK,
        padding=ft.Padding.symmetric(horizontal=14, vertical=12),
    )

    page.add(
        header,
        sub_nav_bar,
        ft.Container(
            content=animated_switcher,
            padding=ft.Padding.symmetric(horizontal=12, vertical=12),
            margin=ft.Margin.all(6),
            border_radius=14,
            border=ft.Border.all(1.5, BORDER_COLOR),
            bgcolor=BG_SURFACE,
            expand=True,
        ),
    )

    render_tab(0)


if __name__ == "__main__":
    ft.run(main)