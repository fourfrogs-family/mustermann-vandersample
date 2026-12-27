"""The words on the example family's trading cards (27 Dec 2026). Fictional people; every fact is one the archive already
publishes on the Wheel or in the StoryMap's family stories. Same rules and fields as the other archives' cards_text.py:
nobody living, light on death and illness, no questions. [[P101|Otto]] in a back story links to that person.
"""

BRANCHES = {'mustermann': ('Mustermann', '#4A6FA5'), 'lefaux': ('Lefaux', '#9C4A6B'),
            'vandersample': ('Vandersample', '#C08A2E'), 'tresample': ('Tresample', '#3E7B5A')}

BRANCH_CARDS = {
    'mustermann': {'fun': 'From the Texas hills to an Oregon apple orchard.'},
    'lefaux': {'fun': 'From Normandy to New Orleans, then up the river to St. Louis.'},
    'vandersample': {'fun': 'From the flax fields of West Flanders to the plow works of Moline.'},
    'tresample': {'fun': 'From Cornwall’s tin mines to Michigan’s copper country.'},
}

MAP = 'From the StoryMap’s family stories.'

CARDS = [
    # ---------------- Mustermann ----------------
    dict(id='walt', role='Shop teacher', branch='mustermann', pid='P100', name='Walter “Walt” Mustermann',
         photo='img-urdav2m56g.jpg', photo_year='about 1955',
         fun='Born on the Fourth of July and never let anyone forget it.',
         back='Walt was born during the 1919 Independence Day parade in Salem, Oregon, and he always insisted the fireworks were '
              'for him. He served as an Army medic, where he met a nurse named [[P200|June Lefaux]] over a patient who refused '
              'to take his medicine from either of them. They teamed up, won, and kept teaming up. Afterwards he taught '
              'high-school shop.',
         stats=[('Known as', 'Walt'), ('Birthday', '4 July 1919'), ('Service', 'Army medic')], src=MAP),
    dict(id='otto', role='Orchard owner', branch='mustermann', pid='P101', name='Otto Mustermann',
         photo='img-bqejrrasp3.jpg', photo_year='1910',
         fun='Read one pamphlet about Oregon apples and packed a boxcar.',
         back='Otto was a carpenter who decided Texas was too hot. In 1911 he and [[P102|Clara]] filled a boxcar with tools, '
              'furniture and a crate of Texas pecans, and rode it most of the way to Salem. The pecan tree never fruited. The '
              'apple orchard did, and it fed three generations.',
         stats=[('First trade', 'Carpenter'), ('Big move', 'Texas to Oregon, 1911'), ('Travelled by', 'Boxcar')], src=MAP),
    dict(id='heinrich', role='Rancher', branch='mustermann', pid='P103', name='Heinrich Mustermann',
         photo='img-x3um6tpzgw.jpg', photo_year='about 1895',
         fun='A Texas rancher whose family came to the hills by oxcart.',
         back='Heinrich was born in Fredericksburg in 1850, four years after his parents reached the new town. His father '
              '[[P107|Johann]] had walked most of the way from Galveston, because the oxcart was full of children.',
         stats=[('Born', 'Fredericksburg, Texas'), ('Work', 'Rancher')],
         src='From the Wheel and the StoryMap’s family stories.'),
    dict(id='lina', role='Voyager', branch='mustermann', pid='P106', name='Lina Schulte',
         photo='img-tndbdarwzw.jpg', photo_year='about 1900',
         fun='Said yes on the station platform, once she had looked him over.',
         back='[[P105|August Brandt]] left Oldenburg at eight and never forgot the little girl next door. In 1880 he sent her '
              'one letter, one steamship ticket and one question. Lina crossed alone at eighteen, through Hamburg and New York, '
              'then rode four days of trains to Texas. She told her grandchildren she would have said yes in the letter, but '
              'she wanted to check his teeth first.',
         stats=[('Born', 'Wildeshausen, Oldenburg'), ('Crossed', 'Alone, at 18'), ('Last leg', 'Four days of trains')], src=MAP),
    dict(id='friedrich', role='Cooper', branch='mustermann', pid='P109', name='Friedrich Weber',
         photo='img-poocj88xj4.jpg', photo_year='about 1860',
         fun='Landed on an open beach with a barrel of nails and two featherbeds.',
         back='In December 1844 Friedrich and [[P110|Katharina]] came ashore in Texas with a cooper’s tools. The landing place '
              'grew into the port of Indianola, which greeted German settlers for thirty years until two hurricanes washed it '
              'away.',
         stats=[('Landed', 'December 1844'), ('Trade', 'Cooper'), ('Brought', 'Nails, tools, two featherbeds')], src=MAP),
    # ---------------- Lefaux ----------------
    dict(id='june', role='Nurse', branch='lefaux', pid='P200', name='June Lefaux',
         photo='img-fzbqz45q9j.jpg', photo_year='about 1965',
         fun='Born in June, married in June, and named for the month.',
         back='[[P201|Marcel]] had a list of saints’ names ready for a daughter. When she arrived on the third of June he looked '
              'out of the window and said “June”. She became an Army nurse and later a school nurse, and married '
              '[[P100|Walt Mustermann]] in June 1947. She wouldn’t hear of any other month.',
         stats=[('Birthday', '3 June 1921'), ('Service', 'Army nurse'), ('Later', 'School nurse')], src=MAP),
    dict(id='marcel', role='Corporal', branch='lefaux', pid='P201', name='Marcel Lefaux',
         photo='img-s84uqgx9yw.jpg', photo_year='about 1912',
         fun='The only man in his company who could read the road signs.',
         back='Marcel was sent to France in 1918, and reading French got him promoted to corporal. He sent home a postcard of '
              'Normandy, addressed to a grandfather who had left it long before. Back in St. Louis he was a streetcar conductor.',
         stats=[('Service', 'France, 1918'), ('Secret weapon', 'French'), ('Work', 'Streetcar conductor')], src=MAP),
    dict(id='louis', role='Cooper', branch='lefaux', pid='P203', name='Louis Lefaux',
         photo='img-rhct5es8ec.jpg', photo_year='about 1900',
         fun='Took a canary named Monsieur up the Mississippi.',
         back='In 1885 Louis and [[P204|Amélie]] boarded a sternwheeler in New Orleans with a crate of cooper’s tools and a '
              'caged canary. Eight days later they landed at St. Louis. Monsieur sang the whole way and lived another eleven '
              'years. Louis’s sister Célestine stayed in New Orleans, and the two wrote to each other every month for forty-four '
              'years.',
         stats=[('Trade', 'Cooper'), ('River trip', 'Eight days, 1885'), ('Passenger', 'Monsieur, a canary')], src=MAP),
    dict(id='catherine', role='Centenarian', branch='lefaux', pid='P206', name='Catherine Weydert',
         photo='img-bcsnqjkve3.jpg', photo_year='about 1915',
         fun='Counted the candles on her hundredth birthday cake. One was missing.',
         back='Catherine was born in a Luxembourg village in 1865 and was still telling everyone what to do in 1966. On her '
              'hundred-and-first birthday she counted the candles again. About right, she said.',
         stats=[('Born', 'Hosingen, Luxembourg'), ('Reached', '101')], src=MAP),
    dict(id='joseph', role='Mill hand', branch='lefaux', pid='P207', name='Joseph Lefaux', photo=None, art='ship',
         fun='Met a stranger on the quay and stepped off the ship engaged.',
         back='Joseph came from Normandy and [[P208|Odile Schaeffer]] from Alsace, and they didn’t speak quite the same French. '
              'They met at Le Havre in March 1852, waiting for the same cotton ship. By the time it reached New Orleans seven '
              'weeks later they were engaged, and they married that June. Odile spent fifty years correcting his pronunciation.',
         stats=[('Sailed', 'March 1852'), ('Crossing', 'Seven weeks'), ('Married', 'June 1852')], src=MAP),
    # ---------------- Vandersample ----------------
    dict(id='hank', role='Tool-and-die maker', branch='vandersample', pid='P300', name='Henry “Hank” Vandersample',
         photo='img-37qtn4mreb.jpg', photo_year='about 1950',
         fun='Kept calling the operator for numbers he didn’t need.',
         back='Hank spoke Flemish at home until first grade. Home on leave in 1943, he rang the switchboard so often that '
              '[[P400|Rose Tresample]] knew his voice by the third call. They married in June 1946, after he came home for good.',
         stats=[('Known as', 'Hank'), ('First language', 'Flemish'), ('Work', 'Farm-implement plant')],
         src='From the Wheel and the StoryMap’s family stories.'),
    dict(id='charles', role='Foundry molder', branch='vandersample', pid='P301', name='Cyriel “Charles” Vandersample',
         photo='img-ch7ej5zfnu.jpg', photo_year='about 1919',
         fun='Went home for six weeks and stayed seven years.',
         back='Charles sailed for America in 1910 with one suitcase. He went back to Lichtervelde in 1913 to see his father, '
              'planning to stay six weeks, and the war kept him in Flanders. He married [[P302|Elodie Desmet]] from Roeselare, '
              'and in March 1920 they sailed for New York together.',
         stats=[('Atlantic crossings', '3'), ('First trip', '1910, one suitcase'), ('Work', 'Foundry molder, Moline')], src=MAP),
    dict(id='elodie', role='Lace maker', branch='vandersample', pid='P302', name='Elodie Desmet',
         photo='img-7apkpn7vdj.jpg', photo_year='about 1955',
         fun='Packed a pillow of bobbin lace in her trunk.',
         back='Elodie came from Roeselare in West Flanders with [[P301|Charles]] in 1920. She sold her lace at the Moline church '
              'bazaar for forty years.',
         stats=[('Craft', 'Bobbin lace'), ('Best stall', 'Moline church bazaar')], src='From the Wheel.'),
    dict(id='isabella', role='Christmas baby', branch='vandersample', pid='P310', name='Isabella Maes', photo=None, art='church',
         fun='Two presents or none. She never once accepted none.',
         back='Isabella was baptised in Lichtervelde on Christmas Day 1795. For the rest of her life she insisted that meant she '
              'got two presents or none at all.',
         stats=[('Baptised', '25 December 1795'), ('Home', 'Lichtervelde, West Flanders')], src=MAP),
    # ---------------- Tresample ----------------
    dict(id='rose', role='Telephone operator', branch='tresample', pid='P400', name='Rose Tresample',
         photo='img-f2qrhvvimu.jpg', photo_year='1943',
         fun='Went to Moline for war work and stayed for a tool-and-die maker.',
         back='Rose left Calumet in 1943 to work the switchboard at a Moline war plant. One caller kept asking for numbers he '
              'didn’t need, and by the third call she knew his voice. She married [[P300|Hank Vandersample]] in June 1946.',
         stats=[('Born', 'Calumet, Michigan'), ('Post', 'Switchboard, Moline, 1943')], src=MAP),
    dict(id='thomas', role='Mine captain', branch='tresample', pid='P401', name='Thomas Tresample',
         photo='img-jz7kvmein4.jpg', photo_year='about 1945',
         fun='Twenty minutes older than his twin, and he always said so.',
         back='Nobody outside the family could tell Thomas and his brother John apart. They swapped places at school, at the mine '
              'and, family legend says, once at a dance. John always said he was the better-looking one.',
         stats=[('Twin', 'John, 20 minutes younger'), ('Started as', 'Copper miner'), ('Rose to', 'Mine captain')], src=MAP),
    dict(id='william', role='Tin miner', branch='tresample', pid='P403', name='William Tresample',
         photo='img-ryn3h7w85q.jpg', photo_year='about 1895',
         fun='Left Cornwall at sixteen with his mother’s pasty recipe.',
         back='William brought his father’s tin-mining skills to Pennsylvania and then to Michigan. At the Calumet mine '
              '[[P404|Jane]]’s pasties got so famous that the Finnish miners started bringing their own versions to compare.',
         stats=[('Left home', 'At 16'), ('Mines', 'Cornwall, Pennsylvania, Michigan'), ('Lunch', 'Pasty')], src=MAP),
    dict(id='franz', role='Orange grower', branch='tresample', pid='P405', name='Franz Gerlach',
         photo='img-l9d8nfkrgq.jpg', photo_year='about 1880',
         fun='Swapped Florida oranges for Michigan snow.',
         back='Franz came from Westphalia to grow oranges in a German colony in Florida, and for eleven years it worked. In one '
              'February night in 1895 the Great Freeze split every tree in his grove. By summer he and [[P406|Theresia]] had the '
              'family on a train to the copper country, where at least the cold was expected.',
         stats=[('First crop', 'Oranges'), ('Grove lost', 'February 1895'), ('Next trade', 'Mine carpenter')], src=MAP),
]

ADD_STORY = {}
