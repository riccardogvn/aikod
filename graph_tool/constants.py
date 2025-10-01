# %%
# these need to be in this order; don't change it
ROME_NUMS = ['XXI', 'XX', 'XIX', 'XVIII', 'XVII', 'XVI', 'XV', 'XIV', 'XIII', 'XII', 'XI', 'IX', 'X', 'VIII', 'VII', 'VI', 'IV', 'V', 'III', 'II', 'I']

# these also need to be in this order; values are converted to integer by returning the reverse index of each list element
ORDINALS = ['twenty-first', 'twentieth', 'nineteenth', 'eighteenth', 'seventeenth', 'sixteenth', 'fifteenth', 'fourteenth', 'thirteenth', 'twelfth',
            'eleventh', 'tenth', 'ninth', 'eighth', 'seventh', 'sixth', 'fifth', 'fourth', 'third', 'second', 'first']

# used to convert 1/2, 1/4, etc. to strings
FRACTIONS_DICT = {'1/2': 'first half',
                  '2/2': 'second half',
                  '1/4': 'first quarter',
                  '2/4': 'second quarter',
                  '3/4': 'third quarter',
                  '4/4': 'fourth quarter'}

# dictionary of the start and end dates for vague descriptive strings
DATE_TRIPLES = [['first half', '00-01-01', '49-12-31'],
                ['second half', '50-01-01', '99-12-31'],
                ['last half', '50-01-01', '99-12-31'],
                ['first quarter', '00-01-01', '24-12-31'],
                ['second quarter', '25-01-01', '49-12-31'],
                ['third quarter', '50-01-01', '74-12-31'],
                ['fourth quarter', '75-01-01', '99-12-31'],
                ['last quarter', '75-01-01', '99-12-31'],
                ['mid', '25-01-01', '74-12-31'],
                ['begin', '00-01-01', '24-12-31'],
                ['early', '00-01-01', '24-12-31'],
                ['end', '75-01-01', '99-12-31'],
                ['late', '75-01-01', '99-12-31']]

# helps assign date ranges to vague descriptive strings
DATE_STRINGS = [x[0] for x in DATE_TRIPLES]

# add "?" to relationships with date objects that contain one of these substrings
UNCERTAINTY_SUBSTRINGS = ['approx', ' or ', 'sau ', 'around', 'roughly', '?']

# substrings that indicate the date is BCE
BCE_STRS = [r'a. chr', 'bc', 'bce', r'b.c']

# used to map date ranges when key words present
DATE_RANGE_DICT = {'after': '#hasStartDate',
                   'după': '#hasStartDate',
                   'from': '#hasStartDate',
                   'before': '#hasEndDate',
                   'ante': '#hasEndDate',
                   'until': '#hasEndDate'}

# index + 1 corresponds to month integer; eventually will need to incorporate multi-language aliases or pre-processing step of translating to english
MONTHS = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']

ROMANIAN_MONTHS = ['ianuarie', 'ian', 'februarie', 'feb', 'martie', 'mar', 'aprilie', 'apr', 'mai', 'mai', 'iunie', 'iunie', 'iulie', 'iulie',
                   'august', 'aug', 'septembrie', 'sept', 'octombrie', 'oct', 'noiembrie', 'noem', 'decembrie', 'dec']


# DICTIONARIES FOR ONTOLOGISER

