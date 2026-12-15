# -*- coding: utf-8 -*-
"""
Novaboard - 2. Sınıftan 12. Sınıfa Kadar Tüm MEB Müfredatı İngilizce Ünite, Kelime (KELİME) ve Kalıp (KALIP) Havuzu.
Her sınıfın 10 ünitesi vardır; her ünitenin kendi kelimeleri (16-28) önce, aynı sınıfın
diğer ünitelerinden gelen tekrar kelimeleri sonra sorulur (KELİME destesi toplam 100 soru).
"""

import random

# Sınıf bazlı ünite listesi (2. sınıftan 12. sınıfa kadar)
GRADE_UNITS = {
    "2": [
        "WORDS",
        "FRIENDS",
        "IN THE CLASSROOM",
        "NUMBERS",
        "COLOURS",
        "AT THE PLAYGROUND",
        "BODY PARTS",
        "PETS",
        "FRUITS",
        "ANIMALS",
    ],
    "3": [
        "GREETING",
        "MY FAMILY",
        "PEOPLE I LOVE",
        "FEELINGS",
        "TOYS AND GAMES",
        "MY HOUSE",
        "IN MY CITY",
        "TRANSPORTATION",
        "WEATHER",
        "NATURE",
    ],
    "4": [
        "CLASSROOM RULES",
        "NATIONALITY",
        "CARTOON CHARACTERS",
        "FREE TIME",
        "MY DAY",
        "FUN WITH SCIENCE",
        "JOBS",
        "MY CLOTHES",
        "MY FRIENDS",
        "FOOD AND DRINKS",
    ],
    "5": [
        "HELLO",
        "MY TOWN",
        "GAMES AND HOBBIES",
        "MY DAILY ROUTINE",
        "HEALTH",
        "MOVIES",
        "PARTY TIME",
        "FITNESS",
        "THE ANIMAL SHELTER",
        "FESTIVALS",
    ],
    "6": [
        "LIFE",
        "YUMMY BREAKFAST",
        "DOWNTOWN",
        "WEATHER AND EMOTIONS",
        "AT THE FAIR",
        "OCCUPATIONS",
        "HOLIDAYS",
        "BOOKWORMS",
        "SAVING THE PLANET",
        "DEMOCRACY",
    ],
    "7": [
        "APPEARANCE AND PERSONALITY",
        "SPORTS",
        "BIOGRAPHIES",
        "WILD ANIMALS",
        "TELEVISION",
        "CELEBRATIONS",
        "DREAMS",
        "PUBLIC BUILDINGS",
        "ENVIRONMENT",
        "PLANETS",
    ],
    "8": [
        "FRIENDSHIP",
        "TEEN LIFE",
        "IN THE KITCHEN",
        "ON THE PHONE",
        "THE INTERNET",
        "ADVENTURES",
        "TOURISM",
        "CHORES",
        "SCIENCE",
        "NATURAL FORCES",
    ],
    "9": [
        "STUDYING ABROAD",
        "MY ENVIRONMENT",
        "MOVIES",
        "HUMAN IN NATURE",
        "INSPIRATIONAL PEOPLE",
        "BRIDGING CULTURES",
        "WORLD HERITAGE",
        "EMERGENCY AND HEALTH PROBLEMS",
        "INVITATIONS AND CELEBRATIONS",
        "TELEVISION AND SOCIAL MEDIA",
    ],
    "10": [
        "SCHOOL LIFE",
        "PLANS",
        "LEGENDARY FIGURES",
        "TRADITIONS",
        "TRAVEL",
        "HELPFUL TIPS",
        "FOOD AND FESTIVALS",
        "DIGITAL ERA",
        "MODERN HEROES AND HEROINES",
        "SHOPPING",
    ],
    "11": [
        "FUTURE JOBS",
        "HOBBIES AND SKILLS",
        "HARD TIMES",
        "WHAT A LIFE",
        "BACK TO THE PAST",
        "OPEN YOUR HEART",
        "FACTS ABOUT TURKEY",
        "SPORTS",
        "MY FRIENDS",
        "VALUES AND NORMS",
    ],
    "12": [
        "MUSIC",
        "FRIENDSHIP",
        "HUMAN RIGHTS",
        "COMING SOON",
        "PSYCHOLOGY",
        "FAVORS",
        "NEWS STORIES",
        "ALTERNATIVE ENERGY",
        "TECHNOLOGY",
        "MANNERS",
    ],
}

