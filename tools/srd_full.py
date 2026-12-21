"""LEGENDS & NIGHTMARES - Alpha 1.3: расширенный контент SRD 5.1.

Компактные таблицы в текстовом виде (разделитель `|`), чтобы держать данные
в одном месте и не раздувать код. Всё это - имена и правила SRD 5.1
(CC BY 4.0); текстуры, модели и код оригинальные.

Формат строк:
  MONSTERS: id|русское имя|вид|палитра|уровень
  WEAPONS:  id|русское имя|урон|палитра|форма
  ARMOR:    id|русское имя|слот|защита|палитра
  SPELLS:   id|русское имя|школа|круг|тип
  ITEMS:    id|русское имя|форма|палитра|тип
  RACES:    id|русское имя|бонус|дары
"""


KIND_HUMANOID = "humanoid"
KIND_GIANT = "giant"
KIND_BEAST = "beast"
KIND_WINGED = "winged"
KIND_BLOB = "blob"

MONSTER_TEXT = """
aboleth|аболет|blob|teal|5
androsphinx|андросфинкс|beast|gold|5
gynosphinx|гиносфинкс|beast|gold|4
behir|бехир|beast|blue|4
bodak|бодак|humanoid|shadow|3
dao|дао|giant|stone|4
djinni|джинн|giant|teal|4
efreeti|эфрити|giant|ember|4
marid|марид|giant|blue|4
dragon_turtle|дракон-черепаха|beast|teal|5
drider|драйдер|humanoid|shadow|3
faerie_dragon|феерический дракон|winged|purple|1
flumph|фламф|blob|white|1
fomorian|фоморианец|giant|hide|4
galeb_duhr|галеб дур|blob|stone|2
githyanki|гитьянки|humanoid|steel|3
githzerai|гитзерай|humanoid|cloth|3
grell|грелл|blob|purple|2
guardian_naga|нага-хранитель|beast|green|4
hook_horror|крюковой ужас|humanoid|hide|2
jackalwere|шакал-оборотень|humanoid|hide|1
kenku|кенку|humanoid|black|1
merfolk|мерфолк|humanoid|teal|1
merrow|мерроу|humanoid|teal|2
mezzoloth|меццолот|humanoid|ebony|3
nothic|нотик|blob|green|2
piercer|пронзатель|blob|stone|1
rakshasa|ракшаса|humanoid|orange|4
sahuagin|сахуагин|humanoid|teal|2
stirge|стурж|winged|red|1
tarrasque|тарраск|giant|hide|5
wereboar|вервольф-кабан|humanoid|hide|3
wererat|крысолюд|humanoid|hide|2
weretiger|тигролюд|humanoid|orange|3
adult_red|взрослый красный дракон|winged|red_dragon|5
adult_blue|взрослый синий дракон|winged|blue_dragon|5
adult_green|взрослый зелёный дракон|winged|green_dragon|5
adult_black|взрослый чёрный дракон|winged|black_dragon|5
adult_white|взрослый белый дракон|winged|white_dragon|5
adult_brass|взрослый латунный дракон|winged|gold|5
adult_bronze|взрослый бронзовый дракон|winged|bronze|5
adult_copper|взрослый медный дракон|winged|ember|5
adult_silver|взрослый серебряный дракон|winged|silver|5
adult_gold|взрослый золотой дракон|winged|gold|5
ancient_red|древний красный дракон|winged|red_dragon|5
ancient_gold|древний золотой дракон|winged|gold|5
ancient_blue|древний синий дракон|winged|blue_dragon|5
ancient_black|древний чёрный дракон|winged|black_dragon|5
ancient_silver|древний серебряный дракон|winged|silver|5

bandit|разбойник|humanoid|leather|1
cultist|культист|humanoid|shadow|1
thug|громила|humanoid|leather|1
knight|рыцарь|humanoid|steel|3
veteran|ветеран|humanoid|steel|3
acolyte|послушник|humanoid|cloth|1
priest|жрец|humanoid|holy|2
mage_srd|маг|humanoid|arcane|3
archmage|архимаг|humanoid|purple|5
assassin|убийца|humanoid|shadow|3
gladiator|гладиатор|humanoid|bronze|3
scout|разведчик|humanoid|hide|1
spy|шпион|humanoid|cloth|2
noble|дворянин|humanoid|purple|1
berserker|берсерк|humanoid|hide|2
druid_srd|друид|humanoid|green|2
warlock|колдун|humanoid|shadow|3
bard|бард|humanoid|cloth|2
paladin_srd|паладин|humanoid|holy|4
ranger_srd|следопыт|humanoid|green|2
sorcerer|чародей|humanoid|arcane|3
monk_srd|монах|humanoid|cloth|2
duelist|дуэлянт|humanoid|steel|2
warlord|воевода|humanoid|steel|4
goblin_boss|гоблин-вожак|humanoid|goblin|2
hobgoblin_captain|капитан хобгоблинов|humanoid|hobgoblin|3
hobgoblin_warlord|воевода хобгоблинов|humanoid|hobgoblin|4
bugbear_chief|вождь багбиров|humanoid|bugbear|3
kobold_sorcerer|кобольд-колдун|humanoid|kobold|2
gnoll_pack_lord|вожак гноллов|humanoid|gnoll|3
lizardfolk_shaman|шаман ящеролюдов|humanoid|lizardfolk|2
troglodyte_brute|троглодит-громила|humanoid|troglodyte|2
orc_warchief|орк-воевода|humanoid|orc|4
drow_priestess|жрица дроу|humanoid|drow|4
duergar_king|король дуэргаров|humanoid|duergar|4
stone_giant|каменный великан|giant|stone|5
storm_giant|штормовой великан|giant|blue|5
cloud_giant|облачный великан|giant|white|5
fire_giant2|огненный великан-воин|giant|fire_giant|5
frost_giant2|ледяной великан-воин|giant|frost_giant|5
hill_giant2|холмовой великан-воин|giant|hill_giant|4
ogre_mage|огр-маг|giant|ogre|3
oni|они|giant|red|4
troll2|тролль-воин|giant|troll|4
zombie2|зомби|humanoid|green|1
skeleton2|скелет|humanoid|bone|1
ghoul2|упырь-охотник|humanoid|ghoul|2
wight2|умертвие-воин|humanoid|wight|3
banshee|банши|humanoid|white|4
mummy_lord|владыка мумий|humanoid|mummy|5
death_knight|рыцарь смерти|humanoid|black|5
vampire_spawn|вампирский отродье|humanoid|vampire|3
vampire_lord|владыка вампиров|humanoid|vampire|5
lich2|древний лич|humanoid|lich|5
demilich|полулич|blob|lich|5
bone_naga|костяная нага|beast|bone|3
shadow2|тень|blob|shadow|2
poltergeist|полтергейст|blob|white|2
revenant|ревенант|humanoid|shadow|3
flameskull|пламенный череп|blob|ember|2
skeleton_minotaur|скелет-минотавр|giant|bone|4
dire_boar|гигантский кабан|beast|hide|2
dire_bear|гигантский медведь|beast|hide|3
giant_rat|гигантская крыса|beast|hide|1
giant_spider|гигантский паук|beast|shadow|2
giant_scorpion|гигантский скорпион|beast|ebony|3
giant_centipede|гигантская многоножка|beast|ebony|1
giant_ape|гигантская обезьяна|beast|hide|3
giant_bat|гигантская летучая мышь|beast|shadow|1
giant_crab|гигантский краб|beast|red|1
giant_elk|гигантский лось|beast|hide|2
giant_owl|гигантская сова|winged|hide|2
giant_eagle|гигантский орёл|winged|hide|3
giant_vulture|гигантский гриф|winged|ebony|2
giant_hyena|гигантская гиена|beast|hide|1
giant_weasel|гигантская ласка|beast|hide|1
giant_frog|гигантская жаба|beast|green|1
giant_lizard|гигантская ящерица|beast|green|1
giant_snake|гигантская змея|beast|green|2
saber_tiger|саблезубый тигр|beast|orange|3
mammoth|мамонт|beast|hide|4
rhinoceros|носорог|beast|hide|2
elephant|слон|beast|hide|3
polar_bear|белый медведь|beast|white|2
brown_bear|бурый медведь|beast|hide|2
panther|пантера|beast|black|2
lion|лев|beast|orange|2
tiger|тигр|beast|orange|2
ape|обезьяна|beast|hide|1
hyena|гиена|beast|hide|1
jackal|шакал|beast|hide|1
elk|лось|beast|hide|1
deer|олень|beast|hide|1
ox|вол|beast|hide|1
goat|коза|beast|hide|1
camel|верблюд|beast|hide|1
warhorse|боевой конь|beast|hide|2
draft_horse|рабочая лошадь|beast|hide|1
pony|пони|beast|hide|1
mule|мул|beast|hide|1
owl|сова|winged|hide|1
raven|ворон|winged|black|1
blood_hawk|кровавый ястреб|winged|red|1
chimera|химера|winged|red|4
hydra|гидра|beast|green|5
roc|рух|winged|hide|5
kraken|кракен|blob|blue|5
remorhaz|реморхаз|beast|blue|5
purple_worm|пурпурный червь|blob|purple|4
ankheg|анхег|beast|ebony|2
bulette|булетта|beast|hide|3
carrion_crawler|carrion crawler|blob|green|2
chuul|чуул|blob|teal|3
cloaker|плащ-убийца|blob|shadow|3
darkmantle|тёмный плащ|blob|shadow|1
ettercap|эттеркап|humanoid|green|2
harpy|гарпия|winged|hide|2
hell_hound2|адская гончая-вожак|beast|red|3
invisible_stalker|невидимый охотник|blob|air_elemental|3
lamia|ламия|humanoid|green|3
night_hag|ночная карга|humanoid|shadow|3
green_hag|зелёная карга|humanoid|green|3
sea_hag|морская карга|humanoid|teal|3
otyugh|отьюг|blob|green|2
phase_spider|фазовый паук|beast|purple|2
roper|ропер|blob|stone|3
rust_monster|ржавый монстр|blob|bronze|1
salamander|саламандра|beast|ember|3
shambling_mound|бродячая куча|blob|green|2
treant|древень|giant|green|4
water_weird|водяной дух|blob|blue|3
will_o_wisp|блуждающий огонёк|blob|cyan|1
xorn|ксорн|blob|stone|3
yeti|йети|giant|white|3
zombie_ogre|зомби-огр|giant|green|3
wyrmling_red|красный дракончик|winged|red_dragon|2
wyrmling_blue|синий дракончик|winged|blue_dragon|2
wyrmling_green|зелёный дракончик|winged|green_dragon|2
wyrmling_black|чёрный дракончик|winged|black_dragon|2
wyrmling_white|белый дракончик|winged|white_dragon|2
young_brass|молодой латунный дракон|winged|gold|4
young_bronze|молодой бронзовый дракон|winged|bronze|4
young_copper|молодой медный дракон|winged|ember|4
young_silver|молодой серебряный дракон|winged|silver|4
young_gold|молодой золотой дракон|winged|gold|5
magmin|магмин|blob|ember|1
steam_mephit|паровой мефит|blob|white|1
smoke_mephit|дымный мефит|blob|shadow|1
ice_mephit|ледяной мефит|blob|cyan|1
magma_mephit|магмовый мефит|blob|ember|1
mud_mephit|грязевый мефит|blob|hide|1
dust_mephit|пыльный мефит|blob|hide|1
dretch|дреч|blob|green|1
mane|ман|blob|shadow|1
shadow_demon|теневой демон|blob|shadow|3
glabrezu|глабрезу|giant|red|4
nalfeshnee|налфешни|giant|purple|4
marilith|марилит|humanoid|red|5
balor|балор|giant|ember|5
barbed_devil|шипастый дьявол|blob|red|2
bearded_devil|бородатый дьявол|humanoid|bronze|3
chain_devil|цепной дьявол|humanoid|steel|4
horned_devil|рогатый дьявол|humanoid|red|3
ice_devil|ледяной дьявол|giant|cyan|4
pit_fiend|яма-исчадие|giant|black|5
spined_devil|колючий дьявол|blob|bronze|2
succubus|суккуб|winged|purple|3
incubus|инкуб|winged|purple|3
nightmare|кошмар|beast|ember|3
deva|дэва|winged|holy|4
planetar|планетар|winged|holy|5
solar|соляр|winged|holy|5
empyrean|эмпиреан|giant|holy|5
blink_dog|мерцающий пёс|beast|purple|1
redcap|красный колпак|humanoid|red|1
korred|корред|humanoid|hide|2
quickling|быстроног|humanoid|green|2
darkling|тёмный|humanoid|shadow|1
scarecrow|пугало|humanoid|hide|1
stone_golem|каменный голем|giant|stone|4
clay_golem2|глиняный голем-страж|giant|hide|4
flesh_golem2|мясной голем-страж|giant|hide|4
iron_golem2|железный голем-страж|giant|steel|5
homunculus|гомункул|blob|teal|1
shield_guardian|страж-щит|blob|bronze|2
helmed_horror|шлемовый ужас|blob|steel|2
animated_armor2|оживлённый доспех-страж|humanoid|steel|2
flying_sword2|летающий меч-страж|blob|steel|1
rug_smothering|удушающий ковёр|blob|purple|1
gelatinous_cube|студенистый куб|blob|green|2
gray_ooze|серая слизь|blob|stone|1
ochre_jelly|охра-желе|blob|orange|1
black_pudding|чёрная слизь|blob|black|2
awakened_tree|пробуждённое дерево|giant|green|2
vegepygmy|вегепигмей|humanoid|green|1
wood_woad|лесной всадник|humanoid|green|1
myconid|миконид|humanoid|purple|1
sprite|спрайт|winged|green|1
"""