# activities
ACTIVITIES_DICT = {
    '#GroundActivity': ['exterior', 'pictura', 'frescă', 'consolidată', 'intervenţii', 'strămutată', 'transf.', 'strămutat', 'neprecizat'],
    '#Assessment': ['assessment', 'diagnoză', 'evaluare de teren'],
    '#Destruction': ['destruction', 'demolition', 'demolată', 'arsă'],
    '#Discovery': ['discovery', 'descoperire'],
    '#Restoration': ['restoration', 'restaurată', 'repictată', 'refăcută', 'ref.', 'refaceri', 'refacere', 'pictată', 'zugrăvită', 'restaurat',
                     'rest.', 'restaurare'],
    '#Excavation': ['săpături', 'săpătură'],
    '#Expansion': ['adăugiri', 'mărită', 'extinderi', 'extinsă'],
    '#Modification': ['modif.', 'modificări'],
    '#Periegesis': ['periegesis', 'geographical survey', 'periegheză', 'sondaj', 'periegheze', 'sondaje'],
    '#Reconstruction': ['reconst.', 'reconstruită', 'reclădită', 'reclăd.', 'reconstruit', 'reconstr.', 'rezidită'],
    '#Repair': ['reparată', 'rep.', 'reparaţie'],
    '#Research': ['research', 'cercetări', 'cercetare', 'cercetările']
}

# artifact and material types
ARTS_DICT = {
    '#Books': ['book', 'novel', 'biography', 'manuscript'],
    '#Ceramics': ['ceramic', 'pottery'],
    '#Clothing': ['clothing', 'garment', 'shirt'],
    '#DecorativeArt': ['decorative'],
    '#Document': ['document'],
    '#Drawing': ['drawing', 'pastel', 'pencil', 'charcoal'],
    '#Furniture': ['furniture', 'clock', 'chair', 'table'],
    '#Gemstone': ['gemstone', 'precious stone', 'pearl', 'emerald', 'sapphire', 'diamond', 'topaz', 'agate', 'amethyst', 'ruby', 'garnet', 'jade',
                  'lapis lazuli', 'opal', 'peridot', 'quartz', 'tanzanite'],
    '#Glass': ['glass', 'enamel'],
    '#Icon': ['icon'],
    '#Jewellery': ['jewellery', 'jewelry', 'ring', 'fibula', 'bracelet', 'necklace', 'watch', 'caboson'],
    '#Metal': ['metal', 'silver', 'gold', 'brass', 'bronze', 'iron', 'steel', 'appliqué', 'aplica', 'copper'],
    '#Money': ['money', 'coin', 'banknote', 'numismatics'],
    '#MusicalInstruments': ['instrument'],
    '#Painting': ['painting', 'oil', 'acrylic', 'watercolour', 'gouache', 'tempera'],
    '#Paper': ['paper', 'cardstock', 'parchment', 'cardboard'],
    '#Plastic': ['plastic'],
    '#Print': ['print'],
    '#ReligiousAndRitualObject': ['religious', 'ritual', 'cult', 'icon', 'crucifix', 'idol'],
    '#Sculpture': ['sculpture', 'bust', 'statue', 'statuette', 'idol'],
    '#Stone': ['stone', 'mineral', 'marble', 'basalt', 'limestone', 'alabaster', 'sandstone', 'granite'],
    '#Textile': ['textile', 'fabric', 'cotton', 'silk', 'clothing', 'garment', 'wool', 'velvet', 'linen', 'polyester', 'leather', 'lace', 'satin',
                 'brocade', 'cashmere'],
    '#Vessels': ['vessel', 'dish', 'amphora', 'bowl', 'cup', 'vase', 'krater', 'kylix', 'glassware', 'plate'],
    '#Weapons': ['weapon', 'gun', 'sword', 'pistol', 'rifle', 'bayonet', 'rapier'],
    '#Wood': ['wood']
}

# artifact statuses/conditions
STATUS_DICT = {
    '#Missing': ['missing', 'lost', 'disappeared', 'vanished', 'gone'],
    '#Stolen': ['stole', 'theft', 'taken', 'rob', 'heist', 'burgl', 'larceny', 'thief', 'abduct'],
    '#Looted': ['looted', 'pillage', 'pilfer', 'plunder'],
    '#Recovered': ['recover', 'retrieve', 'found', 'reclaim', 'salvage'],
    '#Restituted': ['restitute', 'given back', 'return'],
    '#Repatriated': ['repatriate'],
    '#Seized': ['seize', 'confiscate', 'impound', 'requisition', 'take'],
    '#Damaged': ['damage', 'vandal', 'deface', 'injure'],
    '#Destroyed': ['destroy', 'demolish', 'ruin', 'smash']
}