# Her sınıf ve ünite için (İngilizce, Türkçe) KELİME çiftleri
RAW_WORDS = {
    "2": {
        "WORDS": [
            ("Ambulance", "Ambulans"), ("Balloon", "Balon"), ("Cake", "Pasta"), ("Doctor", "Doktor"),
            ("Electric", "Elektrik"), ("Football", "Futbol"), ("Gorilla", "Goril"), ("Hotel", "Otel"),
            ("Internet", "İnternet"), ("Judo", "Judo"), ("Kangaroo", "Kanguru"), ("Lemon", "Limon"),
            ("Microphone", "Mikrofon"), ("Note", "Not"), ("Orchestra", "Orkestra"), ("Picnic", "Piknik"),
            ("Quiz", "Kısa sınav"), ("Radio", "Radyo"), ("Salad", "Salata"), ("Telephone", "Telefon"),
            ("Television", "Televizyon"), ("Train", "Tren"), ("University", "Üniversite"), ("Vanilla", "Vanilya"),
            ("Video", "Video"), ("Wagon", "Vagon"), ("Yoghurt", "Yoğurt"), ("Zebra", "Zebra"),
        ],
        "FRIENDS": [
            ("Friend", "Arkadaş"), ("Hello", "Merhaba"), ("Hi", "Selam"), ("Good morning", "Günaydın"),
            ("Good afternoon", "Tünaydın"), ("Good evening", "İyi akşamlar"), ("Good night", "İyi geceler"),
            ("Goodbye", "Hoşça kal"), ("Bye", "Güle güle"), ("Name", "İsim"), ("Fine", "İyi"),
            ("Great", "Harika"), ("Okay", "Tamam"), ("Thank you", "Teşekkür ederim"), ("Thanks", "Teşekkürler"),
            ("Welcome", "Hoş geldin"), ("Nice", "Güzel"), ("Meet", "Tanışmak"),
        ],
        "IN THE CLASSROOM": [
            ("Book", "Kitap"), ("Notebook", "Defter"), ("Pencil", "Kurşun kalem"), ("Pen", "Tükenmez kalem"),
            ("Ruler", "Cetvel"), ("Eraser", "Silgi"), ("Schoolbag", "Okul çantası"), ("Scissors", "Makas"),
            ("Table", "Masa"), ("Desk", "Sıra"), ("Chair", "Sandalye"), ("Board", "Tahta"),
            ("Door", "Kapı"), ("Window", "Pencere"), ("Crayon", "Boya kalemi"), ("Glue", "Yapıştırıcı"),
            ("Paper", "Kağıt"), ("Pencil case", "Kalem kutusu"), ("Teacher", "Öğretmen"), ("Student", "Öğrenci"),
        ],
        "NUMBERS": [
            ("One", "Bir"), ("Two", "İki"), ("Three", "Üç"), ("Four", "Dört"),
            ("Five", "Beş"), ("Six", "Altı"), ("Seven", "Yedi"), ("Eight", "Sekiz"),
            ("Nine", "Dokuz"), ("Ten", "On"), ("Eleven", "On bir"), ("Twelve", "On iki"),
            ("Number", "Sayı"), ("Count", "Saymak"), ("Old", "Yaşlı / Yaşında"), ("Age", "Yaş"),
            ("Many", "Çok"), ("Zero", "Sıfır"),
        ],
        "COLOURS": [
            ("Red", "Kırmızı"), ("Blue", "Mavi"), ("Yellow", "Sarı"), ("Green", "Yeşil"),
            ("Orange", "Turuncu"), ("Pink", "Pembe"), ("Purple", "Mor"), ("Black", "Siyah"),
            ("White", "Beyaz"), ("Brown", "Kahverengi"), ("Grey", "Gri"), ("Colour", "Renk"),
            ("Light", "Açık renk"), ("Dark", "Koyu renk"), ("Rainbow", "Gökkuşağı"), ("Paint", "Boyamak"),
        ],
        "AT THE PLAYGROUND": [
            ("Swing", "Salıncak"), ("Slide", "Kaydırak"), ("Seesaw", "Tahterevalli"), ("Skip rope", "İp atlamak"),
            ("Jump", "Zıplamak"), ("Run", "Koşmak"), ("Walk", "Yürümek"), ("Dance", "Dans etmek"),
            ("Sing", "Şarkı söylemek"), ("Play", "Oynamak"), ("Hide and seek", "Saklambaç"), ("Park", "Park"),
            ("Ride a bike", "Bisiklet sürmek"), ("Kick", "Tekmelemek"), ("Ball", "Top"), ("Kite", "Uçurtma"),
        ],
        "BODY PARTS": [
            ("Head", "Baş"), ("Hair", "Saç"), ("Eye", "Göz"), ("Ear", "Kulak"),
            ("Nose", "Burun"), ("Mouth", "Ağız"), ("Tooth", "Diş"), ("Hand", "El"),
            ("Arm", "Kol"), ("Finger", "Parmak"), ("Leg", "Bacak"), ("Foot", "Ayak"),
            ("Knee", "Diz"), ("Shoulder", "Omuz"), ("Toe", "Ayak parmağı"), ("Face", "Yüz"),
        ],
        "PETS": [
            ("Cat", "Kedi"), ("Dog", "Köpek"), ("Bird", "Kuş"), ("Fish", "Balık"),
            ("Rabbit", "Tavşan"), ("Turtle", "Kaplumbağa"), ("Hamster", "Hamster"), ("Parrot", "Papağan"),
            ("Kitten", "Yavru kedi"), ("Puppy", "Yavru köpek"), ("Aquarium", "Akvaryum"), ("Cage", "Kafes"),
            ("Tree", "Ağaç"), ("Car", "Araba"), ("Basket", "Sepet"), ("Garden", "Bahçe"),
        ],
        "FRUITS": [
            ("Apple", "Elma"), ("Banana", "Muz"), ("Orange", "Portakal"), ("Strawberry", "Çilek"),
            ("Watermelon", "Karpuz"), ("Melon", "Kavun"), ("Grapes", "Üzüm"), ("Peach", "Şeftali"),
            ("Pear", "Armut"), ("Cherry", "Kiraz"), ("Plum", "Erik"), ("Grapefruit", "Greyfurt"),
            ("Fruit", "Meyve"), ("Sweet", "Tatlı"), ("Yummy", "Lezzetli"), ("Eat", "Yemek"),
        ],
        "ANIMALS": [
            ("Lion", "Aslan"), ("Tiger", "Kaplan"), ("Elephant", "Fil"), ("Monkey", "Maymun"),
            ("Giraffe", "Zürafa"), ("Horse", "At"), ("Cow", "İnek"), ("Sheep", "Koyun"),
            ("Duck", "Ördek"), ("Chicken", "Tavuk"), ("Snake", "Yılan"), ("Bear", "Ayı"),
            ("Fly", "Uçmak"), ("Swim", "Yüzmek"), ("Climb", "Tırmanmak"), ("Fast", "Hızlı"),
        ],
    },
    "3": {
        "GREETING": [
            ("Greeting", "Selamlaşma"), ("Morning", "Sabah"), ("Afternoon", "Öğleden sonra"), ("Evening", "Akşam"),
            ("Night", "Gece"), ("Spell", "Harf harf kodlamak"), ("Alphabet", "Alfabe"), ("Letter", "Harf"),
            ("Age", "Yaş"), ("Eleven", "On bir"), ("Twelve", "On iki"), ("Thirteen", "On üç"),
            ("Fourteen", "On dört"), ("Fifteen", "On beş"), ("Sixteen", "On altı"), ("Seventeen", "On yedi"),
            ("Eighteen", "On sekiz"), ("Nineteen", "On dokuz"), ("Twenty", "Yirmi"), ("Student", "Öğrenci"),
        ],
        "MY FAMILY": [
            ("Family", "Aile"), ("Mother", "Anne"), ("Father", "Baba"), ("Sister", "Kız kardeş"),
            ("Brother", "Erkek kardeş"), ("Grandmother", "Büyükanne"), ("Grandfather", "Büyükbaba"), ("Aunt", "Teyze / Hala"),
            ("Uncle", "Amca / Dayı"), ("Cousin", "Kuzen"), ("Baby", "Bebek"), ("Son", "Erkek evlat"),
            ("Daughter", "Kız evlat"), ("Parents", "Ebeveynler"), ("Child", "Çocuk"), ("Who", "Kim"),
        ],
        "PEOPLE I LOVE": [
            ("Tall", "Uzun boylu"), ("Short", "Kısa boylu"), ("Big", "Büyük"), ("Small", "Küçük"),
            ("Fast", "Hızlı"), ("Slow", "Yavaş"), ("Strong", "Güçlü"), ("Weak", "Güçsüz"),
            ("Young", "Genç"), ("Old", "Yaşlı"), ("Slim", "Zayıf / İnce"), ("Fat", "Şişman"),
            ("Heavy", "Ağır"), ("Light", "Hafif"), ("Swim", "Yüzmek"), ("Sing", "Şarkı söylemek"),
        ],
        "FEELINGS": [
            ("Happy", "Mutlu"), ("Sad", "Üzgün"), ("Angry", "Kızgın"), ("Tired", "Yorgun"),
            ("Hungry", "Aç"), ("Thirsty", "Susamış"), ("Surprised", "Şaşkın"), ("Scared", "Korkmuş"),
            ("Bored", "Sıkılmış"), ("Energetic", "Enerjik"), ("Good", "İyi"), ("Bad", "Kötü"),
            ("Sleep", "Uyumak"), ("Cry", "Ağlamak"), ("Smile", "Gülümsemek"), ("Watch", "İzlemek"),
        ],
        "TOYS AND GAMES": [
            ("Toy", "Oyuncak"), ("Doll", "Oyuncak bebek"), ("Teddy bear", "Oyuncak ayı"), ("Kite", "Uçurtma"),
            ("Ball", "Top"), ("Blocks", "Bloklar"), ("Chess", "Satranç"), ("Computer game", "Bilgisayar oyunu"),
            ("Playing cards", "Oyun kartları"), ("Marble", "Misket"), ("Lorry", "Kamyon"), ("Train", "Tren"),
            ("Puzzle", "Yapboz"), ("Robot", "Robot"), ("Round", "Yuvarlak"), ("Square", "Kare"),
        ],
        "MY HOUSE": [
            ("House", "Ev"), ("Living room", "Oturma odası"), ("Bedroom", "Yatak odası"), ("Kitchen", "Mutfak"),
            ("Bathroom", "Banyo"), ("Garden", "Bahçe"), ("Garage", "Garaj"), ("Bed", "Yatak"),
            ("Sofa", "Kanepe"), ("Armchair", "Koltuk"), ("Carpet", "Halı"), ("Fridge", "Buzdolabı"),
            ("Cupboard", "Dolap"), ("Wardrobe", "Gardırop"), ("Mirror", "Ayna"), ("Lamp", "Lamba"),
        ],
        "IN MY CITY": [
            ("City", "Şehir"), ("Town", "Kasaba"), ("Village", "Köy"), ("School", "Okul"),
            ("Hospital", "Hastane"), ("Bank", "Banka"), ("Library", "Kütüphane"), ("Museum", "Müze"),
            ("Cinema", "Sinema"), ("Zoo", "Hayvanat bahçesi"), ("Mosque", "Cami"), ("Shopping center", "Alışveriş merkezi"),
            ("Cafe", "Kafe"), ("Market", "Market"), ("Bus stop", "Otobüs durağı"), ("Park", "Park"),
        ],
        "TRANSPORTATION": [
            ("Car", "Araba"), ("Bus", "Otobüs"), ("Train", "Tren"), ("Plane", "Uçak"),
            ("Ship", "Gemi"), ("Boat", "Tekne"), ("Bike", "Bisiklet"), ("Motorcycle", "Motosiklet"),
            ("Helicopter", "Helikopter"), ("Subway", "Metro"), ("Lorry", "Kamyon"), ("Road", "Yol"),
            ("Sea", "Deniz"), ("Air", "Hava"), ("Drive", "Sürmek"), ("Fly", "Uçmak"),
        ],
        "WEATHER": [
            ("Weather", "Hava durumu"), ("Sunny", "Güneşli"), ("Rainy", "Yağmurlu"), ("Snowy", "Karlı"),
            ("Windy", "Rüzgarlı"), ("Cloudy", "Bulutlu"), ("Foggy", "Sisli"), ("Hot", "Sıcak"),
            ("Cold", "Soğuk"), ("Warm", "Ilık"), ("Freezing", "Dondurucu"), ("Wet", "Islak"),
            ("Dry", "Kuru"), ("Umbrella", "Şemsiye"), ("Snowman", "Kardan adam"), ("Sun", "Güneş"),
        ],
        "NATURE": [
            ("Nature", "Doğa"), ("Forest", "Orman"), ("Mountain", "Dağ"), ("River", "Nehir"),
            ("Sea", "Deniz"), ("Lake", "Göl"), ("Island", "Ada"), ("Desert", "Çöl"),
            ("Flower", "Çiçek"), ("Tree", "Ağaç"), ("Bee", "Arı"), ("Ladybird", "Uğur böceği"),
            ("Frog", "Kurbağa"), ("Dolphin", "Yunus"), ("Whale", "Balina"), ("Shark", "Köpek balığı"),
        ],
    },
    "4": {
        "CLASSROOM RULES": [
            ("Rule", "Kural"), ("Quiet", "Sessiz"), ("Clean", "Temizlemek"), ("Board", "Tahta"),
            ("Window", "Pencere"), ("Door", "Kapı"), ("Dustbin", "Çöp kutusu"), ("Pencil sharpener", "Kalemtıraş"),
            ("Dictionary", "Sözlük"), ("Eraser", "Silgi"), ("Ruler", "Cetvel"), ("Light", "Işık"),
            ("Thirty", "Otuz"), ("Forty", "Kırk"), ("Fifty", "Elli"), ("Hundred", "Yüz"),
        ],
        "NATIONALITY": [
            ("Country", "Ülke"), ("Nationality", "Milliyet"), ("Turkey", "Türkiye"), ("Turkish", "Türk"),
            ("Germany", "Almanya"), ("German", "Alman"), ("France", "Fransa"), ("French", "Fransız"),
            ("Japan", "Japonya"), ("Japanese", "Japon"), ("Britain", "Britanya"), ("British", "İngiliz"),
            ("North", "Kuzey"), ("South", "Güney"), ("East", "Doğu"), ("West", "Batı"),
        ],
        "CARTOON CHARACTERS": [
            ("Cartoon", "Çizgi film"), ("Character", "Karakter"), ("Hero", "Kahraman"), ("Dive", "Dalış yapmak"),
            ("Climb", "Tırmanmak"), ("Catch", "Yakalamak"), ("Carry", "Taşımak"), ("Jump", "Zıplamak"),
            ("Drive", "Araba sürmek"), ("Ride", "Binmek"), ("Speak", "Konuşmak"), ("Guitar", "Gitar"),
            ("Piano", "Piyano"), ("Drum", "Davul"), ("Help", "Yardım etmek"), ("Save", "Kurtarmak"),
        ],
        "FREE TIME": [
            ("Free time", "Boş zaman"), ("Drawing", "Resim çizme"), ("Painting", "Boyama"), ("Reading", "Okuma"),
            ("Swimming", "Yüzme"), ("Flying a kite", "Uçurtma uçurma"), ("Watching cartoons", "Çizgi film izleme"), ("Riding a bike", "Bisiklete binme"),
            ("Playing chess", "Satranç oynama"), ("Skating", "Paten kayma"), ("Singing", "Şarkı söyleme"), ("Comics", "Çizgi roman"),
            ("Like", "Sevmek"), ("Dislike", "Sevmemek"), ("Favourite", "Favori"), ("Hobby", "Hobi"),
        ],
        "MY DAY": [
            ("Wake up", "Uyanmak"), ("Get up", "Yataktan kalkmak"), ("Wash face", "Yüz yıkamak"), ("Brush teeth", "Diş fırçalamak"),
            ("Get dressed", "Giyinmek"), ("Have breakfast", "Kahvaltı yapmak"), ("Have lunch", "Öğle yemeği yemek"), ("Have dinner", "Akşam yemeği yemek"),
            ("Do homework", "Ödev yapmak"), ("Go to bed", "Yatağa gitmek"), ("Monday", "Pazartesi"), ("Tuesday", "Salı"),
            ("Wednesday", "Çarşamba"), ("Thursday", "Perşembe"), ("Friday", "Cuma"), ("Weekend", "Hafta sonu"),
        ],
        "FUN WITH SCIENCE": [
            ("Science", "Bilim"), ("Experiment", "Deney"), ("Lab", "Laboratuvar"), ("Tube", "Deney tüpü"),
            ("Goggles", "Koruyucu gözlük"), ("Magnifier", "Büyüteç"), ("Jar", "Kavanoz"), ("Soil", "Toprak"),
            ("Plant", "Bitki / Dikmek"), ("Water", "Sulamak"), ("Fold", "Katlamak"), ("Pour", "Dökmek"),
            ("Mix", "Karıştırmak"), ("Cut", "Kesmek"), ("Freeze", "Dondurmak"), ("Melt", "Erimek"),
        ],
        "JOBS": [
            ("Job", "Meslek"), ("Teacher", "Öğretmen"), ("Doctor", "Doktor"), ("Nurse", "Hemşire"),
            ("Police officer", "Polis memuru"), ("Fireman", "İtfaiyeci"), ("Farmer", "Çiftçi"), ("Chef", "Aşçı"),
            ("Waiter", "Garson"), ("Pilot", "Pilot"), ("Vet", "Veteriner"), ("Dentist", "Diş hekimi"),
            ("Postman", "Postacı"), ("Dancer", "Dansçı"), ("Singer", "Şarkıcı"), ("Farm", "Çiftlik"),
        ],
        "MY CLOTHES": [
            ("Clothes", "Kıyafetler"), ("Season", "Mevsim"), ("Spring", "İlkbahar"), ("Summer", "Yaz"),
            ("Autumn", "Sonbahar"), ("Winter", "Kış"), ("Coat", "Mont / Palto"), ("Jacket", "Ceket"),
            ("Dress", "Elbise"), ("Skirt", "Etek"), ("Trousers", "Pantolon"), ("Shoes", "Ayakkabı"),
            ("Boots", "Bot"), ("Gloves", "Eldiven"), ("Scarf", "Atkı"), ("Sunglasses", "Güneş gözlüğü"),
        ],
        "MY FRIENDS": [
            ("Bald", "Kel"), ("Curly", "Kıvırcık"), ("Straight", "Düz"), ("Wavy", "Dalgalı"),
            ("Blonde", "Sarışın"), ("Dark hair", "Koyu saç"), ("Moustache", "Bıyık"), ("Beard", "Sakal"),
            ("Headscarf", "Başörtüsü"), ("Glasses", "Gözlük"), ("Handsome", "Yakışıklı"), ("Beautiful", "Güzel"),
            ("Middle aged", "Orta yaşlı"), ("Plump", "Tombul"), ("Slim", "İnce"), ("Tall", "Uzun"),
        ],
        "FOOD AND DRINKS": [
            ("Food", "Yiyecek"), ("Drink", "İçecek"), ("Bread", "Ekmek"), ("Cheese", "Peynir"),
            ("Olives", "Zeytin"), ("Butter", "Tereyağı"), ("Honey", "Bal"), ("Soup", "Çorba"),
            ("Pasta", "Makarna"), ("Rice", "Pilav"), ("Meat", "Et"), ("Fish", "Balık"),
            ("Tea", "Çay"), ("Milk", "Süt"), ("Fruit juice", "Meyve suyu"), ("Full", "Tok"),
        ],
    },
    "5": {
        "HELLO": [
            ("Subject", "Ders / Konu"), ("Art", "Resim dersi"), ("Music", "Müzik dersi"), ("Science", "Fen bilimleri"),
            ("Maths", "Matematik"), ("Social studies", "Sosyal bilgiler"), ("Physical education", "Beden eğitimi"), ("History", "Tarih"),
            ("Geography", "Coğrafya"), ("Language", "Dil"), ("Primary school", "İlkokul"), ("Secondary school", "Ortaokul"),
            ("Timetable", "Ders programı"), ("Flag", "Bayrak"), ("World", "Dünya"), ("Speak", "Konuşmak"),
        ],
        "MY TOWN": [
            ("Bakery", "Fırın"), ("Pharmacy", "Eczane"), ("Bookshop", "Kitapçı"), ("Stationery", "Kırtasiye"),
            ("Butcher", "Kasap"), ("Greengrocer", "Manav"), ("Barber", "Berber"), ("Toyshop", "Oyuncakçı"),
            ("Post office", "Postane"), ("Police station", "Karakol"), ("Fire station", "İtfaiye"), ("Theater", "Tiyatro"),
            ("Between", "Arasında"), ("Opposite", "Karşısında"), ("Next to", "Bitişiğinde"), ("Behind", "Arkasında"),
        ],
        "GAMES AND HOBBIES": [
            ("Blind man's buff", "Körebe"), ("Hopscotch", "Seksek"), ("Chinese whispers", "Kulaktan kulağa"), ("Checkers", "Dama"),
            ("Dodgeball", "Yakar top"), ("Origami", "Kağıt katlama sanatı"), ("Sculpting", "Heykelcilik"), ("Camping", "Kamp yapma"),
            ("Fishing", "Balık tutma"), ("Hiking", "Doğa yürüyüşü"), ("Collecting stamps", "Pul biriktirme"), ("Roller skating", "Paten kayma"),
            ("Table tennis", "Masa tenisi"), ("Hangman", "Adam asmaca"), ("Lose", "Kaybetmek"), ("Win", "Kazanmak"),
        ],
        "MY DAILY ROUTINE": [
            ("Daily routine", "Günlük rutin"), ("Get on the bus", "Otobüse binmek"), ("Arrive", "Varmak"), ("Leave", "Ayrılmak"),
            ("Comb hair", "Saç taramak"), ("Take a shower", "Duş almak"), ("Study", "Ders çalışmak"), ("Rest", "Dinlenmek"),
            ("Half past", "Buçuk"), ("Quarter past", "Çeyrek geçe"), ("Quarter to", "Çeyrek kala"), ("O'clock", "Tam saat"),
            ("Early", "Erken"), ("Late", "Geç"), ("Weekday", "Hafta içi"), ("Every day", "Her gün"),
        ],
        "HEALTH": [
            ("Illness", "Hastalık"), ("Headache", "Baş ağrısı"), ("Toothache", "Diş ağrısı"), ("Stomachache", "Karın ağrısı"),
            ("Backache", "Sırt ağrısı"), ("Sore throat", "Boğaz ağrısı"), ("Cough", "Öksürük"), ("Fever", "Ateş"),
            ("Flu", "Grip"), ("Cold", "Soğuk algınlığı"), ("Measles", "Kızamık"), ("Runny nose", "Burun akıntısı"),
            ("Medicine", "İlaç"), ("Syrup", "Şurup"), ("Painkiller", "Ağrı kesici"), ("Blanket", "Battaniye"),
        ],
        "MOVIES": [
            ("Movie", "Film"), ("Horror", "Korku"), ("Comedy", "Komedi"), ("Action", "Aksiyon"),
            ("Science fiction", "Bilim kurgu"), ("Animation", "Animasyon"), ("Adventure", "Macera"), ("Documentary", "Belgesel"),
            ("Brave", "Cesur"), ("Funny", "Komik"), ("Frightening", "Korkutucu"), ("Exciting", "Heyecan verici"),
            ("Boring", "Sıkıcı"), ("Evil", "Kötü kalpli"), ("Clever", "Zeki"), ("Helpful", "Yardımsever"),
        ],
        "PARTY TIME": [
            ("Birthday", "Doğum günü"), ("Party", "Parti"), ("Candle", "Mum"), ("Gift", "Hediye"),
            ("Invitation card", "Davetiye kartı"), ("Beverage", "İçecek"), ("Decorate", "Süslemek"), ("Clown", "Palyaço"),
            ("Guest", "Misafir"), ("January", "Ocak"), ("February", "Şubat"), ("March", "Mart"),
            ("April", "Nisan"), ("May", "Mayıs"), ("June", "Haziran"), ("July", "Temmuz"),
        ],
        "FITNESS": [
            ("Fitness", "Formda kalma"), ("Workout", "Antrenman"), ("Jogging", "Tempolu koşu"), ("Cycling", "Bisiklete binme"),
            ("Weightlifting", "Halter"), ("Ice skating", "Buz pateni"), ("Skiing", "Kayak yapma"), ("Gymnastics", "Jimnastik"),
            ("Horse riding", "Ata binme"), ("Rock climbing", "Kaya tırmanışı"), ("Tent", "Çadır"), ("Suggestion", "Öneri"),
            ("Accept", "Kabul etmek"), ("Refuse", "Reddetmek"), ("Excuse", "Mazeret"), ("Tiring", "Yorucu"),
        ],
        "THE ANIMAL SHELTER": [
            ("Animal shelter", "Hayvan barınağı"), ("Adopt", "Sahiplenmek"), ("Donate", "Bağış yapmak"), ("Feed", "Beslemek"),
            ("Examine", "Muayene etmek"), ("Bark", "Havlamak"), ("Claw", "Pençe"), ("Tail", "Kuyruk"),
            ("Wing", "Kanat"), ("Feather", "Tüy"), ("Veterinarian", "Veteriner"), ("Keeper", "Bakıcı"),
            ("Barn", "Ahır"), ("Seed", "Yem / Tohum"), ("Grass", "Çimen"), ("Save", "Kurtarmak"),
        ],
        "FESTIVALS": [
            ("Festival", "Bayram / Festival"), ("Republic Day", "Cumhuriyet Bayramı"), ("Youth Day", "Gençlik Bayramı"), ("Children's Day", "Çocuk Bayramı"),
            ("Victory Day", "Zafer Bayramı"), ("Ramadan Feast", "Ramazan Bayramı"), ("Sacrifice Feast", "Kurban Bayramı"), ("Celebrate", "Kutlamak"),
            ("Parade", "Geçit töreni"), ("Fireworks", "Havai fişek"), ("Poem", "Şiir"), ("Folk dance", "Halk oyunu"),
            ("Relative", "Akraba"), ("Pocket money", "Harçlık"), ("Costume", "Kostüm"), ("Thousand", "Bin"),
        ],
    },
    "6": {
        "LIFE": [
            ("Take a nap", "Şekerleme yapmak"), ("Attend", "Katılmak"), ("Folk dance", "Halk oyunu"), ("Take care of", "İlgilenmek"),
            ("Run errands", "Getir götür işi yapmak"), ("Diary", "Günlük"), ("Rest", "Dinlenmek"), ("Traditional", "Geleneksel"),
            ("Weekday", "Hafta içi"), ("Weekend", "Hafta sonu"), ("Step dance", "Step dansı"), ("Visit relatives", "Akrabaları ziyaret etmek"),
            ("Help", "Yardım etmek"), ("Finish", "Bitirmek"), ("Start", "Başlamak"), ("Break", "Teneffüs / Mola"),
        ],
        "YUMMY BREAKFAST": [
            ("Nutritious", "Besleyici"), ("Healthy", "Sağlıklı"), ("Junk food", "Abur cubur"), ("Bagel", "Simit"),
            ("Sausage", "Sosis"), ("Croissant", "Kruvasan"), ("Pancake", "Krep"), ("Muffin", "Kek"),
            ("Cereal", "Mısır gevreği"), ("Jam", "Reçel"), ("Beans", "Fasulye"), ("Beverage", "İçecek"),
            ("Ingredient", "Malzeme"), ("Delicious", "Lezzetli"), ("Enjoy", "Tadını çıkarmak"), ("Prefer", "Tercih etmek"),
        ],
        "DOWNTOWN": [
            ("Downtown", "Şehir merkezi"), ("Skyscraper", "Gökdelen"), ("Crowded", "Kalabalık"), ("Noisy", "Gürültülü"),
            ("Quiet", "Sessiz"), ("Peaceful", "Huzurlu"), ("Traffic jam", "Trafik sıkışıklığı"), ("Kiosk", "Büfe"),
            ("Queue", "Kuyruk / Sıra"), ("Cheap", "Ucuz"), ("Expensive", "Pahalı"), ("High", "Yüksek"),
            ("Busy", "Meşgul / Yoğun"), ("Modern", "Modern"), ("Feed", "Beslemek"), ("Knit", "Örgü örmek"),
        ],
        "WEATHER AND EMOTIONS": [
            ("Emotion", "Duygu"), ("Anxious", "Endişeli"), ("Moody", "Huysuz / Değişken"), ("Sleepy", "Uykulu"),
            ("Upset", "Üzgün"), ("Scared", "Korkmuş"), ("Depressed", "Bunalımlı"), ("Fabulous", "Harika"),
            ("Lightning", "Şimşek"), ("Stormy", "Fırtınalı"), ("Hailing", "Dolu yağışlı"), ("Freezing", "Dondurucu"),
            ("Chilly", "Serin / Soğukça"), ("Temperature", "Sıcaklık"), ("Degree", "Derece"), ("Forecast", "Tahmin"),
        ],
        "AT THE FAIR": [
            ("Fair", "Lunapark / Fuar"), ("Ferris wheel", "Dönme dolap"), ("Roller coaster", "Hız treni"), ("Bumper cars", "Çarpışan arabalar"),
            ("Carousel", "Atlıkarınca"), ("Ghost train", "Korku tüneli"), ("Carnival", "Karnaval"), ("Thrilling", "Heyecan verici"),
            ("Amazing", "Şaşırtıcı / Harika"), ("Terrifying", "Korkunç"), ("Dull", "Sıkıcı"), ("Horrible", "Berbat"),
            ("Crazy", "Çılgın"), ("Token", "Jeton"), ("Ticket", "Bilet"), ("Agree", "Katılmak"),
        ],
        "OCCUPATIONS": [
            ("Occupation", "Meslek"), ("Architect", "Mimar"), ("Engineer", "Mühendis"), ("Lawyer", "Avukat"),
            ("Manager", "Müdür"), ("Hairdresser", "Kuaför"), ("Tailor", "Terzi"), ("Mechanic", "Tamirci"),
            ("Salesman", "Satış görevlisi"), ("Accountant", "Muhasebeci"), ("Design", "Tasarlamak"), ("Defend", "Savunmak"),
            ("Repair", "Tamir etmek"), ("Sew", "Dikmek"), ("Build", "İnşa etmek"), ("Court", "Mahkeme"),
        ],
        "HOLIDAYS": [
            ("Holiday", "Tatil"), ("Seaside", "Deniz kenarı"), ("Sightseeing", "Gezi / Tur"), ("Sailing", "Yelken sporu"),
            ("Scuba diving", "Tüplü dalış"), ("Rafting", "Rafting"), ("Paragliding", "Yamaç paraşütü"), ("Pick fruit", "Meyve toplamak"),
            ("Shell", "Deniz kabuğu"), ("Sandcastle", "Kumdan kale"), ("Ancient", "Antik"), ("Forest", "Orman"),
            ("Lake", "Göl"), ("River", "Nehir"), ("Snowball", "Kartopu"), ("Enjoyable", "Keyifli"),
        ],
        "BOOKWORMS": [
            ("Bookworm", "Kitap kurdu"), ("Novel", "Roman"), ("Poetry", "Şiir"), ("Magazine", "Dergi"),
            ("Newspaper", "Gazete"), ("E-book", "Elektronik kitap"), ("Author", "Yazar"), ("Borrow", "Ödünç almak"),
            ("Lend", "Ödünç vermek"), ("Look up", "Sözlükten bakmak"), ("Bookshelf", "Kitaplık"), ("Drawer", "Çekmece"),
            ("Fireplace", "Şömine"), ("Painting", "Tablo"), ("Important", "Önemli"), ("Information", "Bilgi"),
        ],
        "SAVING THE PLANET": [
            ("Planet", "Gezegen"), ("Environment", "Çevre"), ("Pollution", "Kirlilik"), ("Recycle", "Geri dönüştürmek"),
            ("Reuse", "Tekrar kullanmak"), ("Reduce", "Azaltmak"), ("Waste", "İsraf etmek / Atık"), ("Unplug", "Fişten çekmek"),
            ("Turn off", "Kapatmak"), ("Cut down", "Kesmek (ağaç)"), ("Garbage", "Çöp"), ("Litter", "Çöp atmak"),
            ("Public transport", "Toplu taşıma"), ("Solar energy", "Güneş enerjisi"), ("Damage", "Zarar vermek"), ("Protect", "Korumak"),
        ],
        "DEMOCRACY": [
            ("Democracy", "Demokrasi"), ("Election", "Seçim"), ("Candidate", "Aday"), ("President", "Başkan"),
            ("Vote", "Oy vermek"), ("Ballot box", "Oy sandığı"), ("Campaign", "Kampanya"), ("Speech", "Konuşma"),
            ("Slogan", "Slogan"), ("Fair", "Adil"), ("Equal", "Eşit"), ("Respect", "Saygı duymak"),
            ("Support", "Desteklemek"), ("Result", "Sonuç"), ("Law", "Kanun"), ("Human rights", "İnsan hakları"),
        ],
    },
    "7": {
        "APPEARANCE AND PERSONALITY": [
            ("Appearance", "Dış görünüş"), ("Personality", "Kişilik"), ("Generous", "Cömert"), ("Stubborn", "İnatçı"),
            ("Selfish", "Bencil"), ("Honest", "Dürüst"), ("Outgoing", "Dışa dönük"), ("Punctual", "Dakik"),
            ("Easygoing", "Uyumlu"), ("Clumsy", "Sakar"), ("Thoughtful", "Düşünceli"), ("Forgetful", "Unutkan"),
            ("Attractive", "Çekici"), ("Overweight", "Fazla kilolu"), ("Well-built", "Yapılı / Kaslı"), ("Hazel", "Ela"),
        ],
        "SPORTS": [
            ("Individual", "Bireysel"), ("Equipment", "Ekipman"), ("Spectator", "Seyirci"), ("Opponent", "Rakip"),
            ("Draw", "Beraberlik"), ("Beat", "Yenmek"), ("Achieve", "Başarmak"), ("Medal", "Madalya"),
            ("Archery", "Okçuluk"), ("Bow", "Yay"), ("Arrow", "Ok"), ("Helmet", "Kask"),
            ("Train", "Antrenman yapmak"), ("Injury", "Sakatlık"), ("Championship", "Şampiyona"), ("Score", "Skor / Sayı yapmak"),
        ],
        "BIOGRAPHIES": [
            ("Biography", "Biyografi"), ("Award", "Ödül"), ("Prize", "Ödül / Mükafat"), ("Graduate", "Mezun olmak"),
            ("Grow up", "Büyümek"), ("Move", "Taşınmak"), ("Get married", "Evlenmek"), ("Retire", "Emekli olmak"),
            ("Invent", "İcat etmek"), ("Discover", "Keşfetmek"), ("Brilliant", "Parlak / Zeki"), ("Alone", "Yalnız"),
            ("Success", "Başarı"), ("Career", "Kariyer"), ("Celebrity", "Ünlü kişi"), ("Memory", "Anı / Hafıza"),
        ],
        "WILD ANIMALS": [
            ("Wild", "Vahşi"), ("Extinct", "Nesli tükenmiş"), ("Endangered", "Nesli tehlikede"), ("Habitat", "Doğal yaşam alanı"),
            ("Prey", "Av"), ("Predator", "Avcı hayvan"), ("Hunt", "Avlamak"), ("Mammal", "Memeli"),
            ("Reptile", "Sürüngen"), ("Herbivore", "Otçul"), ("Carnivore", "Etçil"), ("Poisonous", "Zehirli"),
            ("Cage", "Kafes"), ("Tusk", "Fil dişi"), ("Fur", "Kürk"), ("Survive", "Hayatta kalmak"),
        ],
        "TELEVISION": [
            ("Documentary", "Belgesel"), ("Commercial", "Reklam"), ("Soap opera", "Pembe dizi"), ("Sitcom", "Durum komedisi"),
            ("Quiz show", "Bilgi yarışması"), ("Talk show", "Sohbet programı"), ("News", "Haberler"), ("Director", "Yönetmen"),
            ("Remote control", "Uzaktan kumanda"), ("Channel", "Kanal"), ("Episode", "Bölüm"), ("couch potato", "Televizyon bağımlısı"),
            ("Violence", "Şiddet"), ("Suitable", "Uygun"), ("Amusing", "Eğlenceli"), ("Recommend", "Tavsiye etmek"),
        ],
        "CELEBRATIONS": [
            ("Celebration", "Kutlama"), ("Arrange", "Düzenlemek"), ("Organize", "Organize etmek"), ("Invite", "Davet etmek"),
            ("Attend", "Katılmak"), ("Refuse", "Reddetmek"), ("Accept", "Kabul etmek"), ("Guest list", "Davetli listesi"),
            ("Beverage", "İçecek"), ("Wrap", "Paketlemek"), ("Candle", "Mum"), ("Decorate", "Süslemek"),
            ("Fancy dress", "Kostüm partisi"), ("Farewell", "Veda"), ("Graduation", "Mezuniyet"), ("Host", "Ev sahibi"),
        ],
        "DREAMS": [
            ("Dream", "Hayal / Rüya"), ("Prediction", "Tahmin"), ("Future", "Gelecek"), ("Peaceful", "Huzurlu"),
            ("Receive", "Almak"), ("Imagine", "Hayal etmek"), ("Believe", "İnanmak"), ("Probably", "Muhtemelen"),
            ("Definitely", "Kesinlikle"), ("Abroad", "Yurt dışı"), ("Space", "Uzay"), ("Chip", "Çip"),
            ("Flying car", "Uçan araba"), ("Trick", "Hile / Numara"), ("Luck", "Şans"), ("Career", "Kariyer"),
        ],
        "PUBLIC BUILDINGS": [
            ("Public building", "Kamu binası"), ("Municipality", "Belediye"), ("Governor's office", "Valilik"), ("Art gallery", "Sanat galerisi"),
            ("Department store", "Büyük mağaza"), ("Amusement park", "Lunapark"), ("Bakery", "Fırın"), ("Chemist's", "Eczane"),
            ("Florist", "Çiçekçi"), ("Newsagent", "Gazete bayii"), ("Report", "Bildirmek"), ("Exhibition", "Sergi"),
            ("Witness", "Tanık"), ("Burglary", "Hırsızlık"), ("Painkiller", "Ağrı kesici"), ("Bill", "Fatura"),
        ],
        "ENVIRONMENT": [
            ("Global warming", "Küresel ısınma"), ("Greenhouse effect", "Sera etkisi"), ("Climate change", "İklim değişikliği"), ("Deforestation", "Ormansızlaşma"),
            ("Pesticide", "Tarım ilacı"), ("Fossil fuel", "Fosil yakıt"), ("Renewable", "Yenilenebilir"), ("Exhaust fume", "Egzoz dumanı"),
            ("Eco-friendly", "Çevre dostu"), ("Precaution", "Önlem"), ("Prevent", "Önlemek"), ("Destroy", "Yok etmek"),
            ("Increase", "Artmak"), ("Decrease", "Azalmak"), ("Threaten", "Tehdit etmek"), ("Balance", "Denge"),
        ],
        "PLANETS": [
            ("Planet", "Gezegen"), ("Solar system", "Güneş sistemi"), ("Universe", "Evren"), ("Galaxy", "Galaksi"),
            ("Orbit", "Yörünge"), ("Gravity", "Yer çekimi"), ("Satellite", "Uydu"), ("Comet", "Kuyruklu yıldız"),
            ("Meteor", "Göktaşı"), ("Spacecraft", "Uzay aracı"), ("Shuttle", "Mekik"), ("Launch", "Fırlatmak"),
            ("Observe", "Gözlemlemek"), ("Surface", "Yüzey"), ("Evidence", "Kanıt"), ("Dwarf", "Cüce"),
        ],
    },
    "8": {
        "FRIENDSHIP": [
            ("Friendship", "Arkadaşlık"), ("Buddy", "Kanka / Dost"), ("Count on", "Güvenmek"), ("Trust", "Güvenmek"),
            ("Back up", "Desteklemek"), ("Support", "Destek olmak"), ("Get on well", "İyi geçinmek"), ("Honest", "Dürüst"),
            ("Keep secret", "Sır tutmak"), ("Laid-back", "Rahat / Gamsız"), ("Arrogant", "Kibirli"), ("Sneaky", "Sinsi"),
            ("Slumber party", "Pijama partisi"), ("Reunion", "Yeniden buluşma"), ("Apologize", "Özür dilemek"), ("Opportunity", "Fırsat"),
        ],
        "TEEN LIFE": [
            ("Teenager", "Ergen / Genç"), ("Trendy", "Modaya uygun"), ("Casual", "Günlük kıyafet"), ("Snob", "Burnu havada"),
            ("Ridiculous", "Saçma / Gülünç"), ("Unbearable", "Katlanılmaz"), ("Terrific", "Müthiş"), ("Impressive", "Etkileyici"),
            ("Fond of", "Düşkün olmak"), ("Keen on", "Meraklı / İstekli olmak"), ("Campfire", "Kamp ateşi"), ("Compass", "Pusula"),
            ("Torch", "El feneri"), ("Equipment", "Ekipman"), ("Habit", "Alışkanlık"), ("Prefer", "Tercih etmek"),
        ],
        "IN THE KITCHEN": [
            ("Recipe", "Yemek tarifi"), ("Ingredient", "Malzeme"), ("Process", "Süreç / İşlem"), ("Peel", "Kabuğunu soymak"),
            ("Chop", "Doğramak"), ("Slice", "Dilimlemek"), ("Dice", "Küp küp doğramak"), ("Grate", "Rendelemek"),
            ("Mash", "Ezmek / Püre yapmak"), ("Knead", "Yoğurmak"), ("Whisk", "Çırpmak"), ("Sprinkle", "Serpmek"),
            ("Boil", "Haşlamak"), ("Roast", "Fırında kızartmak"), ("Steam", "Buharda pişirmek"), ("Sour", "Ekşi"),
        ],
        "ON THE PHONE": [
            ("Available", "Müsait"), ("Engaged", "Meşgul (hat)"), ("Hold on", "Hatta beklemek"), ("Hang up", "Telefonu kapatmak"),
            ("Put through", "Telefonu bağlamak"), ("Pick up", "Telefonu açmak"), ("Dial", "Numara çevirmek"), ("Extension", "Dahili numara"),
            ("Appointment", "Randevu"), ("Confirm", "Onaylamak"), ("Complain", "Şikayet etmek"), ("Delivery", "Teslimat"),
            ("Pros and cons", "Artılar ve eksiler"), ("Addiction", "Bağımlılık"), ("Rescue", "Kurtarmak"), ("memo", "Kısa not"),
        ],
        "THE INTERNET": [
            ("Attachment", "Ek dosya"), ("Browser", "Tarayıcı"), ("Search engine", "Arama motoru"), ("Account", "Hesap"),
            ("Password", "Şifre"), ("Log in", "Giriş yapmak"), ("Sign up", "Kayıt olmak"), ("Upload", "Yüklemek"),
            ("Download", "İndirmek"), ("Delete", "Silmek"), ("Confirm", "Onaylamak"), ("Connection", "Bağlantı"),
            ("Social network", "Sosyal ağ"), ("Comment", "Yorum"), ("Habit", "Alışkanlık"), ("Safety", "Güvenlik"),
        ],
        "ADVENTURES": [
            ("Adventure", "Macera"), ("Extreme sports", "Doğa / Uç sporlar"), ("Challenging", "Zorlayıcı"), ("Fascinating", "Büyüleyici"),
            ("Ambitious", "Hırslı"), ("Courage", "Cesaret"), ("Hang gliding", "Yelken kanat"), ("Bungee jumping", "Halatla atlama"),
            ("Caving", "Mağaracılık"), ("Kayaking", "Kano sporu"), ("Skydiving", "Serbest paraşüt"), ("Life jacket", "Can yeleği"),
            ("Paddle", "Kürek"), ("Instructor", "Eğitmen"), ("Risky", "Riskli"), ("Experience", "Deneyim"),
        ],
        "TOURISM": [
            ("Destination", "Varış noktası"), ("Attraction", "Turistik çekim yeri"), ("Accommodation", "Konaklama"), ("All-inclusive", "Her şey dahil"),
            ("Architecture", "Mimari"), ("Ancient", "Antik"), ("Historic", "Tarihi"), ("Cultural", "Kültürel"),
            ("Rural", "Kırsal"), ("Urban", "Kentsel"), ("Climate", "İklim"), ("Cuisine", "Mutfak kültürü"),
            ("Souvenir", "Hediyelik eşya"), ("Hospitable", "Misafirperver"), ("Incredible", "İnanılmaz"), ("Resort", "Tatil köyü"),
        ],
        "CHORES": [
            ("Chore", "Ev işi"), ("Responsibility", "Sorumluluk"), ("Duty", "Görev"), ("Obligation", "Zorunluluk"),
            ("Laundry", "Çamaşır"), ("Iron", "Ütü yapmak"), ("Vacuum", "Elektrik süpürgesiyle süpürmek"), ("Mop", "Paspaslamak"),
            ("Dust", "Toz almak"), ("Load", "Doldurmak (makine)"), ("Empty", "Boşaltmak"), ("Mow the lawn", "Çimleri biçmek"),
            ("Set the table", "Sofrayı kurmak"), ("Take out the garbage", "Çöpü çıkarmak"), ("Neat", "Düzenli"), ("Disturb", "Rahatsız etmek"),
        ],
        "SCIENCE": [
            ("Invention", "İcat"), ("Discovery", "Keşif"), ("Genius", "Dahi"), ("Experiment", "Deney"),
            ("Research", "Araştırma"), ("Test tube", "Deney tüpü"), ("Microscope", "Mikroskop"), ("Vaccine", "Aşı"),
            ("Cure", "Tedavi / Çare"), ("Bionic", "Biyonik"), ("Cell", "Hücre"), ("Gravity", "Yer çekimi"),
            ("Conduct", "Yürütmek (deney)"), ("Observe", "Gözlemlemek"), ("Explosion", "Patlama"), ("Contribution", "Katkı"),
        ],
        "NATURAL FORCES": [
            ("Natural disaster", "Doğal afet"), ("Earthquake", "Deprem"), ("Avalanche", "Çığ"), ("Landslide", "Toprak kayması"),
            ("Flood", "Sel"), ("Drought", "Kuraklık"), ("Hurricane", "Kasırga"), ("Tornado", "Hortum"),
            ("Tsunami", "Dev dalga"), ("Volcanic eruption", "Volkanik patlama"), ("Magnitude", "Büyüklük / Şiddet"), ("Survivor", "Hayatta kalan"),
            ("Victim", "Kurban / Kazazede"), ("Shortage", "Kıtlık"), ("Precaution", "Önlem"), ("Destructive", "Yıkıcı"),
        ],
    },
    "9": {
        "STUDYING ABROAD": [
            ("Abroad", "Yurt dışı"), ("Exchange student", "Değişim öğrencisi"), ("Scholarship", "Burs"), ("Dormitory", "Öğrenci yurdu"),
            ("Passport", "Pasaport"), ("Application", "Başvuru"), ("Bilingual", "İki dilli"), ("Fluent", "Akıcı"),
            ("Foreigner", "Yabancı"), ("Capital", "Başkent"), ("Architecture", "Mimari"), ("Accent", "Aksan"),
            ("Culture shock", "Kültür şoku"), ("Opportunity", "Fırsat"), ("Independent", "Bağımsız"), ("Schedule", "Program"),
        ],
        "MY ENVIRONMENT": [
            ("Neighborhood", "Mahalle"), ("Suburb", "Banliyö"), ("Facility", "Tesis / İmkan"), ("Cozy", "Rahat / Sıcak"),
            ("Spacious", "Ferah / Geniş"), ("Convenient", "Uygun / Elverişli"), ("Storey", "Kat (bina)"), ("Balcony", "Balkon"),
            ("Wardrobe", "Gardırop"), ("Cushion", "Minder"), ("Curtain", "Perde"), ("Sink", "Lavabo"),
            ("Quiet", "Sakin"), ("Crowded", "Kalabalık"), ("Location", "Konum"), ("Compare", "Karşılaştırmak"),
        ],
        "MOVIES": [
            ("Plot", "Konu / Kurgu"), ("Cast", "Oyuncu kadrosu"), ("Scene", "Sahne"), ("Soundtrack", "Film müziği"),
            ("Special effects", "Özel efektler"), ("Thrilling", "Heyecanlı"), ("Predictable", "Tahmin edilebilir"), ("Gripping", "Sürükleyici"),
            ("Masterpiece", "Başyapıt"), ("Blockbuster", "Gişe rekortmeni"), ("Trailer", "Fragman"), ("Subtitle", "Altyazı"),
            ("Award-winning", "Ödüllü"), ("Review", "Eleştiri / İnceleme"), ("Audience", "İzleyici"), ("Stunt", "Dublör sahnesi"),
        ],
        "HUMAN IN NATURE": [
            ("Wilderness", "Vahşi doğa"), ("Survival", "Hayatta kalma"), ("Shelter", "Barınak"), ("Wildlife", "Yaban hayatı"),
            ("Explorer", "Kaşif"), ("Endurance", "Dayanıklılık"), ("Courageous", "Cesur"), ("Adapt", "Uyum sağlamak"),
            ("Track", "İz sürmek"), ("Climb", "Tırmanmak"), ("Cliff", "Uçurum"), ("Valley", "Vadi"),
            ("Stream", "Dere"), ("Hazard", "Tehlike"), ("Equip", "Donatmak"), ("Protect", "Korumak"),
        ],
        "INSPIRATIONAL PEOPLE": [
            ("Inspirational", "İlham verici"), ("Role model", "Rol model"), ("Determine", "Kararlı olmak"), ("Overcome", "Üstesinden gelmek"),
            ("Obstacle", "Engel"), ("Passionate", "Tutkulu"), ("Talented", "Yetenekli"), ("Modest", "Mütevazı"),
            ("Charismatic", "Karizmatik"), ("Dedication", "Adanmışlık"), ("Humanitarian", "İnsancıl / Hayırsever"), ("Inspire", "İlham vermek"),
            ("Achievement", "Başarı"), ("Fame", "Şöhret"), ("Admire", "Hayran olmak"), ("Effort", "Çaba"),
        ],
        "BRIDGING CULTURES": [
            ("Culture", "Kültür"), ("Hospitality", "Misafirperverlik"), ("Custom", "Örf / Adet"), ("Tradition", "Gelenek"),
            ("Tip", "Bahşiş"), ("Check-in", "Kayıt / Giriş işlemi"), ("Boarding pass", "Biniş kartı"), ("Departure", "Kalkış"),
            ("Arrival", "Varış"), ("Gate", "Kapı"), ("Aisle seat", "Koridor koltuğu"), ("Window seat", "Cam kenarı koltuk"),
            ("Luggage", "Bagaj"), ("Monument", "Anıt"), ("Local", "Yerel"), ("Delicacy", "Özel lezzet"),
        ],
        "WORLD HERITAGE": [
            ("Heritage", "Miras"), ("Civilization", "Medeniyet"), ("Archaeology", "Arkeoloji"), ("Excavate", "Kazı yapmak"),
            ("Ruins", "Harabeler / Kalıntılar"), ("Tomb", "Anıt mezar"), ("Temple", "Tapınak"), ("Statue", "Heykel"),
            ("Preserve", "Muhafaza etmek"), ("Construct", "İnşa etmek"), ("Emperor", "İmparator"), ("Sacred", "Kutsal"),
            ("Wonder", "Dünya harikası"), ("Inscription", "Kitabe / Yazıt"), ("Structure", "Yapı"), ("Trade route", "Ticaret yolu"),
        ],
        "EMERGENCY AND HEALTH PROBLEMS": [
            ("Emergency", "Acil durum"), ("First aid", "İlk yardım"), ("Ambulance", "Ambulans"), ("Sprain", "Burkulmak"),
            ("Fracture", "Kırık"), ("Bleed", "Kanamak"), ("Faint", "Bayılmak"), ("Choke", "Boğulmak (nefes)"),
            ("Allergy", "Alerji"), ("Rash", "Döküntü / Kızarıklık"), ("Prescription", "Reçete"), ("Bandage", "Sargı bezi"),
            ("Precaution", "Önlem"), ("Dizzy", "头 dönmesi / Sersem"), ("Swollen", "Şişmiş"), ("Recover", "İyileşmek"),
        ],
        "INVITATIONS AND CELEBRATIONS": [
            ("Invitation", "Davet"), ("Ceremony", "Tören"), ("Anniversary", "Yıl dönümü"), ("Engagement", "Nişan"),
            ("Wedding", "Düğün"), ("Reception", "Kabul / Davet"), ("Refreshments", "İkramlar"), ("Throw a party", "Parti vermek"),
            ("Apologize", "Özür dilemek"), ("Fancy", "Şık / Gösterişli"), ("Venue", "Mekan"), ("Confirm", "Teyit etmek"),
            ("Delighted", "Memnun"), ("Available", "Müsait"), ("Postpone", "Ertelemek"), ("Celebrate", "Kutlamak"),
        ],
        "TELEVISION AND SOCIAL MEDIA": [
            ("Social media", "Sosyal medya"), ("Broadcast", "Yayın yapmak"), ("Influencer", "Etkileyici / Fenomen"), ("Viral", "Hızla yayılan"),
            ("Subscriber", "Abone"), ("Notification", "Bildirim"), ("Privacy", "Gizlilik"), ("Fake news", "Sahte haber"),
            ("Cyberbullying", "Siber zorbalık"), ("Addictive", "Bağımlılık yapıcı"), ("Interactive", "Etkileşimli"), ("Feedback", "Geri bildirim"),
            ("Commercial", "Ticari reklam"), ("Viewer", "İzleyici"), ("Content", "İçerik"), ("Trend", "Eğilim / Akım"),
        ],
    },
    "10": {
        "SCHOOL LIFE": [
            ("Compulsory", "Zorunlu"), ("Optional", "Seçmeli"), ("Curriculum", "Müfredat"), ("Extracurricular", "Müfredat dışı"),
            ("Assignment", "Ödev / Görev"), ("Revise", "Tekrar yapmak"), ("Term", "Dönem"), ("Principal", "Okul müdürü"),
            ("Attendance", "Devamlılık"), ("Strict", "Katı / Disiplinli"), ("Uniform", "Üniforma"), ("Laboratory", "Laboratuvar"),
            ("Club", "Kulüp"), ("Participate", "Katılmak"), ("Evaluate", "Değerlendirmek"), ("Success", "Başarı"),
        ],
        "PLANS": [
            ("Arrangement", "Plan / Düzenleme"), ("Intention", "Niyet"), ("Prediction", "Tahmin"), ("Deadline", "Son teslim tarihi"),
            ("Goal", "Hedef"), ("Ambition", "Hırs / İdeal"), ("Reserve", "Rezerve etmek"), ("Appointment", "Randevu"),
            ("Postpone", "Ertelemek"), ("Cancel", "İptal etmek"), ("Schedule", "Takvim / Planlamak"), ("Opportunity", "Fırsat"),
            ("Gradually", "Aşamalı olarak"), ("Definite", "Kesin"), ("Determine", "Belirlemek"), ("Upcoming", "Yaklaşan"),
        ],
        "LEGENDARY FIGURES": [
            ("Legendary", "Efsanevi"), ("Conquer", "Fethetmek"), ("Victory", "Zafer"), ("Battle", "Muharebe / Savaş"),
            ("Commander", "Komutan"), ("Independence", "Bağımsızlık"), ("Sacrifice", "Fedakarlık"), ("Heroic", "Kahramanca"),
            ("Patriot", "Vatansever"), ("Defeat", "Yenilgi / Yenmek"), ("Treaty", "Antlaşma"), ("Empire", "İmparatorluk"),
            ("Rule", "Hükmetmek"), ("Reputation", "İtibar / Ün"), ("Bravery", "Cesaret"), ("Memorial", "Anıt"),
        ],
        "TRADITIONS": [
            ("Tradition", "Gelenek"), ("Generation", "Nesil / Kuşak"), ("Ancestor", "Ata"), ("Handicraft", "El sanatı"),
            ("Copper", "Bakır"), ("Weave", "Dokumak"), ("Folk tale", "Halk hikayesi"), ("Inheritance", "Kalıt / Miras"),
            ("Preserve", "Korumak"), ("Habit", "Alışkanlık"), ("Modernize", "Modernleştirmek"), ("Ritual", "Ayin / Geleneksel tören"),
            ("Hospitality", "Konukseverlik"), ("Rural", "Kırsal"), ("Lifestyle", "Yaşam tarzı"), ("Vanish", "Ortadan kaybolmak"),
        ],
        "TRAVEL": [
            ("Itinerary", "Seyahat programı"), ("Destination", "Varış yeri"), ("Reservation", "Rezervasyon"), ("Vacancy", "Boş oda / Yer"),
            ("Round-trip", "Gidiş-dönüş"), ("One-way", "Tek yön"), ("Customs", "Gümrük"), ("Souvenir", "Hatıra eşya"),
            ("Guidebook", "Rehber kitap"), ("Breathtaking", "Nefes kesici"), ("Explore", "Keşfetmek"), ("Excursion", "Kısa gezi"),
            ("Delay", "Gecikme"), ("Baggage claim", "Bagaj teslim"), ("Hostel", "Ucuz konukevi"), ("Landmark", "Simge yapı"),
        ],
        "HELPFUL TIPS": [
            ("Advice", "Tavsiye"), ("Suggestion", "Öneri"), ("Consequence", "Sonuç"), ("Prevention", "Önleme"),
            ("Overcome", "Aşmak"), ("Concentrate", "Odaklanmak"), ("Stressful", "Stresli"), ("Balanced diet", "Dengeli beslenme"),
            ("Efficiency", "Verimlilik"), ("Precaution", "Tedbir"), ("Habit", "Alışkanlık"), ("Budget", "Bütçe"),
            ("Sensible", "Mantıklı"), ("Avoid", "Kaçınmak"), ("Improve", "Geliştirmek"), ("Solution", "Çözüm"),
        ],
        "FOOD AND FESTIVALS": [
            ("Festival", "Festival"), ("Cuisine", "Mutfak kültürü"), ("Ingredient", "İçerik / Malzeme"), ("Harvest", "Hasat"),
            ("Parade", "Geçit töreni"), ("Feast", "Ziyafet / Bayram"), ("Fireworks", "Havai fişek"), ("Lantern", "Fener"),
            ("Spice", "Baharat"), ("Bake", "Fırında pişirmek"), ("Simmer", "Kısık ateşte kaynatmak"), ("Serve", "Servis etmek"),
            ("Delicacy", "Nadir lezzet"), ("Celebrate", "Kutlamak"), ("Gather", "Toplanmak"), ("Regional", "Bölgesel"),
        ],
        "DIGITAL ERA": [
            ("Digital", "Dijital"), ("Innovation", "Yenilik"), ("Artificial intelligence", "Yapay zeka"), ("Device", "Cihaz"),
            ("Application", "Uygulama"), ("Access", "Erişmek"), ("Network", "Ağ"), ("Virtual reality", "Sanal gerçeklik"),
            ("Database", "Veri tabanı"), ("Cybersecurity", "Siber güvenlik"), ("Portable", "Taşınabilir"), ("Wireless", "Kablosuz"),
            ("Upgrade", "Yükseltmek"), ("Instant", "Anlık"), ("Transform", "Dönüştürmek"), ("Efficient", "Verimli"),
        ],
        "MODERN HEROES AND HEROINES": [
            ("Heroine", "Kadın kahraman"), ("Extraordinary", "Olağanüstü"), ("Courage", "Cesaret"), ("Selfless", "Özverili"),
            ("Inspire", "İlham vermek"), ("Charity", "Hayır kurumu"), ("Volunteer", "Gönüllü"), ("Contribution", "Katkı"),
            ("Award", "Ödül"), ("Overcome", "Üstesinden gelmek"), ("Dedicate", "Adamak"), ("Rescue", "Kurtarmak"),
            ("Admirable", "Takdire şayan"), ("Perseverance", "Azim"), ("Struggle", "Mücadele etmek"), ("Humankind", "İnsanlık"),
        ],
        "SHOPPING": [
            ("Bargain", "Kelepir / Pazarlık"), ("Discount", "İndirim"), ("Receipt", "Fiş / Makbuz"), ("Refund", "Para iadesi"),
            ("Exchange", "Değişim"), ("Fitting room", "Soyunma kabini"), ("Cashier", "Kasiyer"), ("Brand", "Marka"),
            ("Afford", "Maddi gücü yetmek"), ("Reasonable", "Makul"), ("Tight", "Dar"), ("Loose", "Bol"),
            ("Purchase", "Satın almak"), ("Customer", "Müşteri"), ("Warranty", "Garanti"), ("Trendy", "Modaya uygun"),
        ],
    },
    "11": {
        "FUTURE JOBS": [
            ("Utilize", "Yararlanmak"), ("Underestimate", "Küçümsemek"), ("Praise", "Övmek"), ("Notice", "Fark etmek"),
            ("Candidate", "Aday"), ("Qualification", "Nitelik / Yetkinlik"), ("Entrepreneur", "Girişimci"), ("Occupation", "Meslek"),
            ("Applicant", "Başvuran kişi"), ("Deadline", "Son başvuru tarihi"), ("Salary", "Maaş"), ("Promotion", "Terfi"),
            ("Permanent", "Kalıcı"), ("Temporary", "Geçici"), ("Flexible", "Esnek"), ("persuade", "İkna etmek"),
            ("Colleague", "İş arkadaşı"), ("Employee", "Çalışan"), ("Employer", "İşveren"), ("Resign", "İstifa etmek"),
            ("Competent", "Yetkin / Uzman"), ("Innovative", "Yenilikçi"), ("Require", "Gerektirmek"), ("Achieve", "Başarmak"),
        ],
        "HOBBIES AND SKILLS": [
            ("Talent", "Doğuştan yetenek"), ("Skill", "Beceri"), ("Gifted", "Üstün yetenekli"), ("Master", "Uzmanlaşmak"),
            ("Craft", "Zanaat"), ("Enthusiast", "Meraklı / Tutkun"), ("Leisure", "Boş vakit"), ("Calligraphy", "Hat sanatı"),
            ("Pottery", "Çömlekçilik"), ("Archery", "Okçuluk"), ("Knitting", "Örgü"), ("Persevere", "Sebat etmek"),
            ("Capable", "Yetenekli / Muktedir"), ("Passionate", "Tutkulu"), ("Improve", "Geliştirmek"), ("Patience", "Sabır"),
        ],
        "HARD TIMES": [
            ("Hardship", "Zorluk / Sıkıntı"), ("Poverty", "Yoksulluk"), ("Famine", "Kıtlık"), ("Drought", "Kuraklık"),
            ("Overcome", "Üstesinden gelmek"), ("Endure", "Dayanmak / Katlanmak"), ("Suffer", "Acı çekmek"), ("Struggle", "Çabalamak"),
            ("Survivor", "Hayatta kalan"), ("Depressing", "Moral bozucu"), ("Desperate", "Çaresiz"), ("Relief", "Rahatlama / Yardım"),
            ("Obstacle", "Engel"), ("Misfortune", "Talihsizlik"), ("Resilience", "Direnç / Esneklik"), ("Cope with", "Başa çıkmak"),
        ],
        "WHAT A LIFE": [
            ("Biography", "Yaşam öyküsü"), ("Milestone", "Dönüm noktası"), ("Accomplishment", "Başarı"), ("Pioneer", "Öncü"),
            ("Genius", "Dahi"), ("Remarkable", "Dikkat çekici"), ("Influence", "Etkilemek"), ("Legacy", "Miras"),
            ("Nobel Prize", "Nobel Ödülü"), ("Devote", "Adamak"), ("Inventive", "Yaratıcı"), ("Obstinate", "İnatçı"),
            ("Distinguished", "Seçkin"), ("Fame", "Ün"), ("Childhood", "Çocukluk"), ("Contribution", "Katkı"),
        ],
        "BACK TO THE PAST": [
            ("Regret", "Pişman olmak"), ("Hindsight", "Sonradan kavrama"), ("Nostalgia", "Geçmiş özlemi"), ("Criticize", "Eleştirmek"),
            ("Blame", "Suçlamak"), ("Mistake", "Hata"), ("Consequence", "Sonuç"), ("Opportunity", "Fırsat"),
            ("Forgive", "Affetmek"), ("Apologize", "Özür dilemek"), ("Memory", "Hatıra"), ("Decision", "Karar"),
            ("Fault", "Kabahat"), ("Prevent", "Önlemek"), ("Realize", "Farkına varmak"), ("Wasted", "Boşa harcanmış"),
        ],
        "OPEN YOUR HEART": [
            ("Empathy", "Empati"), ("Compassion", "Şefkat / Merhamet"), ("Generosity", "Cömertlik"), ("Charity", "Hayırseverlik"),
            ("Donate", "Bağışlamak"), ("Volunteer", "Gönüllü olmak"), ("Gratitude", "Minnettarlık"), ("Kindness", "Nezaket"),
            ("Supportive", "Destekleyici"), ("Conscience", "Vicdan"), ("Altruism", "Fedakarlık"), ("Appreciate", "Takdir etmek"),
            ("Hospitality", "Misafirperverlik"), ("Solidarity", "Dayanışma"), ("Sympathy", "Sempati / Halden anlama"), ("Selfish", "Bencil"),
        ],
        "FACTS ABOUT TURKEY": [
            ("Heritage", "Kültürel miras"), ("Civilization", "Uygarlık"), ("Peninsula", "Yarımada"), ("Strait", "Boğaz"),
            ("Monument", "Anıt"), ("Hospitality", "Konukseverlik"), ("Cuisine", "Mutfak kültürü"), ("Export", "İhraç etmek"),
            ("Import", "İthal etmek"), ("Landmark", "Simge yapı"), ("Diversity", "Çeşitlilik"), ("Population", "Nüfus"),
            ("Region", "Bölge"), ("Fertile", "Verimli (toprak)"), ("Ancient", "Antik"), ("Attraction", "Çekim merkezi"),
        ],
        "SPORTS": [
            ("Tournament", "Turnuva"), ("Championship", "Şampiyona"), ("Endurance", "Dayanıklılık"), ("Stamina", "Güç / Direnç"),
            ("Referee", "Hakem"), ("Opponent", "Rakip"), ("Spectator", "İzleyici"), ("Rivalry", "Rekabet"),
            ("Disqualify", "Diskalifiye etmek"), ("Fair play", "Dürüst oyun"), ("Defeat", "Mağlup etmek"), ("Trophy", "Kupa"),
            ("Paragliding", "Yamaç paraşütü"), ("Mountaineering", "Dağcılık"), ("Dedication", "Adanmışlık"), ("Workout", "Antrenman"),
        ],
        "MY FRIENDS": [
            ("Loyalty", "Sadakat"), ("Trustworthy", "Güvenilir"), ("Sincere", "Samimi"), ("Dependable", "Güvenilir / Sağlam"),
            ("Affection", "Sevgi / Şefkat"), ("Companionship", "Yoldaşlık"), ("Betray", "İhanet etmek"), ("Confide", "Sır açmak"),
            ("Mutual", "Karşılıklı"), ("Bond", "Bağ"), ("Supportive", "Destekleyici"), ("Jealous", "Kıskanç"),
            ("Tolerant", "Hoşgörülü"), ("Quarrel", "Tartışmak"), ("Reconcile", "Barışmak"), ("Extrovert", "Dışa dönük"),
        ],
        "VALUES AND NORMS": [
            ("Value", "Değer"), ("Norm", "Toplumsal kural"), ("Ethics", "Etik / Ahlak"), ("Morality", "Ahlak"),
            ("Justice", "Adalet"), ("Honesty", "Dürüstlük"), ("Integrity", "Doğruluk / Bütünlük"), ("Respect", "Saygı"),
            ("Tolerance", "Hoşgörü"), ("Equality", "Eşitlik"), ("Discrimination", "Ayrımcılık"), ("Prejudice", "Ön yargı"),
            ("Courtesy", "Nezaket"), ("Dignity", "Onur / Haysiyet"), ("Conscience", "Vicdan"), ("Responsibility", "Sorumluluk"),
        ],
    },
    "12": {
        "MUSIC": [
            ("Melody", "Melodi / Ezgi"), ("Rhythm", "Ritim"), ("Harmony", "Uyum / Armoni"), ("Lyrics", "Şarkı sözleri"),
            ("Composer", "Besteci"), ("Conductor", "Orkestra şefi"), ("Genre", "Tür"), ("Masterpiece", "Başyapıt"),
            ("Soothing", "Rahatlatıcı"), ("Upbeat", "Hareketli / Neşeli"), ("Instrument", "Enstrüman"), ("Performance", "Performans"),
            ("Rehearsal", "Prova"), ("Audience", "Dinleyici kitlesi"), ("Inspire", "İlham vermek"), ("Acoustic", "Akustik"),
        ],
        "FRIENDSHIP": [
            ("Intimate", "Samimi / Yakın"), ("Loyal", "Sadık"), ("Unconditional", "Koşulsuz"), ("Empathy", "Empati"),
            ("Reliable", "Güvenilir"), ("Conflict", "Çatışma"), ("Compromise", "Uzlaşmak"), ("Harmony", "Uyum"),
            ("Devoted", "Fedakar / Sadık"), ("Candid", "Açık sözlü"), ("Hypocrite", "İkiyüzlü"), ("Superficial", "Yüzeysel"),
            ("Attachment", "Bağlılık"), ("Acquaintance", "Tanıdık"), ("Quarrel", "Kavga etmek"), ("Maintain", "Sürdürmek"),
        ],
        "HUMAN RIGHTS": [
            ("Dignity", "İnsan onuru"), ("Equality", "Eşitlik"), ("Liberty", "Özgürlük"), ("Justice", "Adalet"),
            ("Discrimination", "Ayrımcılık"), ("Violation", "İhlal"), ("Refugee", "Mülteci"), ("Conscience", "Vicdan"),
            ("Freedom of speech", "İfade özgürlüğü"), ("Prejudice", "Ön yargı"), ("Racism", "Irkçılık"), ("Exploit", "Sömürmek"),
            ("Advocate", "Savunmak"), ("Deprive", "Mahrum bırakmak"), ("Constitution", "Anayasa"), ("Fairness", "Adillik"),
        ],
        "COMING SOON": [
            ("Artificial intelligence", "Yapay zeka"), ("Robotics", "Robot bilimi"), ("Breakthrough", "Çığır açan buluş"), ("Virtual", "Sanal"),
            ("Autonomous", "Otonom / Kendi kendine"), ("Predict", "Öngörmek"), ("Inevitable", "Kaçınılmaz"), ("Transform", "Dönüştürmek"),
            ("Nanotechnology", "Nanoteknoloji"), ("Simulation", "Simülasyon"), ("Sustainable", "Sürdürülebilir"), ("Cybernetics", "Sibernetik"),
            ("Obsolescence", "Eskime"), ("Innovative", "Yenilikçi"), ("Colonize", "Kolonileştirmek"), ("Algorithm", "Algoritma"),
        ],
        "PSYCHOLOGY": [
            ("Anxiety", "Kaygı"), ("Depression", "Depresyon"), ("Mood", "Ruh hali"), ("Perception", "Algı"),
            ("Subconscious", "Bilinçaltı"), ("Trauma", "Travma"), ("Therapy", "Terapi"), ("Resilience", "Psikolojik sağlamlık"),
            ("Self-esteem", "Öz saygı"), ("Frustration", "Hayal kırıklığı"), ("Overwhelmed", "Bunalmış"), ("Cope", "Başa çıkmak"),
            ("Motive", "Güdü / Neden"), ("Cognitive", "Bilişsel"), ("Behavior", "Davranış"), ("Empathy", "Empati"),
        ],
        "FAVORS": [
            ("Favor", "İyilik / Rica"), ("Appreciate", "Minnettar olmak"), ("Gratitude", "Şükran"), ("Obliged", "Minnettar / Mecbur"),
            ("Assist", "Yardım etmek"), ("Count on", "Güvenmek"), ("Generous", "Cömert"), ("Hesitate", "Tereddüt etmek"),
            ("Volunteer", "Gönüllü olmak"), ("Burdensome", "Yük olan"), ("Cooperate", "İş birliği yapmak"), ("Reciprocal", "Karşılıklı"),
            ("Lend a hand", "Yardım eli uzatmak"), ("Turn down", "Geri çevirmek"), ("Grant", "Kabul etmek / Vermek"), ("Relieve", "Rahatlatmak"),
        ],
        "NEWS STORIES": [
            ("Headline", "Manşet"), ("Breaking news", "Son dakika haberi"), ("Journalist", "Gazeteci"), ("Correspondent", "Muhabir"),
            ("Eyewitness", "Görgü tanığı"), ("Columnist", "Köşe yazarı"), ("Censorship", "Sansür"), ("Objective", "Tarafsız"),
            ("Biased", "Taraflı"), ("Broadcast", "Yayınlamak"), ("Investigate", "Soruşturmak"), ("Rumor", "Söylenti"),
            ("Source", "Kaynak"), ("Circulation", "Tiraj"), ("Incident", "Olay"), ("Press", "Basın"),
        ],
        "ALTERNATIVE ENERGY": [
            ("Renewable", "Yenilenebilir"), ("Solar panel", "Güneş paneli"), ("Wind turbine", "Rüzgar türbini"), ("Geothermal", "Jeotermal"),
            ("Hydroelectric", "Hidroelektrik"), ("Biomass", "Biyokütle"), ("Fossil fuel", "Fosil yakıt"), ("Emission", "Salınım / Emisyon"),
            ("Carbon footprint", "Karbon ayak izi"), ("Sustainable", "Sürdürülebilir"), ("Deplete", "Tüketmek"), ("Conserve", "Korumak / Tasarruf etmek"),
            ("Eco-friendly", "Çevre dostu"), ("Efficiency", "Verimlilik"), ("Pollutant", "Kirletici madde"), ("Harness", "Kullanmak (enerji)"),
        ],
        "TECHNOLOGY": [
            ("Cutting-edge", "Son teknoloji"), ("Gadget", "Küçük teknolojik alet"), ("Automation", "Otomasyon"), ("Encryption", "Şifreleme"),
            ("Cloud computing", "Bulut bilişim"), ("Surveillance", "Gözetim"), ("Addiction", "Bağımlılık"), ("Malware", "Kötü amaçlı yazılım"),
            ("Interface", "Arayüz"), ("Revolutionize", "Devrim yaratmak"), ("Obsolete", "Modası geçmiş"), ("Compatibility", "Uyumluluk"),
            ("Bandwidth", "Bant genişliği"), ("Browse", "Gezinmek"), ("Install", "Kurmak"), ("Backup", "Yedekleme"),
        ],
        "MANNERS": [
            ("Etiquette", "Görgü kuralları"), ("Politeness", "Nezaket"), ("Courtesy", "Kibarlık"), ("Respectful", "Saygılı"),
            ("Inconsiderate", "Düşüncesiz"), ("Impudent", "Küstah"), ("Hospitable", "Misafirperver"), ("Gratitude", "Teşekkür / Minnet"),
            ("Apologize", "Özür dilemek"), ("Interrupt", "Sözünü kesmek"), ("Customary", "Alışılmış / Geleneksel"), ("Dignified", "Ağırbaşlı"),
            ("Offend", "Kırmak / İncitmek"), ("Tactful", "İnce düşünceli"), ("Modesty", "Alçak gönüllülük"), ("Appropriate", "Uygun"),
        ],
    },
}