WEAPON_TEXT = """
club|дубина|4|leather|warhammer
greatclub|большая дубина|6|leather|warhammer
dagger_srd|кинжал|4|steel|dagger
greatsword|двуручный меч|12|steel|sword
longsword|длинный меч|10|steel|sword
shortsword|короткий меч|8|steel|sword
scimitar|ятаган|8|steel|sword
rapier|рапира|8|steel|sword
handaxe|ручной топор|6|steel|warhammer
battleaxe|боевой топор|10|steel|warhammer
greataxe|секира|12|steel|warhammer
light_hammer|лёгкий молот|4|steel|warhammer
warhammer_srd|боевой молот|10|steel|warhammer
maul|кувалда|12|iron|warhammer
mace_srd|булава|6|steel|warhammer
flail|кистень|8|steel|warhammer
morningstar|моргенштерн|8|steel|warhammer
glaive|глефа|10|steel|staff
halberd|алебарда|10|steel|staff
pike|пика|10|steel|staff
spear|копьё|6|steel|staff
lance|ланс|12|steel|staff
trident|трезубец|8|teal|staff
quarterstaff|боевой посох|6|wood|staff
shortbow|короткий лук|4|wood|staff
longbow|длинный лук|8|wood|staff
light_crossbow|лёгкий арбалет|6|wood|staff
heavy_crossbow|тяжёлый арбалет|10|wood|staff
hand_crossbow|ручной арбалет|6|wood|staff
dart|дротик|2|steel|dagger
javelin|метательное копьё|6|steel|staff
sling|праща|2|leather|staff
net|сеть|1|leather|shield
whip|кнут|4|leather|staff
blowgun|духовая трубка|1|wood|staff
"""