# organisations
ORGS_DICT = {
    '#Abbey': ['abbey'],
    '#Basilica': ['basilica', 'bazylika'],
    '#Belfry': ['belfry'],
    '#Cathedral': ['cathedral', 'katedra'],
    '#Chapel': ['chapel', 'kaplica'],
    '#Church': ['church', 'kościoł', 'kościół', 'kosciół', 'kościele'],
    '#Company': ['company', 'srl', 'ltd', 'antykwariat'],
    '#Diocese': ['diocese', 'diecezjalna'],
    '#Government': ['government', 'state', 'staat', 'stadt', 'urząd', 'izba', 'skarb', 'sanitarna', 'ambasada', 'ratusz', 'karny',
                    'miast', 'gmina', 'parafia', 'narodowa'],
    '#Hermitage': ['hermitage'],
    '#Hospital': ['hospital', 'infirmary'],
    '#Library': ['library', 'biblioteka'],
    '#Monastery': ['monastery', 'cloister', 'monastic', 'monk', 'klasztor'],
    '#Mosque': ['mosque'],
    '#Museum': ['museum', 'muzeum', 'zbiory', 'kolekcje'],
    '#Palace': ['palace'],
    '#School': ['school', 'university', 'college', 'gimnazjum', 'uniwersytet', 'akademia', 'liceum', 'seminari', 'kolekcja', 'korpus',
                'jesziwa'],
    '#Synagogue': ['synagogue', 'synagoga', 'boźnica'],
    '#Temple': ['temple'],
    '#PlaceOfWorship': ['place of worship', 'house of prayer', 'św']
}