# Her sınıf için KALIP (Phrases / Expressions) çiftleri (ünitelere dağıtılır)
RAW_PHRASES = {
    "2": [
        ("What is your name?", "Adın ne?"), ("My name is Ali.", "Benim adım Ali."),
        ("How are you?", "Nasılsın?"), ("I am fine, thank you.", "İyiyim, teşekkür ederim."),
        ("Nice to meet you.", "Tanıştığımıza memnun oldum."), ("Open the door, please.", "Lütfen kapıyı aç."),
        ("Close the window.", "Pencereyi kapat."), ("Stand up, please.", "Lütfen ayağa kalk."),
        ("Sit down, please.", "Lütfen otur."), ("How many pencils?", "Kaç tane kurşun kalem?"),
        ("How old are you?", "Kaç yaşındasın?"), ("I am eight years old.", "Sekiz yaşındayım."),
        ("What colour is it?", "O ne renk?"), ("It is red and blue.", "O kırmızı ve mavi."),
        ("Let's play a game!", "Hadi bir oyun oynayalım!"), ("Do you swing?", "Salıncakta sallanır mısın?"),
        ("Touch your nose!", "Burnuna dokun!"), ("Raise your hand!", "Elini kaldır!"),
        ("Where is the cat?", "Kedi nerede?"), ("It is on the table.", "O masanın üstünde."),
        ("I like apples.", "Elmayı severim."), ("I don't like bananas.", "Muzu sevmem."),
        ("I can swim.", "Yüzebilirim."), ("Birds can fly.", "Kuşlar uçabilir."),
    ],
    "3": [
        ("Spell your name, please.", "Adını harf harf kodla lütfen."), ("Have a nice day!", "İyi günler!"),
        ("See you tomorrow!", "Yarın görüşürüz!"), ("Who is she?", "O (kız) kim?"),
        ("She is my mother.", "O benim annem."), ("He is my grandfather.", "O benim büyükbabam."),
        ("Can you run fast?", "Hızlı koşabilir misin?"), ("Yes, I can.", "Evet, yapabilirim."),
        ("No, I can't.", "Hayır, yapamam."), ("Are you happy today?", "Bugün mutlu musun?"),
        ("I feel energetic.", "Enerjik hissediyorum."), ("Let's watch a cartoon.", "Hadi çizgi film izleyelim."),
        ("How many toys have you got?", "Kaç tane oyuncağın var?"), ("I have got a red kite.", "Kırmızı bir uçurtmam var."),
        ("Where is the kettle?", "Su ısıtıcısı nerede?"), ("It is in the kitchen.", "Mutfağın içinde."),
        ("Is there a sofa?", "Orada bir kanepe var mı?"), ("Where is the bank?", "Banka nerede?"),
        ("I am at the hospital.", "Hastanedeyim."), ("How can I go to Ankara?", "Ankara'ya nasıl gidebilirim?"),
        ("You can go by train.", "Trenle gidebilirsin."), ("How is the weather?", "Hava nasıl?"),
        ("It is rainy and cold.", "Hava yağmurlu ve soğuk."), ("I love nature and animals.", "Doğayı ve hayvanları severim."),
    ],
    "4": [
        ("May I come in?", "İçeri girebilir miyim?"), ("Give me the ruler, please.", "Bana cetveli ver lütfen."),
        ("Clean the board, please.", "Lütfen tahtayı temizle."), ("Be quiet, please.", "Lütfen sessiz olun."),
        ("Where are you from?", "Nerelisin?"), ("I am from Turkey.", "Türkiyeliyim."),
        ("What nationality are you?", "Milliyetin nedir?"), ("Whose guitar is this?", "Bu kimin gitarı?"),
        ("Can he ride a bike?", "O bisiklet sürebilir mi?"), ("I like reading comics.", "Çizgi roman okumayı severim."),
        ("Pardon me?", "Afedersiniz / Efendim?"), ("Say that again, please.", "Lütfen tekrar söyler misin?"),
        ("What time do you wake up?", "Saat kaçta uyanırsın?"), ("I wake up at seven o'clock.", "Saat yedide uyanırım."),
        ("Where is the test tube?", "Deney tüpü nerede?"), ("Don't mix the blue and red!", "Mavi ve kırmızıyı karıştırma!"),
        ("What is your job?", "Mesleğin nedir?"), ("He works at a hospital.", "O bir hastanede çalışır."),
        ("Can I borrow your umbrella?", "Şemsiyeni ödünç alabilir miyim?"), ("Put on your coat!", "Montunu giy!"),
        ("What does she look like?", "O nasıl görünür (dış görünüşü)?"), ("She has got curly hair.", "Onun kıvırcık saçları var."),
        ("Would you like some soup?", "Biraz çorba ister misin?"), ("Yes, please. I am hungry.", "Evet lütfen. Açım."),
    ],
    "5": [
        ("What are your favourite classes?", "En sevdiğin dersler nelerdir?"), ("How many languages do you speak?", "Kaç dil konuşuyorsun?"),
        ("Excuse me, how can I get to the pharmacy?", "Afedersiniz, eczaneye nasıl gidebilirim?"), ("Go straight ahead and turn left.", "Düz git ve sola dön."),
        ("It is opposite the post office.", "Postanenin karşısında."), ("Are you good at playing chess?", "Satranç oynamakta iyi misin?"),
        ("What time does your school start?", "Okulun saat kaçta başlıyor?"), ("How often do you brush your teeth?", "Ne sıklıkla dişlerini fırçalarsın?"),
        ("What is the matter with you?", "Neyin var / Sorun nedir?"), ("I have a terrible toothache.", "Korkunç bir diş ağrım var."),
        ("You should see a dentist.", "Bir diş hekimine görünmelisin."), ("Get well soon!", "Geçmiş olsun!"),
        ("What kind of movies do you like?", "Ne tür filmleri seversin?"), ("What is the movie about?", "Film ne hakkında?"),
        ("When is your birthday?", "Doğum günün ne zaman?"), ("Can I throw a birthday party?", "Doğum günü partisi verebilir miyim?"),
        ("How about going jogging today?", "Bugün tempolu koşuya gitmeye ne dersin?"), ("That sounds great!", "Kulağa harika geliyor!"),
        ("Can we adopt a puppy?", "Bir yavru köpek sahiplenebilir miyiz?"), ("The vet is examining the rabbit.", "Veteriner tavşanı muayene ediyor."),
        ("How do you celebrate Republic Day?", "Cumhuriyet Bayramı'nı nasıl kutlarsınız?"), ("We decorate our classrooms with flags.", "Sınıflarımızı bayraklarla süsleriz."),
    ],
    "6": [
        ("What do you do after school?", "Okuldan sonra ne yaparsın?"), ("I usually take a nap and rest.", "Genellikle şekerleme yapar ve dinlenirim."),
        ("Can I have some cheese and olives?", "Biraz peynir ve zeytin alabilir miyim?"), ("Enjoy your breakfast!", "Afiyet olsun (kahvaltı)!"),
        ("Downtown is more crowded than the village.", "Şehir merkezi köyden daha kalabalıktır."), ("Skyscrapers are higher than houses.", "Gökdelenler evlerden daha yüksektir."),
        ("How do you feel on rainy days?", "Yağmurlu günlerde nasıl hissedersin?"), ("I feel sleepy and moody.", "Uykulu ve huysuz hissediyorum."),
        ("What do you think about roller coasters?", "Hız trenleri hakkında ne düşünüyorsun?"), ("I think they are thrilling!", "Bence onlar çok heyecan verici!"),
        ("When were you born?", "Ne zaman doğdun?"), ("What can a tailor do?", "Bir terzi ne yapabilir?"),
        ("He can sew nice dresses.", "Güzel elbiseler dikebilir."), ("Where did you go last summer?", "Geçen yaz nereye gittin?"),
        ("We tried scuba diving in Antalya.", "Antalya'da tüplü dalış denedik."), ("I borrowed a novel from the library.", "Kütüphaneden bir roman ödünç aldım."),
        ("What should we do to save our planet?", "Gezegenimizi kurtarmak için ne yapmalıyız?"), ("We shouldn't waste water and energy.", "Su ve enerjiyi israf etmemeliyiz."),
        ("Don't forget to unplug the TV!", "Televizyonun fişini çekmeyi unutma!"), ("Who is your candidate in the election?", "Seçimdeki adayın kim?"),
        ("Everybody should respect the election results.", "Herkes seçim sonuçlarına saygı duymalıdır."), ("We prepared an election campaign poster.", "Bir seçim kampanyası afişi hazırladık."),
    ],
    "7": [
        ("What is your best friend like?", "En iyi arkadaşın nasıl biridir (kişilik)?"), ("She is generous and honest.", "O cömert ve dürüsttür."),
        ("How often do you train for archery?", "Okçuluk için ne sıklıkla antrenman yaparsın?"), ("The match ended in a draw.", "Maç berabere bitti."),
        ("Where did Aziz Sancar graduate from?", "Aziz Sancar nereden mezun oldu?"), ("He won the Nobel Prize in Chemistry.", "Kimya dalında Nobel Ödülü'nü kazandı."),
        ("We should protect endangered wild animals.", "Nesli tehlikede olan vahşi hayvanları korumalıyız."), ("People shouldn't destroy animal habitats.", "İnsanlar hayvanların yaşam alanlarını yok etmemeli."),
        ("I prefer watching documentaries to soap operas.", "Belgesel izlemeyi pembe dizilere tercih ederim."), ("Would you like to come to my graduation party?", "Mezuniyet partime gelmek ister misin?"),
        ("Why don't we arrange a surprise party?", "Neden sürpriz bir parti düzenlemiyoruz?"), ("Do you think people will live on Mars?", "İnsanların Mars'ta yaşayacağını düşünüyor musun?"),
        ("I will definitely travel abroad in the future.", "Gelecekte kesinlikle yurt dışına seyahat edeceğim."), ("You may go to the municipality to ask.", "Sormak için belediyeye gidebilirsin."),
        ("I went to the art gallery to see the exhibition.", "Sergiyi görmek için sanat galerisine gittim."), ("We must take precautions against global warming.", "Küresel ısınmaya karşı önlemler almalıyız."),
        ("We have to use renewable energy sources.", "Yenilenebilir enerji kaynakları kullanmak zorundayız."), ("Jupiter is the largest planet in the solar system.", "Jüpiter güneş sistemindeki en büyük gezegendir."),
    ],
    "8": [
        ("Are you doing anything tonight?", "Bu akşam bir şey yapıyor musun?"), ("I'd love to, but I must study for my exam.", "Çok isterdim ama sınavıma çalışmalıyım."),
        ("A true friend always backs you up.", "Gerçek bir arkadaş her zaman seni destekler."), ("We get on well with each other.", "Birbirimizle iyi geçiniriz."),
        ("To me, classical music is unbearable.", "Bana göre klasik müzik katlanılmazdır."), ("First, peel and chop the onions.", "Önce soğanları soyun ve doğrayın."),
        ("Could you put me through to the manager?", "Beni müdüre bağlayabilir misiniz?"), ("Hold on a moment, I'll check if she is available.", "Bir dakika hatta kalın, müsait mi kontrol edeceğim."),
        ("What do you mean by saying that?", "Bunu söyleyerek ne demek istiyorsun?"), ("Never share your password with strangers online.", "Şifrenizi internette yabancılarla asla paylaşmayın."),
        ("I would rather go rafting than caving.", "Rafting yapmayı mağaracılığa tercih ederim."), ("Have you ever visited an ancient city?", "Hiç antik bir şehri ziyaret ettin mi?"),
        ("Who is responsible for setting the table?", "Sofrayı kurmaktan kim sorumlu?"), ("It is necessary to share household chores.", "Ev işlerini paylaşmak gereklidir."),
        ("Scientists are looking for a cure for the disease.", "Bilim insanları hastalık için bir tedavi arıyorlar."), ("What should we do during an earthquake?", "Deprem sırasında ne yapmalıyız?"),
    ],
    "9": [
        ("Excuse me, how can I get to the student dormitory?", "Afedersiniz, öğrenci yurduna nasıl gidebilirim?"), ("Being bilingual gives you great opportunities.", "İki dilli olmak size harika fırsatlar sunar."),
        ("My new neighborhood is quieter than the city center.", "Yeni mahallem şehir merkezinden daha sakin."), ("What is the plot of this science fiction movie?", "Bu bilim kurgu filminin konusu nedir?"),
        ("Wilderness explorers need courage and endurance.", "Vahşi doğa kaşiflerinin cesaret ve dayanıklılığa ihtiyacı vardır."), ("She overcame all obstacles with determination.", "Kararlılıkla tüm engellerin üstesinden geldi."),
        ("May I see your passport and boarding pass?", "Pasaportunuzu ve biniş kartınızı görebilir miyim?"), ("Would you like an aisle seat or a window seat?", "Koridor koltuğu mu yoksa cam kenarı mı istersiniz?"),
        ("Göbeklitepe is one of the oldest temples in history.", "Göbeklitepe tarihteki en eski tapınaklardan biridir."), ("We must preserve cultural heritage for future generations.", "Kültürel mirası gelecek nesiller için korumalıyız."),
        ("In case of an emergency, call the ambulance immediately.", "Acil bir durumda derhal ambulansı arayın."), ("We are throwing a farewell party on Saturday evening.", "Cumartesi akşamı bir veda partisi veriyoruz."),
    ],
    "10": [
        ("How long have you been a member of the science club?", "Ne zamandır bilim kulübünün üyesisin?"), ("We are going to revise for the final exams tomorrow.", "Yarın final sınavları için tekrar yapacağız."),
        ("They fought heroically for their independence.", "Bağımsızlıkları için kahramanca savaştılar."), ("People used to weave carpets by hand in the past.", "İnsanlar geçmişte halıları elle dokurlardı."),
        ("I have already booked a round-trip flight ticket.", "Çoktan bir gidiş-dönüş uçak bileti ayırtım."), ("If you want to stay fit, you should eat a balanced diet.", "Formda kalmak istiyorsan dengeli beslenmelisin."),
        ("Traditional dishes are served during the harvest festival.", "Hasat festivali boyunca geleneksel yemekler servis edilir."), ("Artificial intelligence is transforming the digital era.", "Yapay zeka dijital çağı dönüştürüyor."),
        ("If I were a superhero, I would help people in need.", "Bir süper kahraman olsaydım, ihtiyaç sahiplerine yardım ederdim."), ("Can I get a refund if keep the receipt?", "Fişi saklarsam para iadesi alabilir miyim?"),
    ],
    "11": [
        ("Applicants must submit their CVs before the deadline.", "Başvuranlar özgeçmişlerini son tarihten önce teslim etmelidir."), ("She is not only competent but also innovative.", "O sadece yetkin değil aynı zamanda yenilikçidir."),
        ("He is gifted in playing traditional musical instruments.", "Geleneksel müzik aletlerini çalmakta üstün yeteneklidir."), ("People had endured great hardships during the war.", "İnsanlar savaş sırasında büyük zorluklara göğüs germişlerdi."),
        ("His scientific accomplishments left a lasting legacy.", "Bilimsel başarıları kalıcı bir miras bıraktı."), ("I wish I hadn't wasted so much time in the past.", "Keşke geçmişte bu kadar çok zamanı boşa harcamasaydım."),
        ("You should have apologized to her for your mistake.", "Hatan için ondan özür dilemeliydin."), ("If we had shown more empathy, we could have helped them.", "Daha fazla empati gösterseydik onlara yardım edebilirdik."),
        ("Turkey is famous for its hospitality and historical monuments.", "Türkiye misafirperverliği ve tarihi anıtlarıyla ünlüdür."), ("Mutual trust and loyalty are essential in friendship.", "Karşılıklı güven ve sadakat arkadaşlıkta şarttır."),
    ],
    "12": [
        ("Soothing melodies help people relieve daily stress.", "Rahatlatıcı melodiler insanların günlük stresi azaltmasına yardımcı olur."), ("A true friendship requires unconditional trust and empathy.", "Gerçek bir dostluk koşulsuz güven ve empati gerektirir."),
        ("Everyone deserves to live with dignity and equality.", "Herkes onurlu ve eşit bir şekilde yaşamayı hak eder."), ("Human rights violations must be prevented globally.", "İnsan hakları ihlalleri küresel olarak önlenmelidir."),
        ("Autonomous vehicles will revolutionize public transportation.", "Otonom araçlar toplu taşımada devrim yaratacaktır."), ("Building psychological resilience helps us cope with anxiety.", "Psikolojik sağlamlık kazanmak kaygıyla başa çıkmamıza yardım eder."),
        ("Would you mind lending me a hand with this project?", "Bu projede bana yardım eli uzatmanın bir sakıncası var mı?"), ("I really appreciate your generous support.", "Cömert desteğinizi gerçekten takdir ediyorum."),
        ("Journalists should report news stories objectively.", "Gazeteciler haber hikayelerini tarafsızca bildirmelidir."), ("Switching to renewable energy reduces our carbon footprint.", "Yenilenebilir enerjiye geçmek karbon ayak izimizi azaltır."),
        ("It is impolite to interrupt someone while they are speaking.", "Biri konuşurken sözünü kesmek nezaketsizliktir."), ("Good manners and courtesy build mutual respect in society.", "İyi görgü kuralları ve nezaket toplumda karşılıklı saygıyı inşa eder."),
    ],
}