ARMOR_TEXT = """
padded_armor|стёганый доспех|chest|11|cloth
leather_armor|кожаный доспех|chest|11|leather
studded_leather|клёпаная кожа|chest|12|leather
hide_armor|шкурный доспех|chest|12|hide
chain_shirt|кольчужная рубаха|chest|13|steel
scale_mail|чешуйчатый доспех|chest|14|bronze
breastplate|кираса|chest|14|steel
half_plate|полулаты|chest|15|steel
ring_mail|кольчатый доспех|chest|14|steel
chain_mail|кольчуга|chest|16|steel
splint_armor|наборный доспех|chest|17|steel
plate_armor|латы|chest|18|steel
buckler|баклер|offhand|2|steel
"""

SPELL_TEXT = """
blade_ward|защита от клинков|аркана|0|buff
booming_blade|громовой клинок|молния|0|damage
control_flames|управление огнём|огонь|0|utility
create_bonfire|создание костра|огонь|0|damage
dancing_lights|пляшущие огни|аркана|0|utility
friends|дружба|аркана|0|utility
frostbite|обморожение|лёд|0|damage
green_flame_blade|клинок зелёного пламени|огонь|0|damage
mending|починка|аркана|0|utility
produce_flame|создание пламени|огонь|0|utility
shillelagh|дубинка друида|природа|0|buff
spare_the_dying|пощада умирающего|свет|0|heal
sword_burst|взрыв клинка|аркана|0|damage
thaumaturgy|тауматургия|аркана|0|utility
thorn_whip|терновый хлыст|природа|0|damage
thunderclap|раскат грома|молния|0|damage
toll_the_dead|звон по мёртвым|некромантия|0|damage
true_strike|истинный удар|аркана|0|buff
vicious_mockery|злая насмешка|тьма|0|damage
word_of_radiance|слово сияния|свет|0|damage
absorb_elements|поглощение стихий|природа|1|buff
animal_friendship|дружба с животными|природа|1|control
armor_of_agathys|доспех Агатиса|лёд|1|buff
arms_of_hadar|руки Хадара|тьма|1|damage
bane|порча|тьма|1|control
chromatic_orb|хроматический шар|аркана|1|damage
command|приказ|свет|1|control
compelled_duel|вызов на дуэль|свет|1|control
create_destroy_water|создание и уничтожение воды|природа|1|utility
detect_evil_good|обнаружение зла и добра|свет|1|utility
detect_poison|обнаружение яда|природа|1|utility
disguise_self|маскировка|аркана|1|utility
dissonant_whispers|диссонирующий шёпот|тьма|1|damage
ensnaring_strike|опутывающий удар|природа|1|control
faerie_fire|волшебный огонь|свет|1|buff
fog_cloud|облако тумана|природа|1|control
goodberry|добрые ягоды|природа|1|heal
hex|сглаз|тьма|1|damage
hunters_mark|метка охотника|природа|1|buff
illusory_script|иллюзорный текст|аркана|1|utility
protection_evil_good|защита от зла и добра|свет|1|buff
purify_food_drink|очищение еды и питья|природа|1|utility
sanctuary|убежище|свет|1|buff
searing_smite|палящая кара|огонь|1|damage
shield_of_faith|щит веры|свет|1|buff
silent_image|беззвучный образ|аркана|1|utility
tashas_hideous_laughter|ужасный смех Таши|аркана|1|control
wrathful_smite|гневная кара|свет|1|damage
zephyr_strike|удар зефира|природа|1|damage
alter_self|изменение себя|аркана|2|buff
arcane_lock|тайный замок|аркана|2|utility
augury|предзнаменование|свет|2|utility
barkskin|кора|природа|2|buff
branding_smite|клеймящая кара|свет|2|damage
calm_emotions|успокоение эмоций|свет|2|control
cloud_of_daggers|облако кинжалов|аркана|2|damage
continual_flame|вечное пламя|огонь|2|utility
darkness|тьма|тьма|2|control
detect_thoughts|чтение мыслей|аркана|2|utility
dragon_breath|дыхание дракона|огонь|2|damage
enhance_ability|усиление способности|аркана|2|buff
enlarge_reduce|увеличение и уменьшение|аркана|2|buff
enthrall|очарование|аркана|2|control
find_steed|поиск скакуна|природа|2|utility
find_traps|поиск ловушек|природа|2|utility
flame_blade|пламенный клинок|огонь|2|damage
gentle_repose|упокоение|некромантия|2|utility
gust_of_wind|порыв ветра|природа|2|control
heat_metal|нагрев металла|огонь|2|damage
lesser_restoration|малое восстановление|свет|2|heal
locate_animals_plants|поиск животных и растений|природа|2|utility
magic_mouth|волшебные уста|аркана|2|utility
magic_weapon|волшебное оружие|аркана|2|buff
misty_step|туманный шаг|аркана|2|utility
pass_without_trace|без следа|природа|2|utility
phantasmal_force|фантазменная сила|аркана|2|damage
protection_from_poison|защита от яда|природа|2|buff
ray_of_enfeeblement|луч слабости|некромантия|2|control
rope_trick|трюк с верёвкой|аркана|2|utility
silence|тишина|аркана|2|control
suggestion|внушение|аркана|2|control
warding_bond|защитная связь|свет|2|buff
zone_of_truth|зона правды|свет|2|control
animate_dead|оживление мёртвых|некромантия|3|utility
bestow_curse|наложение проклятия|некромантия|3|control
blink|мерцание|аркана|3|buff
counterspell|контрзаклинание|аркана|3|control
glyph_of_warding|знак защиты|аркана|3|utility
magic_circle|магический круг|свет|3|buff
major_image|большой образ|аркана|3|utility
nondetection|необнаружимость|аркана|3|buff
phantom_steed|призрачный скакун|аркана|3|utility
plant_growth|рост растений|природа|3|control
protection_energy|защита от энергии|аркана|3|buff
remove_curse|снятие проклятия|свет|3|heal
revivify|оживление|свет|3|heal
sending|послание|аркана|3|utility
sleet_storm|мокрый снег|лёд|3|damage
tongues|языки|аркана|3|utility
water_walk|хождение по воде|природа|3|buff
wind_wall|стена ветра|природа|3|control
conjure_woodland|призыв лесных существ|природа|4|utility
control_water|управление водой|природа|4|control
divination|предсказание|свет|4|utility
dominate_beast|подчинение зверя|природа|4|control
fabricate|изготовление|аркана|4|utility
giant_insect|гигантское насекомое|природа|4|utility
guardian_of_faith|страж веры|свет|4|damage
hallucinatory_terrain|иллюзорная местность|аркана|4|control
locate_creature|поиск существа|природа|4|utility
phantasmal_killer|фантазменный убийца|аркана|4|damage
private_sanctum|личное святилище|аркана|4|utility
resilient_sphere|упругий шар|аркана|4|buff
secret_chest|тайный сундук|аркана|4|utility
stone_shape|обработка камня|природа|4|utility
animate_objects|оживление предметов|аркана|5|utility
antilife_shell|оболочка против жизни|некромантия|5|buff
awaken|пробуждение|природа|5|utility
commune|связь с богом|свет|5|utility
commune_with_nature|связь с природой|природа|5|utility
conjure_elemental|призыв элементаля|природа|5|utility
contact_other_plane|связь с иным планом|аркана|5|utility
creation|создание|аркана|5|utility
dispel_evil_good|изгнание зла и добра|свет|5|damage
dream|сон|аркана|5|utility
geas|гейс|аркана|5|control
greater_restoration|высшее восстановление|свет|5|heal
hallow|освящение|свет|5|utility
legend_lore|знание легенд|аркана|5|utility
mislead|обман|аркана|5|utility
modify_memory|изменение памяти|аркана|5|control
passwall|проход сквозь стену|аркана|5|utility
planar_binding|планарные оковы|аркана|5|control
raise_dead|воскрешение|некромантия|5|heal
reincarnate|перевоплощение|природа|5|heal
seeming|личина|аркана|5|utility
telekinesis|телекинез|аркана|5|control
tree_stride|шаг по деревьям|природа|5|utility
arcane_gate|тайные врата|аркана|6|utility
blade_barrier|барьер клинков|аркана|6|damage
conjure_fey|призыв феи|природа|6|utility
contingency|непредвиденное|аркана|6|buff
create_undead|создание нежити|некромантия|6|utility
eyebite|дурной глаз|некромантия|6|control
find_the_path|поиск пути|природа|6|utility
flesh_to_stone|плоть в камень|природа|6|control
forbiddance|запрет|свет|6|utility
globe_of_invulnerability|сфера неуязвимости|аркана|6|buff
guards_and_wards|стражи и защита|аркана|6|utility
harm|вред|некромантия|6|damage
magic_jar|магический сосуд|некромантия|6|utility
mass_suggestion|массовое внушение|аркана|6|control
move_earth|движение земли|природа|6|control
planar_ally|планарный союзник|аркана|6|utility
programmed_illusion|запрограммированный образ|аркана|6|utility
wall_of_ice|ледяная стена|лёд|6|control
wall_of_thorns|стена шипов|природа|6|damage
wind_walk|хождение по ветру|природа|6|buff
word_of_recall|слово возврата|свет|6|utility
mirage_arcane|мираж|аркана|7|utility
project_image|проекция образа|аркана|7|utility
resurrection|воскрешение (полное)|свет|7|heal
reverse_gravity|обратная гравитация|аркана|7|control
sequester|изоляция|аркана|7|utility
simulacrum|симулякр|аркана|7|utility
symbol|символ|аркана|7|control
whirlwind|вихрь|природа|7|damage
antimagic_field|поле антимагии|аркана|8|control
clone|клон|некромантия|8|utility
control_weather|управление погодой|природа|8|utility
demiplane|полуплан|аркана|8|utility
earthquake|землетрясение|природа|8|damage
feeblemind|слабоумие|аркана|8|control
glibness|красноречие|аркана|8|buff
holy_aura|святая аура|свет|8|buff
maze|лабиринт|аркана|8|control
mind_blank|пустой разум|аркана|8|buff
power_word_stun|слово силы: оглушение|аркана|8|control
telepathy|телепатия|аркана|8|utility
astral_projection|астральная проекция|некромантия|9|utility
gate|врата|аркана|9|utility
power_word_heal|слово силы: исцеление|свет|9|heal
prismatic_wall|призматическая стена|аркана|9|control
shapechange|изменение формы|природа|9|buff
true_polymorph|истинное превращение|аркана|9|control
true_resurrection|истинное воскрешение|свет|9|heal
weird|ужас|аркана|9|control

fire_bolt|огненный снаряд|огонь|0|damage
ray_of_frost|луч холода|лёд|0|damage
shocking_grasp|электрошок|молния|0|damage
acid_splash|кислотный всплеск|природа|0|damage
poison_spray|кислотное дыхание|яд|0|damage
eldritch_blast|мистический заряд|тьма|0|damage
sacred_flame|священное пламя|свет|0|damage
chill_touch|прикосновение холода|некромантия|0|damage
magic_missile2|волшебная стрела|аркана|1|damage
burning_hands|горящие ладони|огонь|1|damage
thunderwave|волна грома|молния|1|damage
witch_bolt|ведьмин заряд|тьма|1|damage
ice_knife|ледяной кинжал|лёд|1|damage
guiding_bolt|направленный заряд|свет|1|damage
inflict_wounds|нанесение ран|некромантия|1|damage
hellish_rebuke|адская кара|огонь|1|damage
scorching_ray|палящий луч|огонь|2|damage
shatter|дробление|молния|2|damage
moonbeam|лунный луч|свет|2|damage
spiritual_weapon|духовное оружие|свет|2|damage
flaming_sphere|огненный шар|огонь|2|damage
acid_arrow|кислотная стрела|природа|2|damage
lightning_bolt2|молния|молния|3|damage
fireball2|огненный шар взрыв|огонь|3|damage
call_lightning|призыв молнии|молния|3|damage
vampiric_touch|вампирское прикосновение|некромантия|3|damage
spirit_guardians|стражи духов|свет|3|damage
blight|увядание|некромантия|4|damage
ice_storm|ледяная буря|лёд|4|damage
wall_of_fire|стена огня|огонь|4|damage
vitriolic_sphere|кислотная сфера|природа|4|damage
flame_strike|огненный удар|огонь|5|damage
cone_of_cold|конус холода|лёд|5|damage
insect_plague|нашествие насекомых|природа|5|damage
cloudkill|смертельное облако|яд|5|damage
disintegrate|дезинтеграция|аркана|6|damage
chain_lightning|цепная молния|молния|6|damage
sunbeam|солнечный луч|свет|6|damage
circle_of_death|круг смерти|некромантия|6|damage
finger_of_death|перст смерти|некромантия|7|damage
fire_storm|огненная буря|огонь|7|damage
prismatic_spray|призматический веер|аркана|7|damage
delayed_blast|отложенный огненный шар|огонь|7|damage
sunburst|солнечная вспышка|свет|8|damage
incendiary_cloud|воспламеняющееся облако|огонь|8|damage
meteor_swarm|метеоритный дождь|огонь|9|damage
storm_of_vengeance|буря возмездия|молния|9|damage
power_word_kill|слово силы: смерть|некромантия|9|damage
healing_word|лечащее слово|свет|1|heal
cure_wounds|лечение ран|свет|1|heal
healing_spirit|дух исцеления|свет|2|heal
prayer_of_healing|молитва исцеления|свет|2|heal
aura_of_vitality|аура жизненной силы|свет|3|heal
mass_healing_word|массовое лечащее слово|свет|3|heal
cure_wounds4|лечение ран (4)|свет|4|heal
mass_cure_wounds|массовое лечение ран|свет|5|heal
heal|исцеление|свет|6|heal
regenerate|регенерация|природа|7|heal
mass_heal|массовое исцеление|свет|9|heal
shield_spell|щит|аркана|1|buff
mage_armor|доспехи мага|аркана|1|buff
bless|благословение|свет|1|buff
divine_favor|божественное благоволение|свет|1|buff
heroism|героизм|свет|1|buff
jump|прыжок|природа|1|buff
longstrider|долгий шаг|природа|1|buff
expeditious_retreat|стремительное отступление|аркана|1|buff
false_life|ложная жизнь|некромантия|1|buff
aid|помощь|свет|2|buff
blur|размытие|аркана|2|buff
mirror_image|зеркальное отражение|аркана|2|buff
invisibility2|невидимость|аркана|2|buff
spider_climb|паучье лазание|природа|2|buff
darkvision|тёмное зрение|аркана|2|buff
haste|ускорение|аркана|3|buff
fly|полёт|аркана|3|buff
gaseous_form|газообразная форма|аркана|3|buff
water_breathing|дыхание под водой|природа|3|buff
greater_invisibility|высшая невидимость|аркана|4|buff
stoneskin|каменная кожа|природа|4|buff
freedom_of_movement|свобода движений|свет|4|buff
death_ward|защита от смерти|свет|4|buff
greater_invisibility2|невидимость (улучш.)|аркана|4|buff
swift_quiver|быстрый колчан|природа|5|buff
skill_empowerment|усиление навыка|аркана|5|buff
heroes_feast|пир героев|свет|6|buff
true_seeing|истинное зрение|аркана|6|buff
divine_word|божественное слово|свет|7|buff
foresight|предвидение|аркана|9|buff
sleep|сон|аркана|1|control
charm_person|очарование личности|аркана|1|control
fear|страх|тьма|1|control
entangle|опутывание|природа|1|control
grease|жир|природа|1|control
color_spray|цветной веер|аркана|1|control
hold_person|удержание личности|аркана|2|control
web|паутина|природа|2|control
blindness|слепота|некромантия|2|control
slow|замедление|аркана|3|control
hypnotic_pattern|гипнотический узор|аркана|3|control
stinking_cloud|вонючее облако|яд|3|control
fear3|страх (3)|тьма|3|control
banishment|изгнание|свет|4|control
confusion|замешательство|аркана|4|control
polymorph|превращение|природа|4|control
hold_monster|удержание чудовища|аркана|5|control
dominate_person|подчинение личности|аркана|5|control
wall_of_force|стена силы|аркана|5|control
wall_of_stone|каменная стена|природа|5|control
hold_person_mass|массовое удержание|аркана|5|control
ottos_dance|неистовый пляс|аркана|6|control
forcecage|силовая клетка|аркана|7|control
plane_shift|смещение плана|аркана|7|control
dominate_monster|подчинение чудовища|аркана|8|control
imprisonment|заточение|аркана|9|control
time_stop|остановка времени|аркана|9|control
wish|желание|аркана|9|control
light|свет|свет|0|utility
mage_hand|волшебная рука|аркана|0|utility
prestidigitation|малая иллюзия|аркана|0|utility
minor_illusion|малая иллюзия2|аркана|0|utility
druidcraft|ремесло друида|природа|0|utility
guidance|наставление|свет|0|utility
resistance|сопротивление|свет|0|utility
message|сообщение|аркана|0|utility
detect_magic|обнаружение магии|аркана|1|utility
identify|опознание|аркана|1|utility
alarm|сигнал тревоги|аркана|1|utility
comprehend_languages|понимание языков|аркана|1|utility
feather_fall|падение пёрышком|аркана|1|utility
unseen_servant|невидимый слуга|аркана|1|utility
find_familiar|поиск фамильяра|аркана|1|utility
levitate|левитация|аркана|2|utility
knock|отмычка|аркана|2|utility
locate_object|поиск предмета|аркана|2|utility
see_invisibility|видение невидимого|аркана|2|utility
speak_with_animals|разговор с животными|природа|1|utility
speak_with_dead|разговор с мёртвыми|некромантия|3|utility
clairvoyance|ясновидение|аркана|3|utility
dispel_magic|рассеивание магии|аркана|3|utility
tiny_hut|малая хижина|природа|3|utility
dimension_door|дверь измерений|аркана|4|utility
arcane_eye|тайный глаз|аркана|4|utility
scrying|наблюдение|аркана|5|utility
teleportation_circle|круг телепортации|аркана|5|utility
teleport|телепортация|аркана|7|utility
etherealness|эфирность|аркана|7|utility
"""