ROLES_DICT = {
    '#Academic': ['academic', 'professor', 'university', 'lectur', 'lector', 'faculty', 'teacher', 'pedagog', 'teach', 'educat', 'phd', 'master',
                  r'dr.', r'drd.', r'prof.'],
    '#Administrator': ['administrator', 'treasurer', 'secretary', 'financial', 'dean'],
    '#Advisor': ['advisor', 'consult'],
    '#Analyst': ['analyst', 'investigator', 'investigations', 'statistician', 'inspector'],
    '#Archaeologist': ['archaeolog', 'archeolog', 'arheolog', 'excavation'],
    '#Architect': ['architect'],
    '#Archivist': ['archiv'],
    '#Artist': ['artist', 'painter', 'engraver', 'photograph', 'design', 'illustrat', 'sculptor', 'draughts', 'drafts', 'drawing'],
    '#Assistant': ['assistant'],
    '#Author': ['author', 'writer', 'novelist', 'journalist', 'reporter'],
    '#Bidder': ['bidder'],
    '#Buyer': ['buyer', 'purchaser', 'client'],
    '#Caller': ['caller'],
    '#Collector': ['collector'],
    '#Conservator': ['conserv', 'preserv'],
    '#Dealer': ['dealer', 'middleman', 'trade', 'broker', 'intermediary'],
    '#Director': ['director', 'principal', 'supervisor', 'head', 'manager', 'chief', 'manage'],
    '#Donor': ['donor', 'patron', 'financier', 'sponsor', 'philanthrop', 'benefect', 'donate'],
    '#Engineer': ['engineer'],
    '#Expert': ['expert'],
    '#Forger': ['forger', 'counterfeit'],
    '#GovernmentOfficial': ['government', 'state', 'military', 'senator', 'politician', 'minister', 'ministry'],
    '#Heir': ['heir', 'successor', 'inheritor', 'beneficiary'],
    '#Historian': ['historian', 'historical'],
    '#Informant': ['informant', 'snitch'],
    '#Insurer': ['insurer', 'insurance', 'guarantor'],
    '#Judge': ['judge', 'magistrate'],
    '#LawEnforcement': ['police', 'investigator', 'detective', 'agent', 'warden', 'law enforcement', 'customs', 'authority'],
    '#Lawyer': ['lawyer', 'attorney', 'legal', 'counsel'],
    '#Librarian': ['librar', 'bubliograf', 'biblio'],
    '#Looter': ['looter', 'raider', 'tombarol'],
    '#MetalDetectorist': ['metal detector', 'metal-detector'],
    '#MilitaryOfficial': ['military', 'army', 'navy', 'soldier', 'lieutenant', 'leftenant', 'colonel'],
    '#Museographer': ['museograph', 'museum', 'curator', 'museolog', 'muzegraf', 'exhibitions', 'collections'],
    '#Notary': ['notary'],
    '#Numismatist': ['numismati', 'coins'],
    '#Owner': ['owner', 'holder'],
    '#Person': ['person'],
    '#Publisher': ['publish', 'editor'],
    '#ReligiousOfficial': ['religio', 'pastor', 'diocesan', 'church', 'priest', 'synagogue', 'imam', 'bishop', 'mullah', 'rabbi', 'spiritual'],
    '#Researcher': ['research', 'history', 'historian'],
    '#Restorer': ['restorer', 'restoration', 'restaurat'],
    '#Retired': ['retired', 'pensioner', 'pensionat'],
    '#Scientist': ['chemist', 'chemistry', 'physicist', 'physics', 'laboratory', 'biologist', 'biology', 'scientist', 'scientific', 'ethnographer',
                   'ethnography', 'botanical', 'botanist', 'anthropologist', 'anthropology', 'geologist', 'geology', 'sociologist', 'sociology'],
    '#Seller': ['seller', 'vendor', 'retailer', 'merchant', 'dealer', 'sales'],
    '#Smuggler': ['smuggler'],
    '#Student': ['student', 'doctoral', 'masters', 'trainee', 'graduate'],
    '#Technician': ['technician', 'technical', 'programmer', 'computer'],
    '#Trafficant': ['trafficant', 'trafficker', 'fence'],
    '#Witness': ['witness', 'bystander', 'spectator', 'onlooker']
}

# relationships
RELS_DICT = {
    '#isGodchildOf': ['goddaughter', 'godson', 'godchild'],
    '#isGodparentOf': ['godmother', 'godfather', 'godparent'],
    '#isGrandchildOf': ['granddaughter', 'grandson', 'grandchild'],
    '#isGrandparentOf': ['grandfather', 'grandmother', 'grandparent'],
    '#isStepbrotherOf': ['stepbrother', 'step-brother'],
    '#isStepdaughterOf': ['stepdaughter', 'step-daughter'],
    '#isStepfatherOf': ['stepfather', 'step-father'],
    '#isStepmotherOf': ['stepmother', 'step-mother'],
    '#isStepsisterOf': ['stepsister', 'step-sister'],
    '#isStepsonOf': ['stepson', 'step-son'],
    # the relationships above need to come first otherwise they will be filtered out by "brother", "daughter", etc
    '#isAcquaintanceOf': ['acquaintance', 'associate'],
    '#isAdvisorOf': ['adviser', 'consultant', 'counsel', 'aide'],
    '#isAllyOf': ['ally'],
    '#isAssistantOf': ['assistant'],
    '#isAuntOf': ['aunt'],
    '#isBrotherInLawOf': ['brother-in-law'],
    '#isBrotherOf': ['brother'],
    '#isBusinessPartnerOf': ['business partner'],
    '#isCloseFriendOf': ['friend', 'personal relationship', 'matchmaker'], 
    '#isColleagueOf': ['colleague', 'coworker'],
    '#isConfidantOf': ['confidant'],
    '#isCousinOf': ['cousin'],
    '#isDaughterInLawOf': ['daughter-in-law'],
    '#isDaughterOf': ['daughter'],
    '#isEmployeeOf': ['employee', 'staff'],
    '#isEmployerOf': ['boss', 'head', 'employer', 'controlled company', 'principal'],
    '#isFatherInLawOf': ['father-in-law'],
    '#isFatherOf': ['father'],
    '#isHusbandOf': ['husband'],
    '#isMenteeOf': ['mentee', 'successor', 'protege', 'protégé', 'trainee'],
    '#isMentorOf': ['predecessor', 'mentor'],
    '#isMotherInLawOf': ['mother-in-law'],
    '#isMotherOf': ['mother'],
    '#isNephewOf': ['nephew'],
    '#isNieceOf': ['niece'],
    '#isParentInLawOf': ['parent-in-law'],
    '#isPartnerOf': ['partner'],
    '#isSisterInLawOf': ['sister-in-law'],
    '#isSisterOf': ['sister'],
    '#isSonInLawOf': ['son-in-law'],
    '#isSonOf': ['son'],
    '#isSpouseOf': ['spouse'],
    '#isSubordinateOf': ['subordinate'],
    '#isUncleOf': ['uncle'],
    '#isWifeOf': ['wife']
}