# B1_VOCABULARY geriye dönük uyumluluk için korunur
B1_VOCABULARY = [
    {"word": "Utilize", "type": "KELİME", "options": ["Yararlanmak", "Küçümsemek", "Övmek", "Fark etmek"]},
    {"word": "Underestimate", "type": "KELİME", "options": ["Küçümsemek", "Yararlanmak", "Övmek", "Desteklemek"]},
    {"word": "Praise", "type": "KELİME", "options": ["Övmek", "Eleştirmek", "Küçümsemek", "Reddetmek"]},
    {"word": "Notice", "type": "KELİME", "options": ["Fark etmek", "Unutmak", "Gizlemek", "Ertelemek"]},
]


# Her sınıf seviyesine uygun ekstra benzersiz İngilizce -> Türkçe MEB müfredat kelimeleri
# (Her kelime yalnızca 1 kez sorulur: Üstte İngilizcesi, şıklarda Türkçesi)
GRADE_SUPPLEMENT_WORDS = {
    "2": [
        ("Classroom", "Sınıf"), ("Blackboard", "Kara tahta"), ("Chalk", "Tebeşir"), ("Map", "Harita"),
        ("Globe", "Yerküre"), ("Calendar", "Takvim"), ("Clock", "Saat"), ("Computer", "Bilgisayar"),
        ("Keyboard", "Klavye"), ("Mouse", "Fare"), ("Screen", "Ekran"), ("Speaker", "Hoparlör"),
        ("Headphones", "Kulaklık"), ("Lamp", "Lamba"), ("Bell", "Zil"), ("Flag", "Bayrak"),
        ("Picture", "Resim"), ("Poster", "Afiş"), ("Basket", "Sepet"), ("Box", "Kutu"),
        ("Bottle", "Şişe"), ("Glass", "Bardak"), ("Cup", "Fincan"), ("Plate", "Tabak"),
        ("Fork", "Çatal"), ("Spoon", "Kaşık"), ("Knife", "Bıçak"), ("Napkin", "Peçete"),
        ("Breakfast", "Kahvaltı"), ("Lunch", "Öğle yemeği"), ("Dinner", "Akşam yemeği"), ("Water", "Su"),
        ("Milk", "Süt"), ("Juice", "Meyve suyu"), ("Bread", "Ekmek"), ("Cheese", "Peynir"),
        ("Egg", "Yumurta"), ("Honey", "Bal"), ("Jam", "Reçel"), ("Butter", "Tereyağı"),
        ("Cookie", "Kurabiye"), ("Biscuit", "Bisküvi"), ("Chocolate", "Çikolata"), ("Ice cream", "Dondurma"),
        ("Candy", "Şeker"), ("Popcorn", "Patlamış mısır"), ("Sandwich", "Sandviç"), ("Pizza", "Pizza"),
        ("Hamburger", "Hamburger"), ("Soup", "Çorba"), ("Carrot", "Havuç"), ("Tomato", "Domates"),
        ("Potato", "Patates"), ("Cucumber", "Salatalık"), ("Onion", "Soğan"), ("Corn", "Mısır"),
        ("Tree", "Ağaç"), ("Flower", "Çiçek"), ("Grass", "Çimen"), ("Leaf", "Yaprak"),
        ("Sun", "Güneş"), ("Moon", "Ay"), ("Star", "Yıldız"), ("Cloud", "Bulut"),
        ("Rain", "Yağmur"), ("Snow", "Kar"), ("Wind", "Rüzgar"), ("Sky", "Gökyüzü"),
        ("Sea", "Deniz"), ("Beach", "Plaj"), ("Sand", "Kum"), ("Stone", "Taş"),
        ("House", "Ev"), ("Room", "Oda"), ("Bed", "Yatak"), ("Sofa", "Kanepe"),
        ("Carpet", "Halı"), ("Mirror", "Ayna"), ("Toy", "Oyuncak"), ("Doll", "Oyuncak bebek"),
        ("Robot", "Robot"), ("Puzzle", "Yapboz"), ("Game", "Oyun"), ("Song", "Şarkı"),
        ("Music", "Müzik"), ("Dance", "Dans"), ("Story", "Hikaye"), ("Movie", "Film"),
    ],
    "3": [
        ("Neighbor", "Komşu"), ("Guest", "Misafir"), ("Adult", "Yetişkin"), ("Twin", "İkiz"),
        ("Grandchild", "Torun"), ("Nephew", "Erkek yeğen"), ("Niece", "Kız yeğen"), ("Husband", "Eş (Koca)"),
        ("Wife", "Eş (Kadın)"), ("Smile", "Gülümseme"), ("Laugh", "Gülmek"), ("Shout", "Bağırmak"),
        ("Whisper", "Fısıldamak"), ("Listen", "Dinlemek"), ("Look", "Bakmak"), ("Touch", "Dokunmak"),
        ("Hold", "Tutmak"), ("Throw", "Fırlatmak"), ("Catch", "Yakalamak"), ("Pull", "Çekmek"),
        ("Push", "İtmek"), ("Carry", "Taşımak"), ("Open", "Açmak"), ("Close", "Kapatmak"),
        ("Clean", "Temiz"), ("Dirty", "Kirli"), ("New", "Yeni"), ("Easy", "Kolay"),
        ("Hard", "Zor"), ("Full", "Dolu"), ("Empty", "Boş"), ("Long", "Uzun"),
        ("Wide", "Geniş"), ("Narrow", "Dar"), ("Thick", "Kalın"), ("Thin", "İnce"),
        ("Soft", "Yumuşak"), ("Loud", "Yüksek sesli"), ("Quiet", "Sessiz"), ("Bright", "Parlak"),
        ("Balcony", "Balkon"), ("Roof", "Çatı"), ("Stairs", "Merdiven"), ("Floor", "Zemin"),
        ("Wall", "Duvar"), ("Ceiling", "Tavan"), ("Blanket", "Battaniye"), ("Pillow", "Yastık"),
        ("Towel", "Havlu"), ("Soap", "Sabun"), ("Toothbrush", "Diş fırçası"), ("Comb", "Tarak"),
        ("Street", "Cadde"), ("Bridge", "Köprü"), ("Square", "Meydan"), ("Tower", "Kule"),
        ("Castle", "Kale"), ("Palace", "Saray"), ("Fountain", "Çeşme"), ("Statue", "Heykel"),
        ("Station", "İstasyon"), ("Airport", "Havalimanı"), ("Harbor", "Liman"), ("Ticket", "Bilet"),
        ("Passenger", "Yolcu"), ("Driver", "Sürücü"), ("Captain", "Kaptan"), ("Wheel", "Tekerlek"),
        ("Engine", "Motor"), ("Traffic", "Trafik"), ("Sign", "Tabela"), ("Map", "Harita"),
        ("Season", "Mevsim"), ("Spring", "İlkbahar"), ("Summer", "Yaz"), ("Autumn", "Sonbahar"),
        ("Winter", "Kış"), ("Storm", "Fırtına"), ("Thunder", "Gök gürültüsü"), ("Ice", "Buz"),
        ("Butterfly", "Kelebek"), ("Ant", "Karınca"), ("Spider", "Örümcek"), ("Eagle", "Kartal"),
    ],
    "4": [
        ("Continent", "Kıta"), ("Europe", "Avrupa"), ("Asia", "Asya"), ("Africa", "Afrika"),
        ("America", "Amerika"), ("Italy", "İtalya"), ("Italian", "İtalyan"), ("Spain", "İspanya"),
        ("Spanish", "İspanyol"), ("Russia", "Rusya"), ("Russian", "Rus"), ("China", "Çin"),
        ("Chinese", "Çinli"), ("Egypt", "Mısır"), ("Egyptian", "Mısırlı"), ("Greece", "Yunanistan"),
        ("Greek", "Yunan"), ("Capital", "Başkent"), ("Language", "Dil"), ("Border", "Sınır"),
        ("Violin", "Keman"), ("Flute", "Flüt"), ("Trumpet", "Trompet"), ("Stage", "Sahne"),
        ("Concert", "Konser"), ("Camera", "Kamera"), ("Photo", "Fotoğraf"), ("Chessboard", "Satranç tahtası"),
        ("Racket", "Raket"), ("Helmet", "Kask"), ("Skateboard", "Kaykay"), ("Tent", "Çadır"),
        ("Campfire", "Kamp ateşi"), ("Fishing rod", "Olta"), ("Seashell", "Deniz kabuğu"), ("Sandcastle", "Kumdan kale"),
        ("Midnight", "Gece yarısı"), ("Noon", "Öğle vakti"), ("Minute", "Dakika"), ("Second", "Saniye"),
        ("Hour", "Saat (süre)"), ("Week", "Hafta"), ("Month", "Ay (takvim)"), ("Year", "Yıl"),
        ("Magnet", "Mıknatıs"), ("Battery", "Pil"), ("Wire", "Tel / Kablo"), ("Drop", "Damla"),
        ("Bubble", "Kabarcık"), ("Powder", "Toz"), ("Liquid", "Sıvı"), ("Solid", "Katı"),
        ("Heat", "Isı / Isıtmak"), ("Boil", "Kaynamak"), ("Float", "Su üstünde yüzmek"), ("Sink", "Batmak"),
        ("Baker", "Fırıncı"), ("Butcher", "Kasap"), ("Barber", "Berber"), ("Tailor", "Terzi"),
        ("Engineer", "Mühendis"), ("Architect", "Mimar"), ("Journalist", "Gazeteci"), ("Artist", "Sanatçı"),
        ("Actor", "Erkek oyuncu"), ("Actress", "Kadın oyuncu"), ("Musician", "Müzisyen"), ("Author", "Yazar"),
        ("Sweater", "Kazak"), ("Shirt", "Gömlek"), ("T-shirt", "Tişört"), ("Jeans", "Kot pantolon"),
        ("Shorts", "Şort"), ("Socks", "Çorap"), ("Sneakers", "Spor ayakkabı"), ("Slippers", "Terlik"),
        ("Belt", "Kemer"), ("Tie", "Kravat"), ("Pocket", "Cep"), ("Button", "Düğme"),
        ("Umbrella", "Şemsiye"), ("Raincoat", "Yağmurluk"), ("Freckles", "Çil"), ("Dimple", "Gamze"),
    ],
    "5": [
        ("Literature", "Edebiyat"), ("Biology", "Biyoloji"), ("Chemistry", "Kimya"), ("Physics", "Fizik"),
        ("Geometry", "Geometri"), ("Drama", "Tiyatro dersi"), ("Information technology", "Bilişim teknolojileri"), ("Dictionary", "Sözlük"),
        ("Calculator", "Hesap makinesi"), ("Folder", "Dosya"), ("Project", "Proje"), ("Exam", "Sınav"),
        ("Grade", "Not / Sınıf"), ("Break time", "Teneffüs"), ("Canteen", "Kantin"), ("Gym", "Spor salonu"),
        ("Laboratory", "Laboratuvar"), ("Principal", "Okul müdürü"), ("Classmate", "Sınıf arkadaşı"), ("Club", "Kulüp"),
        ("Corner", "Köşe"), ("Crossroad", "Kavşak"), ("Traffic lights", "Trafik ışıkları"), ("Pavement", "Kaldırım"),
        ("Pedestrian", "Yaya"), ("Avenue", "Bulvar"), ("Neighborhood", "Mahalle"), ("Signpost", "Yön tabelası"),
        ("Subway", "Metro"), ("Bridge", "Köprü"), ("Square", "Meydan"), ("Court", "Mahkeme / Saha"),
        ("Darts", "Dart oyunu"), ("Domino", "Domino"), ("Backgammon", "Tavla"), ("Marbles", "Misket oyunu"),
        ("Jump rope", "Atlama ipi"), ("Cycling", "Bisiklet sporu"), ("Diving", "Dalış"), ("Surfing", "Sörf"),
        ("Climbing", "Tırmanış"), ("Bowling", "Bovling"), ("Archery", "Okçuluk"), ("Karate", "Karate"),
        ("Thermometer", "Ateş ölçer"), ("Bandage", "Sargı bezi"), ("Plaster", "Yara bandı"), ("Pill", "Hap"),
        ("Vitamin", "Vitamin"), ("Dentist", "Diş hekimi"), ("Surgeon", "Cerrah"), ("Patient", "Hasta kişi"),
        ("Emergency", "Acil durum"), ("Prescription", "Reçete"), ("Pharmacy", "Eczane"), ("Clinic", "Poliklinik"),
        ("Screenplay", "Senaryo"), ("Director", "Yönetmen"), ("Character", "Karakter"), ("Hero", "Kahraman"),
        ("Villain", "Kötü karakter"), ("Subtitles", "Altyazı"), ("Trailer", "Fragman"), ("Ticket office", "Bilet gişesi"),
        ("August", "Ağustos"), ("September", "Eylül"), ("October", "Ekim"), ("November", "Kasım"),
        ("December", "Aralık"), ("Balloon", "Balon"), ("Ribbon", "Kurdele"), ("Fireworks", "Havai fişek"),
        ("Parrot", "Papağan"), ("Turtle", "Kaplumbağa"), ("Squirrel", "Sincap"), ("Hedgehog", "Kirpi"),
        ("Stork", "Leylek"), ("Seagull", "Martı"), ("Pigeon", "Güvercin"), ("Peacock", "Tavus kuşu"),
    ],
    "6": [
        ("Routine", "Rutin"), ("Habit", "Alışkanlık"), ("Schedule", "Program"), ("Activity", "Etkinlik"),
        ("Chore", "Ev işi"), ("Homework", "Ev ödevi"), ("Course", "Kurs"), ("Training", "Eğitim / Antrenman"),
        ("Omelette", "Omlet"), ("Toast", "Tost"), ("Marmalade", "Marmelat"), ("Syrup", "Şurup"),
        ("Yoghurt", "Yoğurt"), ("Walnut", "Ceviz"), ("Hazelnut", "Fındık"), ("Almond", "Badem"),
        ("Raisin", "Kuru üzüm"), ("Fig", "İncir"), ("Apricot", "Kayısı"), ("Protein", "Protein"),
        ("Calcium", "Kalsiyum"), ("Calorie", "Kalori"), ("Appetite", "İştah"), ("Serving", "Porsiyon"),
        ("Suburb", "Banliyö"), ("District", "İlçe / Semt"), ("Boulevard", "Bulvar"), ("Overpass", "Üst geçit"),
        ("Underpass", "Alt geçit"), ("Sidewalk", "Kaldırım"), ("Crosswalk", "Yaya geçidi"), ("Parking lot", "Otopark"),
        ("Rent", "Kira / Kiralamak"), ("Resident", "Sakin / Oturan"), ("Storey", "Bina katı"), ("Elevator", "Asansör"),
        ("Breeze", "Esinti"), ("Gale", "Fırtına"), ("Blizzard", "Kar fırtınası"), ("Drizzle", "Çiseleme"),
        ("Shower", "Sağanak"), ("Humidity", "Nem"), ("Frost", "Don / Kırağı"), ("Rainbow", "Gökkuşağı"),
        ("Cheerful", "Neşeli"), ("Joyful", "Keyifli"), ("Calm", "Sakin"), ("Nervous", "Gergin"),
        ("Confused", "Kafası karışmış"), ("Shocked", "Şok olmuş"), ("Proud", "Gururlu"), ("Lonely", "Yalnız"),
        ("Judge", "Hakim"), ("Prosecutor", "Savcı"), ("Pharmacist", "Eczacı"), ("Optician", "Gözlükçü"),
        ("Carpenter", "Marangoz"), ("Plumber", "Tesisatçı"), ("Electrician", "Elektrikçi"), ("Miner", "Madenci"),
        ("Sailor", "Denizci"), ("Flight attendant", "Hostes / Kabin memuru"), ("Account", "Hesap"), ("Salary", "Maaş"),
        ("Chapter", "Kitap bölümü"), ("Page", "Sayfa"), ("Cover", "Kapak"), ("Publisher", "Yayınevi"),
        ("Encyclopedia", "Ansiklopedi"), ("Atlas", "Atlas"), ("Biography", "Biyografi"), ("Fairy tale", "Masal"),
        ("Atmosphere", "Atmosfer"), ("Oxygen", "Oksijen"), ("Carbon dioxide", "Karbondioksit"), ("Ozone layer", "Ozon tabakası"),
        ("Windmill", "Rüzgar değirmeni"), ("Battery", "Pil / Batarya"), ("Filter", "Filtre"), ("Citizen", "Vatandaş"),
        ("Parliament", "Meclis"), ("Constitution", "Anayasa"), ("Freedom", "Özgürlük"), ("Justice", "Adalet"),
    ],
    "7": [
        ("Cheerful", "Neşeli"), ("Modest", "Mütevazı"), ("Humble", "Alçak gönüllü"), ("Ambitious", "Hırslı"),
        ("Reliable", "Güvenilir"), ("Sensible", "Mantıklı"), ("Sensitive", "Hassas"), ("Patient", "Sabırlı"),
        ("Impatient", "Sabırsız"), ("Polite", "Kibar"), ("Rude", "Kaba"), ("Mean", "Cimri / Kötü niyetli"),
        ("Shy", "Utangaç"), ("Brave", "Cesur"), ("Talkative", "Konuşkan"), ("Quiet", "Sessiz"),
        ("Referee", "Hakem"), ("Coach", "Antrenör"), ("Pitch", "Futbol sahası"), ("Court", "Tenis/Basketbol sahası"),
        ("Rink", "Buz pisti"), ("Track", "Koşu pisti"), ("Net", "File / Ağ"), ("Whistle", "Düdük"),
        ("Goalkeeper", "Kaleci"), ("Defender", "Savunma oyuncusu"), ("Striker", "Forvet"), ("Trophy", "Kupa"),
        ("Tournament", "Turnuva"), ("League", "Lig"), ("Record", "Rekor"), ("Victory", "Zafer"),
        ("Childhood", "Çocukluk"), ("Youth", "Gençlik"), ("Adulthood", "Yetişkinlik"), ("Scholarship", "Burs"),
        ("Diploma", "Diploma"), ("Professor", "Profesör"), ("Physics", "Fizik"), ("Chemistry", "Kimya"),
        ("Novel", "Roman"), ("Symphony", "Senfoni"), ("Patent", "Patent"), ("Laboratory", "Laboratuvar"),
        ("Species", "Tür (canlı)"), ("Jungle", "Balta girmemiş orman"), ("Savannah", "Savan"), ("Tundra", "Tundra"),
        ("Polar", "Kutup"), ("Coral reef", "Mercan resifi"), ("Beak", "Gaga"), ("Horn", "Boynuz"),
        ("Fin", "Yüzgeç"), ("Scale", "Pul (balık/sürüngen)"), ("Stripe", "Çizgi (kürk)"), ("Spot", "Benek"),
        ("Audience", "İzleyici kitlesi"), ("Broadcast", "Yayın"), ("Presenter", "Sunucu"), ("Host", "Program sunucusu"),
        ("Guest", "Konuk"), ("Screen", "Ekran"), ("Volume", "Ses seviyesi"), ("Subtitle", "Altyazı"),
        ("Anniversary", "Yıl dönümü"), ("Confetti", "Konfeti"), ("Banner", "Afiş / Pankart"), ("Bouquet", "Çiçek buketi"),
        ("Firehouse", "İtfaiye binası"), ("Courthouse", "Adliye"), ("Police headquarters", "Emniyet müdürlüğü"), ("Post box", "Posta kutusu"),
        ("Astronomy", "Astronomi"), ("Telescope", "Teleskop"), ("Astronaut", "Astronot"), ("Cosmonaut", "Kozmonot"),
        ("Asteroid", "Asteroit"), ("Crater", "Krater"), ("Atmosphere", "Atmosfer"), ("Exploration", "Keşif"),
        ("Observatory", "Gözlemevi"), ("Rocket", "Roket"), ("Capsule", "Kapsül"), ("Zero gravity", "Sıfır yer çekimi"),
    ],
    "8": [
        ("Loyal", "Sadık"), ("Sincere", "Samimi"), ("Tactful", "İnce düşünceli"), ("Reliable", "Güvenilir"),
        ("Self-centered", "Benmerkezci"), ("Jealous", "Kıskanç"), ("Bad-tempered", "Huysuz"), ("Understanding", "Anlayışlı"),
        ("Caring", "Şefkatli"), ("Fair", "Adil"), ("Generous", "Cömert"), ("Mean", "Cimri"),
        ("Exhibition", "Sergi"), ("Concert", "Konser"), ("Theater", "Tiyatro"), ("Book fair", "Kitap fuarı"),
        ("Tournament", "Turnuva"), ("Training", "Antrenman"), ("Trekking", "Doğa yürüyüşü"), ("Scouting", "İzcilik"),
        ("Marinade", "Sos / Marine etmek"), ("Seasoning", "Çeşni / Baharatlama"), ("Dough", "Hamur"), ("Flour", "Un"),
        ("Yeast", "Maya"), ("Vinegar", "Sirke"), ("Garlic", "Sarımsak"), ("Parsley", "Maydanoz"),
        ("Cumin", "Kimyon"), ("Cinnamon", "Tarçın"), ("Mint", "Nane"), ("Pepper", "Biber"),
        ("Saucepan", "Tencere"), ("Frying pan", "Kızartma tavası"), ("Baking tray", "Fırın tepsisi"), ("Colander", "Süzgeç"),
        ("Strainer", "Tel süzgeç"), ("Rolling pin", "Oklava / Merdane"), ("Spatula", "Spatula"), ("Ladle", "Kepçe"),
        ("Operator", "Santral görevlisi"), ("Caller", "Arayan kişi"), ("Receiver", "Ahize / Alıcı"), ("Voicemail", "Sesli mesaj"),
        ("Text message", "Kısa mesaj"), ("Smartphone", "Akıllı telefon"), ("Application", "Uygulama"), ("Notification", "Bildirim"),
        ("Website", "İnternet sitesi"), ("Filename", "Dosya adı"), ("Software", "Yazılım"), ("Hardware", "Donanım"),
        ("Router", "Yönlendirici / Modem"), ("Cybercrime", "Siber suç"), ("Hacker", "Bilgisayar korsanı"), ("Firewall", "Güvenlik duvarı"),
        ("Parachuting", "Paraşütle atlama"), ("Windsurfing", "Rüzgar sörfü"), ("Skateboarding", "Kaykay sporu"), ("Motor racing", "Motor yarışı"),
        ("Wetsuit", "Dalış kıyafeti"), ("Knee pad", "Dizlik"), ("Elbow pad", "Dirseklik"), ("Goggles", "Koruyucu gözlük"),
        ("Cathedral", "Katedral"), ("Mosque", "Cami"), ("Fountain", "Çeşme"), ("Amphitheater", "Amfitiyatro"),
        ("Castle", "Kale"), ("Palace", "Saray"), ("Bridge", "Köprü"), ("Square", "Meydan"),
        ("Dishwasher", "Bulaşık makinesi"), ("Washing machine", "Çamaşır makinesi"), ("Detergent", "Deterjan"), ("Broom", "Süpürge"),
        ("Dustpan", "Faraş"), ("Bucket", "Kova"), ("Physics", "Fizik"), ("Genetics", "Genetik"),
        ("Robotics", "Robot bilimi"), ("Fossil", "Fosil"), ("Glacier", "Buzul"), ("Aftershock", "Artçı sarsıntı"),
    ],
    "9": [
        ("Embassy", "Büyükelçilik"), ("Consulate", "Konsolosluk"), ("Visa", "Vize"), ("Citizen", "Vatandaş"),
        ("Immigrant", "Göçmen"), ("Native speaker", "Ana dili olan kişi"), ("Pronunciation", "Telaffuz"), ("Vocabulary", "Kelime dağarcığı"),
        ("Grammar", "Dil bilgisi"), ("Fluency", "Akıcılık"), ("Semester", "Yarıyıl"), ("Campus", "Yerleşke"),
        ("Lecture", "Üniversite dersi"), ("Instructor", "Öğretim görevlisi"), ("Advisor", "Danışman"), ("Certificate", "Sertifika"),
        ("Avenue", "Cadde / Bulvar"), ("Skyscraper", "Gökdelen"), ("Pedestrian", "Yaya"), ("Intersection", "Kavşak"),
        ("Drawer", "Çekmece"), ("Bookshelf", "Kitaplık"), ("Armchair", "Koltuk"), ("Refrigerator", "Buzdolabı"),
        ("Screenwriter", "Senarist"), ("Producer", "Yapımcı"), ("Critic", "Eleştirmen"), ("Sequel", "Devam filmi"),
        ("Suspense", "Gerilim"), ("Mystery", "Gizem"), ("Fantasy", "Fantastik"), ("Biography", "Biyografi"),
        ("Habitat", "Doğal yaşam alanı"), ("Predator", "Yırtıcı hayvan"), ("Prey", "Av"), ("Extinction", "Nesli tükenme"),
        ("Conservation", "Doğa koruma"), ("Hurricane", "Kasırga"), ("Avalanche", "Çığ"), ("Drought", "Kuraklık"),
        ("Perseverance", "Azim"), ("Courage", "Cesaret"), ("Generosity", "Cömertlik"), ("Humility", "Alçak gönüllülük"),
        ("Leadership", "Liderlik"), ("Genius", "Deha"), ("Triumph", "Büyük zafer"), ("Reputation", "İtibar"),
        ("Terminal", "Terminal"), ("Runway", "Uçak pisti"), ("Crew", "Mürettebat"), ("Customs", "Gümrük"),
        ("Currency", "Para birimi"), ("Exchange rate", "Döviz kuru"), ("Souvenir", "Hediyelik eşya"), ("Brochure", "Broşür"),
        ("Artifact", "Tarihi eser"), ("Fortress", "Hisar / Kale"), ("Pyramid", "Piramit"), ("Mausoleum", "Mozole"),
        ("Citadel", "İç kale"), ("Mosaic", "Mozaik"), ("Columns", "Sütunlar"), ("Invasion", "İstila"),
        ("Symptom", "Belirti / Semptom"), ("Diagnosis", "Teşhis"), ("Infection", "Enfeksiyon"), ("Vaccination", "Aşılama"),
        ("Ointment", "Merhem"), ("Stretcher", "Sedye"), ("Paramedic", "Acil tıp teknisyeni"), ("Surgery", "Ameliyat"),
        ("Host", "Ev sahibi"), ("Guest", "Davetli"), ("Bouquet", "Çiçek demeti"), ("Decorations", "Süslemeler"),
        ("Algorithm", "Algoritma"), ("Hashtag", "Etiket"), ("Podcast", "Sesli yayın"), ("Streaming", "Canlı akış"),
    ],
    "10": [
        ("Syllabus", "Ders izlencesi"), ("Scholarship", "Eğitim bursu"), ("Elective", "Seçmeli ders"), ("Graduation", "Mezuniyet"),
        ("Discipline", "Disiplin"), ("Punctuality", "Dakiklik"), ("Fellowship", "Araştırma bursu"), ("Seminar", "Seminer"),
        ("Objective", "Amaç / Hedef"), ("Priority", "Öncelik"), ("Strategy", "Strateji"), ("Commitment", "Bağlılık / Söz"),
        ("agenda", "Gündem"), ("Prospect", "Olasılık / Beklenti"), ("Enterprise", "Girişim"), ("Milestone", "Kilometre taşı"),
        ("Dynasty", "Hanedan"), ("Sovereign", "Hükümdar"), ("Chronicle", "Tarihçe / Vaka kaydı"), ("Siege", "Kuşatma"),
        ("Alliance", "İttifak"), ("Truce", "Ateşkes"), ("Revolution", "Devrim"), ("Armor", "Zırh"),
        ("Sword", "Kılıç"), ("Shield", "Kalkan"), ("Archery", "Okçuluk"), ("Chivalry", "Şövalyelik"),
        ("Folklore", "Halk bilimi"), ("Mythology", "Mitoloji"), ("Embroidery", "Nakış / İşleme"), ("Pottery", "Çömlekçilik"),
        ("Calligraphy", "Hat sanatı"), ("Proverb", "Atasözü"), ("Superstition", "Batıl inanç"), ("Ceremony", "Merasim"),
        ("Accommodation", "Konaklama"), ("Check-out", "Otelden çıkış"), ("Shuttle", "Servis aracı"), ("Ferry", "Feribot"),
        ("Cruise", "Gemi seyahati"), ("Visa", "Vize"), ("Embassy", "Elçilik"), ("Backpack", "Sırt çantası"),
        ("Nutrition", "Beslenme"), ("Hygiene", "Hijyen"), ("Meditation", "Meditasyon"), ("Posture", "Duruş"),
        ("Insomnia", "Uykusuzluk"), ("Dehydration", "Su kaybı"), ("Immunity", "Bağışıklık"), ("Metabolism", "Metabolizma"),
        ("Banquet", "Ziyafet"), ("Carnival", "Karnaval"), ("Gastronomy", "Gastronomi"), ("Pastry", "Hamur işi"),
        ("Appetizer", "Meze / Başlangıç"), ("Dessert", "Tatlı"), ("Beverage", "İçecek"), ("Hospitality", "Konukseverlik"),
        ("Automation", "Otomasyon"), ("Microchip", "Mikroçip"), ("Cloud storage", "Bulut depolama"), ("Encryption", "Şifreleme"),
        ("Bandwidth", "Bant genişliği"), ("Interface", "Arayüz"), ("Browser", "Tarayıcı"), ("Server", "Sunucu"),
        ("Philanthropist", "Hayırsever"), ("Compassion", "Merhamet"), ("Altruism", "Diğerkâmlık"), ("Bravery", "Yiğitlik"),
        ("Consumer", "Tüketici"), ("Retailer", "Perakendeci"), ("Wholesale", "Toptan satış"), ("Invoice", "Fatura"),
        ("Installment", "Taksit"), ("Budget", "Bütçe"), ("Counterfeit", "Sahte ürün"), ("Garment", "Giysi"),
    ],
    "11": [
        ("Apprenticeship", "Çıraklık"), ("Internship", "Staj"), ("Vacancy", "Açık pozisyon"), ("Resume", "Özgeçmiş"),
        ("Interview", "Mülakat"), ("Shift", "Vardiya"), ("Overtime", "Fazla mesai"), ("Pension", "Emekli maaşı"),
        ("Redundancy", "İşten çıkarma"), ("Workforce", "İş gücü"), ("Productivity", "Üretkenlik"), ("Recruitment", "İşe alım"),
        ("Mastery", "Ustalık"), ("Dexterity", "El becerisi"), ("Creativity", "Yaratıcılık"), ("Sculpture", "Heykel"),
        ("Origami", "Kağıt katlama"), ("Woodcarving", "Ahşap oymacılığı"), ("Weaving", "Dokumacılık"), ("Ceramics", "Seramik"),
        ("Catastrophe", "Büyük felaket"), ("Calamity", "Musibet / Afet"), ("Deprivation", "Yoksunluk"), ("Starvation", "Açlık"),
        ("Epidemic", "Salgın hastalık"), ("Refugee", "Mülteci"), ("Migration", "Göç"), ("Perseverance", "Sebat"),
        ("Prodigy", "Harika çocuk / Deha"), ("Autobiography", "Otobiyografi"), ("Memoir", "Anı kitabı"), ("Laureate", "Ödül sahibi"),
        ("Breakthrough", "Çığır açan buluş"), ("Persistence", "Israr / Azim"), ("Dedication", "Adanmışlık"), ("Erudition", "Derin bilgi"),
        ("Remorse", "Derin pişmanlık"), ("Guilt", "Suçluluk"), ("Reconciliation", "Uzlaşma"), ("Contemplation", "Derin düşünme"),
        ("Foresight", "Öngörü"), ("Dilemma", "İkilem"), ("Misjudgment", "Yanlış yargı"), ("Negligence", "İhmal"),
        ("Benevolence", "İyilikseverlik"), ("Philanthropy", "Hayırseverlik"), ("Humanitarian", "İnsani yardımsever"), ("Mercy", "Merhamet"),
        ("Tolerance", "Hoşgörü"), ("Affection", "Şefkat"), ("Reassurance", "Güvence / Teselli"), ("Devotion", "Bağlılık"),
        ("Geography", "Coğrafya"), ("Climate", "İklim"), ("Continent", "Kıta"), ("Architecture", "Mimari"),
        ("Excavation", "Arkeolojik kazı"), ("Gastronomy", "Mutfak sanatı"), ("Handicraft", "El sanatı"), ("Tourism", "Turizm"),
        ("Athletics", "Atletizm"), ("Gymnastics", "Jimnastik"), ("Sprint", "Kısa mesafe koşusu"), ("Marathon", "Maraton"),
        ("Decathlon", "Dekatlon"), ("Agility", "Çeviklik"), ("Coordination", "Koordinasyon"), ("Sportsmanship", "Sportmenlik"),
        ("Camaraderie", "Arkadaşlık ruhu"), ("Fidelity", "Vefa / Sadakat"), ("Candor", "Açık sözlülük"), ("Amity", "Dostluk"),
        ("Accountability", "Hesap verebilirlik"), ("Impartiality", "Tarafsızlık"), ("Righteousness", "Doğruluk"), ("Civility", "Nezaket"),
    ],
    "12": [
        ("Virtuoso", "Virtüöz / Üstat"), ("Symphony", "Senfoni"), ("Concerto", "Konçerto"), ("Sonata", "Sonat"),
        ("Crescendo", "Sesin giderek yükselmesi"), ("Tempo", "Tempo"), ("Octave", "Oktav"), ("Choir", "Koro"),
        ("Ballad", "Balad / Halk şarkısı"), ("Improvisation", "Doğaçlama"), ("Percussion", "Vurmalı çalgılar"), ("Strings", "Yaylı çalgılar"),
        ("Kinship", "Yakınlık / Akrabalık"), ("Rapport", "Karşılıklı anlayış"), ("Altruistic", "Özverili"), ("Amiable", "Cana yakın"),
        ("Genial", "Güler yüzlü"), ("Cordial", "İçten / Samimi"), ("Estrangement", "Yabancılaşma"), ("Reconcile", "Barışmak"),
        ("Sovereignty", "Egemenlik"), ("Emancipation", "Özgürleşme"), ("Suffrage", "Oy hakkı"), ("Autonomy", "Özerklik"),
        ("Persecution", "Zulüm / Baskı"), ("Oppression", "Ezme / Baskı"), ("Injustice", "Haksızlık"), ("Tribunal", "Mahkeme"),
        ("Treaty", "Uluslararası sözleşme"), ("Asylum", "Sığınma hakkı"), ("Tolerance", "Hoşgörü"), ("Solidarity", "Dayanışma"),
        ("Biotechnology", "Biyoteknoloji"), ("Quantum", "Kuantum"), ("Hologram", "Hologram"), ("Android", "İnsansı robot"),
        ("Spacecraft", "Uzay gemisi"), ("Terraform", "Gezegeni yaşanabilir kılmak"), ("Teleportation", "Işınlanma"), ("Automation", "Otomasyon"),
        ("Cognition", "Biliş"), ("Consciousness", "Bilinç"), ("Hallucination", "Halüsinasyon"), ("Phobia", "Fobi / Korku"),
        ("Obsession", "Takıntı"), ("Introvert", "İçe dönük"), ("Extrovert", "Dışa dönük"), ("Mindfulness", "Bilinçli farkındalık"),
        ("Temperament", "Mizaç"), ("Philanthropy", "Hayırseverlik"), ("Patronage", "Himaye / Destek"), ("Endorsement", "Onay / Destek"),
        ("Concession", "Taviz / İmtiyaz"), ("Compassion", "Şefkat"), ("Courtesy", "Nezaket"), ("Benevolence", "İyilik"),
        ("Tabloid", "Magazin gazetesi"), ("Editorial", "Başmakale"), ("Periodical", "Süreli yayın"), ("Propaganda", "Propaganda"),
        ("Defamation", "İftira / Karalama"), ("Verification", "Doğrulama"), ("Integrity", "Dürüstlük"), ("Transparency", "Şeffaflık"),
        ("Photovoltaic", "Fotovoltaik (güneş pili)"), ("Turbine", "Türbin"), ("Combustion", "Yanma"), ("Conservation", "Koruma"),
        ("Biodiversity", "Biyoçeşitlilik"), ("Ecosystem", "Ekosistem"), ("Reforestation", "Yeniden ağaçlandırma"), ("Recycling", "Geri dönüşüm"),
        ("Microprocessor", "Mikroişlemci"), ("Cybersecurity", "Siber güvenlik"), ("Protocol", "Protokol"), ("Database", "Veri tabanı"),
        ("Decorum", "Edep / Görgü"), ("Chivalry", "Nezaket"), ("Humility", "Tevazu"), ("Punctuality", "Dakiklik"),
    ],
}