ITEM_TEXT = """
bag_devouring|сумка пожирания|bag|purple|wondrous
bag_beans|сумка бобов|bag|green|wondrous
boots_striding|сапоги широкого шага|boots|leather|boots
bracers_archery|наручи лучника|bracers|leather|wondrous
brooch_shielding|брошь защиты|amulet|silver|offhand
candle_invocation|свеча призыва|scroll|white|wondrous
cape_mountebank|плащ шарлатана|cloak|red|chest
carpet_flying|летающий ковёр|bag|purple|wondrous
chime_opening|колокольчик открывания|bell|gold|wondrous
circlet_blasting|венец взрывов|ring|ember|head
cloak_arachnida|плащ арахниды|cloak|shadow|chest
cloak_bat|плащ летучей мыши|cloak|shadow|chest
crystal_ball2|хрустальный шар (точный)|orb|cyan|wondrous
cube_force|куб силы|orb|cyan|wondrous
decanter_endless_water|кувшин бесконечной воды|flask|teal|wondrous
deck_illusions|колода иллюзий|book|purple|wondrous
dimensional_shackles|оковы измерений|ring|steel|wondrous
driftglobe|парящий шар (дрейф)|orb|cyan|wondrous
dust_disappearance|пыль исчезновения|pouch|paper|wondrous
dust_dryness|пыль сухости|pouch|paper|wondrous
dust_sneezing|пыль чихания|pouch|paper|wondrous
efficient_quiver|вместительный колчан|bag|leather|wondrous
efreeti_bottle|бутыль эфрити|flask|ember|wondrous
elemental_gem|самоцвет элементаля|orb|teal|wondrous
elixir_health|эликсир здоровья|potion|red|potion
elixir_foresight|эликсир предвидения|potion|purple|potion
elixir_invisibility|эликсир невидимости|potion|white|potion
elixir_breath|эликсир дыхания|potion|teal|potion
figurine_raven|фигурка ворона|orb|black|wondrous
figurine_owl|фигурка совы|orb|hide|wondrous
figurine_silver_raven|фигурка серебряного ворона|orb|silver|wondrous
gauntlets_ogre_power2|рукавицы силы огра (пара)|bracers|hide|wondrous
gem_brightness|самоцвет сияния|orb|sun|wondrous
gem_seeing2|самоцвет зрения (точный)|orb|cyan|wondrous
gloves_swimming|перчатки плавания|bracers|teal|wondrous
goggles_night|очки ночного зрения|ring|shadow|head
helm_brilliance|шлем великолепия|helmet|holy|head
helm_comprehend|шлем понимания языков|helmet|steel|head
helm_teleportation|шлем телепортации|helmet|purple|head
horn_blasting|рог взрыва|horn|bronze|wondrous
horn_valhalla|рог вальхаллы|horn|silver|wondrous
horseshoes_speed|подковы скорости|boots|steel|boots
horseshoes_zephyr|подковы зефира|boots|teal|boots
immovable_rod2|неподвижный жезл (улучш.)|staff|steel|staff
instrument_bard|инструмент барда|book|wood|wondrous
ioun_stone|ионный камень|orb|cyan|wondrous
iron_bands|железные обручи|ring|iron|wondrous
iron_flask|железная фляга|flask|iron|wondrous
lantern_revealing|фонарь проявления|lantern|gold|wondrous
mantle_spell_resistance|мантия сопротивления магии|cloak|purple|chest
manual_golems|руководство по големам|book|stone|wondrous
medallion_thoughts|медальон мыслей|amulet|silver|offhand
mirror_trapping|зеркало ловли|shield|silver|offhand
necklace_adaptation|ожерелье адаптации|amulet|teal|offhand
necklace_fireballs|ожерелье огненных шаров|amulet|ember|offhand
necklace_prayer|ожерелье молитвы|amulet|holy|offhand
orb_dragonkind2|сфера драконьего рода (старшая)|orb|purple|wondrous
pearl_power|жемчужина силы|orb|white|wondrous
periapt_wound_closure|амулет заживления ран|amulet|holy|offhand
philter_love|фильтр любви|potion|red|potion
pipes_sewers|дудки крыс|horn|wood|wondrous
portable_hole|переносная нора|bag|purple|wondrous
potion_climbing|зелье лазания|potion|green|potion
potion_diminution|зелье уменьшения|potion|cyan|potion
potion_growth|зелье роста|potion|green|potion
potion_water_breathing|зелье дыхания под водой|potion|teal|potion
restorative_ointment|восстанавливающая мазь|potion|holy|potion
ring_animal_influence|кольцо влияния на животных|ring|green|offhand
ring_djinn_calling|кольцо призыва джинна|ring|gold|offhand
ring_elemental_command|кольцо повеления элементалями|ring|teal|offhand
ring_evasion|кольцо уклонения|ring|silver|offhand
ring_feather_falling|кольцо падения пёрышком|ring|white|offhand
ring_invisibility2|кольцо невидимости (улучш.)|ring|shadow|offhand
ring_jumping|кольцо прыжков|ring|green|offhand
ring_mind_shielding|кольцо защиты разума|ring|purple|offhand
ring_protection2|кольцо защиты (улучш.)|ring|silver|offhand
ring_regeneration2|кольцо регенерации (улучш.)|ring|holy|offhand
ring_shooting_stars|кольцо падающих звёзд|ring|sun|offhand
ring_spell_storing|кольцо хранения заклинаний|ring|arcane|offhand
ring_swimming|кольцо плавания|ring|teal|offhand
ring_telekinesis|кольцо телекинеза|ring|purple|offhand
ring_warmth2|кольцо тепла (улучш.)|ring|ember|offhand
ring_water_walking|кольцо хождения по воде|ring|cyan|offhand
robe_eyes|мантия многих глаз|robe|purple|chest
robe_scintillating|манти́я мерцания|robe|arcane|chest
robe_stars|мантия звёзд|robe|purple|chest
robe_archmagi|мантия архимага|robe|purple|chest
rod_absorption|жезл поглощения|staff|purple|staff
rod_alertness|жезл бдительности|staff|steel|staff
rod_enemy_detection|жезл обнаружения врагов|staff|gold|staff
rod_immovable|жезл неподвижности|staff|steel|staff
rod_lordly_might|жезл владычества|staff|gold|staff
rod_rulership|жезл правления|staff|gold|staff
rod_security|жезл безопасности|staff|steel|staff
rope_entanglement|верёвка опутывания|rope|hide|wondrous
scarab_protection|скарабей защиты|amulet|bronze|offhand
sending_stones|камни посланий|orb|stone|wondrous
slippers_spider|туфли паука|boots|shadow|boots
sovereign_glue|суверенный клей|flask|hide|wondrous
stone_controlling_earth|камень повеления землёй|orb|stone|wondrous
stone_good_luck|камень удачи|orb|moon|wondrous
talisman_pure_good|талисман чистого добра|amulet|holy|offhand
talisman_sphere|талисман сферы|amulet|arcane|offhand
talisman_ultimate_evil|талисман абсолютного зла|amulet|black|offhand
tome_clear_thought|фолиант ясных мыслей|book|paper|wondrous
tome_leadership|фолиант лидерства|book|gold|wondrous
tome_understanding|фолиант понимания|book|paper|wondrous
universal_solvent|универсальный растворитель|flask|green|wondrous
vorpal_sword2|меч отсечения голов|sword|silver|sword
wand_binding|палочка связывания|staff|purple|staff
wand_enemy_detection|палочка обнаружения врагов|staff|gold|staff
wand_fear|палочка страха|staff|shadow|staff
wand_fireballs2|палочка огненных шаров (улучш.)|staff|ember|staff
wand_lightning2|палочка молний (улучш.)|staff|cyan|staff
wand_magic_detection|палочка обнаружения магии|staff|arcane|staff
wand_magic_missiles2|палочка волшебных стрел (улучш.)|staff|purple|staff
wand_paralysis|палочка паралича|staff|shadow|staff
wand_secrets|палочка секретов|staff|arcane|staff
wand_web|палочка паутины|staff|green|staff
wand_wonder|палочка чудес|staff|gold|staff
well_many_worlds|колодец многих миров|orb|purple|wondrous
wind_fan|веер ветра|fan|teal|wondrous
winged_boots|крылатые сапоги|boots|white|boots
"""