TAX_DICTS = {
    '#Artefact': ARTS_DICT,
    '#Organisation': ORGS_DICT,
    '#PlaceOfWorship': ORGS_DICT,
    # '#Actor': ROLES_DICT, # first we need a more accurate way of distinguishing People from Organisations (NLP?) after which we can assign roles
    '#Person': ROLES_DICT,
    '#Expert': ROLES_DICT,
    '#Activity': ACTIVITIES_DICT,
    '#GroundActivity': ACTIVITIES_DICT,
    '#Event': ACTIVITIES_DICT,
    '#isRelatedTo': RELS_DICT
}

NUM_PATTERN = r'[0-9]{1,}[.]?[0-9]{0,}'
DIMENSIONS = ['height', 'width', 'depth', 'diameter']

PERSON_TAGS = [x for x in ROLES_DICT.keys()]

SKIP_LIST = ['a', 'about', 'above', 'after', 'again', 'against', 'all', 'am', 'an', 'and', 'any', 'are', 'as', 'at', 'be', 'because', 'been',
             'before', 'being', 'below', 'between', 'both', 'but', 'by', 'can', 'did', 'do', 'does', 'doing', 'down', 'during', 'each', 'few',
             'for', 'from', 'further', 'had', 'has', 'have', 'having', 'he', 'her', 'here', 'hers', 'herself', 'him', 'himself', 'his', 'how', 'if',
             'in', 'into', 'is', 'it', 'its', 'itself', 'just', 'me', 'more', 'most', 'my', 'myself', 'no', 'nor', 'not', 'now', 'of', 'off', 'on',
             'once', 'only', 'or', 'our', 'ours', 'ourselves', 'out', 'over', 'own', 'per', 'same', 'she', 'should', 'so', 'some', 'such', 'than',
             'that', 'the', 'their', 'theirs', 'them', 'themselves', 'then', 'there', 'these', 'they', 'this', 'those', 'through', 'throughout',
             'to', 'too', 'under', 'until', 'up', 'via', 'very', 'was', 'we', 'were', 'what', 'when', 'where', 'which', 'while', 'who', 'whom',
             'why', 'will', 'with', 'yet', 'you', 'your', 'yours', 'yourself', 'yourselves']
UNKNOWN = ['unknown', 'anoninem', 'anonymous', 'anonim', 'necunoscut', 'neştiut', 'obscur', 'onbekend']
HONORIFICS = [r'dr.', r'drd.', 'habilitat']

LOC_KW = ['#Location', '#City', '#Region', '#Country']
REGION_KW = ['county', 'commune', 'parish', 'locality' 'province']
COUNTRY_PROPS = ['name', 'official_name', 'common_name', 'alpha_2', 'alpha_3', 'flag', 'numeric']