def _build_full_curriculum_db():
    """
    Her sınıf (2..12) ve her ünite için:
    - Sadece İngilizce -> Türkçe (üstte İngilizce kelime, şıklarda Türkçe anlamları)
    - Her bir İngilizce kelime havuzda yalnızca 1 DEFA yer alır (evirip çevirip tekrar sorulmaz)
    - Her ünitenin soru havuzunda minimum 80-100+ benzersiz İngilizce kelime bulunur.
    """
    db = {}
    rng = random.Random(42)

    for grade, units in GRADE_UNITS.items():
        db[grade] = {"UNITS": units, "KELİME": {}, "KALIP": {}}
        grade_words_dict = RAW_WORDS.get(grade, {})
        supp_pairs = list(GRADE_SUPPLEMENT_WORDS.get(grade, []))

        # Sınıfın tüm benzersiz (İngilizce, Türkçe) çiftlerini ve Türkçe çeldirici havuzunu topla
        all_grade_pairs = []
        all_grade_tr_words = []
        for u in units:
            for en, tr in grade_words_dict.get(u, []):
                all_grade_pairs.append((u, en, tr))
                if tr not in all_grade_tr_words:
                    all_grade_tr_words.append(tr)
        for en, tr in supp_pairs:
            if tr not in all_grade_tr_words:
                all_grade_tr_words.append(tr)

        for u in units:
            unit_own_pairs = list(grade_words_dict.get(u, []))
            other_unit_pairs = [(en, tr) for u_other, en, tr in all_grade_pairs if u_other != u]
            rng.shuffle(other_unit_pairs)
            supp_shuffled = list(supp_pairs)
            rng.shuffle(supp_shuffled)

            q_list = []
            used_english_words = set()

            def _add_unique_en_word(en_word: str, tr_meaning: str, own: bool = False):
                en_clean = en_word.strip()
                key = en_clean.lower()
                if not en_clean or key in used_english_words:
                    return
                used_english_words.add(key)
                pool = [m for m in all_grade_tr_words if m.lower() != tr_meaning.lower()]
                distractors = rng.sample(pool, 3) if len(pool) >= 3 else ["Seçenek 1", "Seçenek 2", "Seçenek 3"]
                q_list.append({
                    "word": en_clean,
                    "correct": tr_meaning.strip(),
                    "options": [tr_meaning.strip()] + distractors,
                    "grade": grade,
                    "unit": u,
                    "mode": "KELİME",
                    "own": own,  # True: seçilen ünitenin kendi kelimesi, False: tekrar/ek kelime
                })

            # 1) Önce ünitenin kendi ana kelimeleri (her biri 1 kez)
            for en, tr in unit_own_pairs:
                _add_unique_en_word(en, tr, own=True)

            # 2) Sınıfın ek müfredat kelimeleri ve diğer ünite kelimeleriyle minimum 95 benzersiz İngilizce kelimeye tamamla
            for en, tr in supp_shuffled:
                if len(q_list) >= 100:
                    break
                _add_unique_en_word(en, tr)

            for en, tr in other_unit_pairs:
                if len(q_list) >= 100:
                    break
                _add_unique_en_word(en, tr)

            db[grade]["KELİME"][u] = q_list

        # KALIP soruları (Üstte İngilizce kalıp/cümle, aşağıda Türkçe karşılığı, her biri 1 kez, min 80 soru)
        raw_p = list(RAW_PHRASES.get(grade, []))
        all_phrase_tr = [tr for _, tr in raw_p] + all_grade_tr_words

        for u in units:
            p_list = []
            used_phrases = set()

            def _add_unique_phrase(en_phrase: str, tr_meaning: str, own: bool = False):
                key = en_phrase.strip().lower()
                if not key or key in used_phrases:
                    return
                used_phrases.add(key)
                pool = [m for m in all_phrase_tr if m.lower() != tr_meaning.lower()]
                distractors = rng.sample(pool, 3) if len(pool) >= 3 else ["Seçenek 1", "Seçenek 2", "Seçenek 3"]
                p_list.append({
                    "word": en_phrase.strip(),
                    "correct": tr_meaning.strip(),
                    "options": [tr_meaning.strip()] + distractors,
                    "grade": grade,
                    "unit": u,
                    "mode": "KALIP",
                    "own": own,
                })

            # Önce bu ünitenin çok sözcüklü ifadeleri (ünitenin kendi kalıpları),
            # ardından sınıf düzeyindeki ortak kalıplar. Tek kelimelerle doldurma YAPILMAZ:
            # KALIP modunda yalnızca gerçek kalıp/ifade sorulur.
            for en, tr in grade_words_dict.get(u, []):
                if " " in en.strip():
                    _add_unique_phrase(en, tr, own=True)

            for en_p, tr_p in raw_p:
                _add_unique_phrase(en_p, tr_p)

            db[grade]["KALIP"][u] = p_list

    return db