RACE_TEXT = """
human|Люди|+1 ко всем характеристикам|универсалы: скидка у людей, лишний контракт
elf|Эльфы|+2 Ловкость|ночное зрение, скорость 35, иммунитет к магическому сну
dwarf|Гномы|+2 Телосложение|тёмное зрение, стойкость к яду, знание камня
halfling|Полурослики|+2 Ловкость|удача, бесстрашие, скрытность
dragonborn|Драконорождённые|+2 Сила, +1 Харизма|дыхание дракона, сопротивление стихии
gnome|Гномы-иллюзионисты|+2 Интеллект|малая иллюзия, ремесло
half_elf|Полуэльфы|+2 Харизма|два навыка на выбор, ночное зрение
half_orc|Полуорки|+2 Сила|неутомимость, свирепые удары
tiefling|Тифлинги|+1 Интеллект, +2 Харизма|адское сопротивление, огонь
"""


def _rows(text):
    out = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        out.append([c.strip() for c in line.split("|")])
    return out


def palette(name):
    from spec import PALETTES as item_palettes
    from srd import PALETTES as creature_palettes
    return creature_palettes.get(name) or item_palettes.get(name) or item_palettes["iron"]


MONSTERS = [(r[0], r[1], r[2], r[3], int(r[4])) for r in _rows(MONSTER_TEXT)]
WEAPONS = [(r[0], r[1], int(r[2]), r[3], r[4]) for r in _rows(WEAPON_TEXT)]
ARMOR = [(r[0], r[1], r[2], int(r[3]), r[4]) for r in _rows(ARMOR_TEXT)]
SPELLS = [(r[0], r[1], r[2], int(r[3]), r[4]) for r in _rows(SPELL_TEXT)]
ITEMS = [(r[0], r[1], r[2], r[3], r[4]) for r in _rows(ITEM_TEXT)]
RACES = [(r[0], r[1], r[2], r[3]) for r in _rows(RACE_TEXT)]