CURRICULUM_DB = _build_full_curriculum_db()


def get_units_for_grade(grade: str):
    """Seçilen sınıfın (2..12) ünite listesini döndürür."""
    g = str(grade).strip()
    return list(GRADE_UNITS.get(g, GRADE_UNITS["11"]))


def get_questions_for_selection(grade: str, unit: str = None, mode: str = "KELİME", custom_words=None, only_custom=False):
    """
    Seçilen sınıf, ünite ve mod (KELİME / KALIP) için her kelimenin yalnızca 1 kez sorulduğu
    (üstte İngilizce, şıklarda Türkçe) minimum 80-100 soruluk ünite havuzunu döndürür.
    """
    g = str(grade).strip()
    if g not in CURRICULUM_DB:
        g = "11"
    m = "KALIP" if str(mode).upper() == "KALIP" else "KELİME"

    grade_data = CURRICULUM_DB[g][m]
    units = CURRICULUM_DB[g]["UNITS"]

    if unit and unit in grade_data:
        unit_questions = list(grade_data[unit])
    else:
        unit_questions = list(grade_data.get(units[0], []))

    # Önce seçilen ünitenin KENDİ kelimeleri (kendi içinde karışık), ardından aynı sınıfın
    # diğer ünitelerinden tekrar soruları gelir. Böylece kısa/süreli turlarda sorular
    # gerçekten seçilen üniteden olur.
    own_qs = [q for q in unit_questions if q.get("own")]
    review_qs = [q for q in unit_questions if not q.get("own")]
    random.shuffle(own_qs)
    random.shuffle(review_qs)
    combined = own_qs + review_qs

    custom_questions = []
    if custom_words:
        all_meanings = [q["correct"] for q in combined] if combined else ["Seçenek A", "Seçenek B", "Seçenek C"]
        for item in custom_words:
            w = item.get("word", "").strip()
            c = item.get("correct", "").strip()
            if not w or not c:
                continue
            pool = [x for x in all_meanings if x.lower() != c.lower()]
            distractors = random.sample(pool, 3) if len(pool) >= 3 else ["Seçenek 1", "Seçenek 2", "Seçenek 3"]
            custom_questions.append({
                "word": w,
                "correct": c,
                "options": [c] + distractors,
                "grade": g,
                "unit": unit or "ÖZEL",
                "mode": m,
            })

    if custom_questions and only_custom:
        deck = list(custom_questions)
        random.shuffle(deck)
        return deck

    # Öğretmenin özel kelimeleri ünite kelimeleriyle birlikte en başta, tekrar soruları en sonda
    head = list(custom_questions) + own_qs
    random.shuffle(head)
    return head + review_qs
