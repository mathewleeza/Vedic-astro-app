"""
Detailed narrative interpretation for D1 (Rasi) and D9 (Navamsa).

These are classical Parashari readings — descriptive, paragraph-style —
designed to give the user a meaningful character study and life-theme map
rather than a one-liner. Sources: Brihat Parashara Hora Shastra,
Phaladeepika, Saravali, and standard Jyotish nakshatra catalogues.
"""

from __future__ import annotations
from typing import Dict, List, Optional


# ===========================================================================
# 1.  NAKSHATRA CHARACTER PROFILES (all 27)
# ===========================================================================
# Each entry: deity, symbol, gana (temperament class), yoni (animal/sexual nature),
# guna, varna, key personality narrative.

NAKSHATRA_PROFILE = {
    "Ashwini": {
        "deity": "Ashwini Kumaras (the celestial physicians)", "symbol": "Horse's head",
        "lord": "Ketu", "gana": "Deva (divine)", "yoni": "Horse (male)",
        "narrative": (
            "You move through life with the speed and brightness of the dawn. "
            "Pioneering, restless, and quick to begin, you are a natural healer "
            "and rescuer, drawn to what is fresh and untried. Initiative is your "
            "great strength; impatience and a tendency to leave things half-finished "
            "are the shadow side. There is a youthful, almost adolescent glow about "
            "you that lasts well into later life."
        ),
    },
    "Bharani": {
        "deity": "Yama (lord of dharma and death)", "symbol": "Yoni (the womb)",
        "lord": "Venus", "gana": "Manushya (human)", "yoni": "Elephant (male)",
        "narrative": (
            "You are an intense soul who carries the gravitas of Yama. Capable of "
            "great endurance, sensual depth and quiet judgement, you bear burdens "
            "others would not even attempt. Themes of birth, transformation, "
            "discipline and moral reckoning thread through your life. You can be "
            "stubborn and possessive, but when you commit, you do so with the full "
            "weight of your being."
        ),
    },
    "Krittika": {
        "deity": "Agni (fire)", "symbol": "Razor / flame",
        "lord": "Sun", "gana": "Rakshasa (fierce)", "yoni": "Sheep (female)",
        "narrative": (
            "Sharp, brilliant, and burning, you cut through illusion like Agni's "
            "flame. You have a critical, perfectionist intelligence and can be "
            "fiercely protective of what you love. Leadership comes naturally, "
            "though you must guard against a cutting tongue. Once you find your "
            "true cause, you become a purifying force in the lives of others."
        ),
    },
    "Rohini": {
        "deity": "Brahma / Prajapati (the creator)", "symbol": "Chariot, ox-cart",
        "lord": "Moon", "gana": "Manushya (human)", "yoni": "Serpent (male)",
        "narrative": (
            "Beauty, fertility, and magnetic charm cling to you. Rohini is the "
            "Moon's most beloved nakshatra, and you carry that sweetness — sensuous, "
            "creative, deeply attached to the things and people you love. You build "
            "slowly but lastingly. The shadow is a tendency toward attachment, "
            "jealousy, or material indulgence; the gift is the ability to make life "
            "itself flower around you."
        ),
    },
    "Mrigashira": {
        "deity": "Soma (the moon-god of nectar)", "symbol": "Deer's head",
        "lord": "Mars", "gana": "Deva (divine)", "yoni": "Serpent (female)",
        "narrative": (
            "A gentle seeker. Like a deer scenting the wind, you are forever "
            "searching — for knowledge, for the perfect partner, for a deeper truth. "
            "You are curious, communicative, and fond of travel, with a soft, "
            "questioning intelligence. The risk is restlessness or never being "
            "satisfied; the gift is a lifelong freshness of mind."
        ),
    },
    "Ardra": {
        "deity": "Rudra (the storm-god)", "symbol": "Teardrop, diamond",
        "lord": "Rahu", "gana": "Manushya (human)", "yoni": "Dog (female)",
        "narrative": (
            "You are the storm that clears the sky. Emotional, intelligent, "
            "and capable of profound transformation, you destroy old structures "
            "to make room for the new. There can be tears in this nakshatra — "
            "loss, grief, deep psychological churn — but also a brilliant, "
            "research-oriented mind that sees what others miss. You are not "
            "shallow, and you are not afraid of darkness."
        ),
    },
    "Punarvasu": {
        "deity": "Aditi (the boundless mother)", "symbol": "Bow and quiver",
        "lord": "Jupiter", "gana": "Deva (divine)", "yoni": "Cat (female)",
        "narrative": (
            "Renewal, return, and benevolence. Punarvasu blesses you with the "
            "ability to bounce back from any setback — relationships, finances, "
            "health. You are philosophical, kind, slightly old-fashioned in your "
            "values, and a natural teacher. Home and mother are central themes. "
            "Where others give up, you start again."
        ),
    },
    "Pushya": {
        "deity": "Brihaspati (the divine guru)", "symbol": "Cow's udder, lotus",
        "lord": "Saturn", "gana": "Deva (divine)", "yoni": "Goat (male)",
        "narrative": (
            "The most auspicious nakshatra of all. Pushya nourishes everything "
            "it touches. You are stable, dutiful, protective of family and tradition, "
            "and quietly spiritual. A natural caretaker, advisor, or institutional "
            "leader. You may seem reserved or conservative, but underneath there is "
            "tremendous depth and a wish to feed the world."
        ),
    },
    "Ashlesha": {
        "deity": "The Nagas (serpent deities)", "symbol": "Coiled serpent",
        "lord": "Mercury", "gana": "Rakshasa (fierce)", "yoni": "Cat (male)",
        "narrative": (
            "Penetrating, hypnotic, and deeply intuitive. Ashlesha gives the "
            "serpent's gift: piercing perception, the ability to influence and "
            "persuade, and access to occult or hidden currents. You are a strategist, "
            "a counsellor, sometimes a manipulator. The shadow is jealousy, "
            "self-protective coiling, or addictive tendencies; the gift, when "
            "purified, is profound healing power and kundalini awakening."
        ),
    },
    "Magha": {
        "deity": "The Pitris (ancestors)", "symbol": "Royal throne",
        "lord": "Ketu", "gana": "Rakshasa (fierce)", "yoni": "Rat (male)",
        "narrative": (
            "You carry royal blood — literally or symbolically. Magha brings a "
            "regal bearing, a strong sense of lineage, and a deep tie to ancestors "
            "and tradition. You expect respect, and you generally earn it. "
            "Leadership, ceremony, and legacy matter to you. The challenge is pride "
            "or living too much from inherited identity; the blessing is the "
            "ability to honour and uplift those who came before."
        ),
    },
    "Purva Phalguni": {
        "deity": "Bhaga (god of marital bliss)", "symbol": "Front legs of a bed, hammock",
        "lord": "Venus", "gana": "Manushya (human)", "yoni": "Rat (female)",
        "narrative": (
            "Pleasure, romance, creativity. You are charming, generous, and fond "
            "of comfort, beauty, and the good things in life. There is a flair for "
            "the arts, performance, and partnership. Underneath the playfulness is "
            "a real warmth and loyalty. The shadow is laziness or vanity; the "
            "gift is bringing joy and ease to wherever you live."
        ),
    },
    "Uttara Phalguni": {
        "deity": "Aryaman (god of contracts and patronage)", "symbol": "Back legs of a bed",
        "lord": "Sun", "gana": "Manushya (human)", "yoni": "Cow (male)",
        "narrative": (
            "Steady, generous, and dependable. You are the patron — the one who "
            "honours agreements, supports others, and builds enduring partnerships. "
            "Marriage, public service, and acts of kindness mark your path. You "
            "have a noble streak and dislike vulgarity. The shadow is rigidity or "
            "pride in your own goodness; the gift is being a true friend."
        ),
    },
    "Hasta": {
        "deity": "Savitr (a form of the Sun)", "symbol": "The hand, an open palm",
        "lord": "Moon", "gana": "Deva (divine)", "yoni": "Buffalo (female)",
        "narrative": (
            "Skilled hands, sharp wit, and a touch of cleverness. Hasta natives "
            "make things happen — through craft, healing, calculation, or sheer "
            "deftness. You are humorous, resourceful, and able to grasp what you "
            "want. The shadow is trickery or restlessness; the gift is mastery of "
            "the practical world and the power to bless or heal through touch."
        ),
    },
    "Chitra": {
        "deity": "Tvashtar (the celestial architect / Vishvakarma)", "symbol": "A bright jewel",
        "lord": "Mars", "gana": "Rakshasa (fierce)", "yoni": "Tiger (female)",
        "narrative": (
            "You are the jewel — beautiful, well-formed, attention-attracting. "
            "Chitra natives are designers and architects, in art or in life: they "
            "build things of striking beauty. There is glamour, charisma and a "
            "sometimes-unconventional sexual appeal. The shadow is illusion, "
            "vanity, or surface-living; the gift is the ability to craft something "
            "lasting and luminous."
        ),
    },
    "Swati": {
        "deity": "Vayu (the wind-god)", "symbol": "Young shoot blowing in the wind, coral",
        "lord": "Rahu", "gana": "Deva (divine)", "yoni": "Buffalo (male)",
        "narrative": (
            "Independent, balanced, and freedom-loving. You bend without breaking. "
            "Diplomatic and skilled in trade, negotiation and travel, you can move "
            "through any environment. The shadow is being unrooted or unable to "
            "commit; the gift is the wind's adaptability — you reach places others "
            "cannot, and you carry seeds of new ideas wherever you go."
        ),
    },
    "Vishakha": {
        "deity": "Indra and Agni (the warrior and the flame)", "symbol": "Triumphal arch, potter's wheel",
        "lord": "Jupiter", "gana": "Rakshasa (fierce)", "yoni": "Tiger (male)",
        "narrative": (
            "Burning ambition. Vishakha is the nakshatra of the goal-seeker — "
            "you focus with laser intensity on what you want and you do not stop "
            "until it is yours. There is great success potential, especially "
            "later in life. The shadow is impatience, jealousy, or scorching "
            "those around you in the climb; the gift is breakthrough achievement "
            "and the ability to inspire others to aim higher."
        ),
    },
    "Anuradha": {
        "deity": "Mitra (god of friendship)", "symbol": "Lotus flower, staff",
        "lord": "Saturn", "gana": "Deva (divine)", "yoni": "Deer (female)",
        "narrative": (
            "Devotion, friendship, and quiet success through cooperation. "
            "Anuradha natives are loyal, organised, and capable of leading groups "
            "without dominating them. There is a strong devotional or spiritual "
            "streak. You travel, you build alliances, you keep your word. The "
            "shadow is melancholy or over-attachment; the gift is being someone "
            "others gladly follow."
        ),
    },
    "Jyeshtha": {
        "deity": "Indra (king of the gods)", "symbol": "Earring, umbrella",
        "lord": "Mercury", "gana": "Rakshasa (fierce)", "yoni": "Deer (male)",
        "narrative": (
            "The eldest. Jyeshtha gives seniority, responsibility, and a slightly "
            "world-weary wisdom. You are protective of those weaker than you, "
            "secretive about your own pain, and capable of great occult or "
            "investigative depth. The shadow is loneliness, jealousy, or feeling "
            "unappreciated; the gift is being a true elder — the one others turn "
            "to when things get serious."
        ),
    },
    "Mula": {
        "deity": "Nirriti (goddess of dissolution)", "symbol": "Bunch of tied roots",
        "lord": "Ketu", "gana": "Rakshasa (fierce)", "yoni": "Dog (male)",
        "narrative": (
            "You are a digger of roots. Mula natives uproot illusion to find the "
            "core truth — in philosophy, research, healing, or their own lives. "
            "There can be early upheavals or losses that force a deeper search. "
            "The shadow is destructiveness or restlessness; the gift is the ability "
            "to reach the source — of disease, of meaning, of the divine itself."
        ),
    },
    "Purva Ashadha": {
        "deity": "Apas (the cosmic waters)", "symbol": "Hand-held fan, winnowing basket",
        "lord": "Venus", "gana": "Manushya (human)", "yoni": "Monkey (male)",
        "narrative": (
            "The 'invincible one.' You are persuasive, inspiring, and capable of "
            "rallying others to your vision. There is a love of debate, philosophy, "
            "and travel — especially over water. You purify situations by your "
            "presence. The shadow is stubborn pride or arrogance; the gift is "
            "the ability to revive hope wherever it has been lost."
        ),
    },
    "Uttara Ashadha": {
        "deity": "The Vishvadevas (the universal gods)", "symbol": "Elephant's tusk, planks of a bed",
        "lord": "Sun", "gana": "Manushya (human)", "yoni": "Mongoose (no pair)",
        "narrative": (
            "The 'final victory.' Uttara Ashadha grants late-blooming, lasting "
            "achievement based on integrity. You are a slow but unstoppable builder: "
            "what you make endures. There is leadership, dignity, and a sense of "
            "universal responsibility. The shadow is loneliness or workaholism; "
            "the gift is becoming one whose name outlives them."
        ),
    },
    "Shravana": {
        "deity": "Vishnu (the preserver)", "symbol": "Ear, three footprints",
        "lord": "Moon", "gana": "Deva (divine)", "yoni": "Monkey (female)",
        "narrative": (
            "The listener. Shravana grants exceptional ability to hear — knowledge, "
            "music, the suffering of others, the inner voice. You are a learner, "
            "teacher, traveller, and connector of people. Reputation matters to you, "
            "and you build it through wisdom. The shadow is gossip or over-thinking; "
            "the gift is becoming a transmitter of true knowledge."
        ),
    },
    "Dhanishta": {
        "deity": "The Eight Vasus", "symbol": "Drum, flute",
        "lord": "Mars", "gana": "Rakshasa (fierce)", "yoni": "Lion (female)",
        "narrative": (
            "Wealth, rhythm, and group success. Dhanishta natives are musical, "
            "ambitious, and good at organising people around a beat. You attract "
            "material abundance and enjoy the finer things, but there is also a "
            "real generosity. The shadow is loneliness in marriage or emotional "
            "coldness; the gift is being the drum that others dance to."
        ),
    },
    "Shatabhisha": {
        "deity": "Varuna (god of cosmic waters and oaths)", "symbol": "Empty circle, 100 healers",
        "lord": "Rahu", "gana": "Rakshasa (fierce)", "yoni": "Horse (female)",
        "narrative": (
            "The 'hundred healers.' You are a researcher, mystic, or healer drawn "
            "to what is hidden — astrology, medicine, technology, the occult. "
            "Independent and a little secretive, you protect your inner space "
            "fiercely. The shadow is isolation or stubborn unconventionality; the "
            "gift is the ability to heal the seemingly incurable."
        ),
    },
    "Purva Bhadrapada": {
        "deity": "Aja Ekapada (the one-footed serpent)", "symbol": "Front legs of a funeral cot, two-faced man",
        "lord": "Jupiter", "gana": "Manushya (human)", "yoni": "Lion (male)",
        "narrative": (
            "Intense, transformative, and slightly otherworldly. Purva Bhadrapada "
            "natives walk between worlds — they have two faces: outer warrior, "
            "inner mystic. You are passionate, philosophical, and capable of cutting "
            "through illusion. There can be a fearful or extreme streak. The gift "
            "is the ability to undergo and survive what would break others."
        ),
    },
    "Uttara Bhadrapada": {
        "deity": "Ahirbudhnya (the serpent of the deep)", "symbol": "Back legs of a funeral cot, twins",
        "lord": "Saturn", "gana": "Manushya (human)", "yoni": "Cow (female)",
        "narrative": (
            "Deep, calm, and wise — the still serpent at the bottom of the ocean. "
            "Uttara Bhadrapada natives are spiritually mature, often solitary, and "
            "capable of enormous patience. You are kind to the underdog and "
            "naturally renunciant. The shadow is melancholy or withdrawal; the "
            "gift is being a quiet centre of wisdom that others can rely on."
        ),
    },
    "Revati": {
        "deity": "Pushan (the nourisher and shepherd)", "symbol": "A fish, a drum",
        "lord": "Mercury", "gana": "Deva (divine)", "yoni": "Elephant (female)",
        "narrative": (
            "The shepherd of souls. Revati natives are kind, imaginative, "
            "spiritually inclined, and protective of children, animals, and the "
            "vulnerable. You are a natural finisher — the last nakshatra, the "
            "final completion. There is artistic talent and a dreamy, otherworldly "
            "quality. The shadow is over-sensitivity or escapism; the gift is "
            "guiding others safely home."
        ),
    },
}


# ===========================================================================
# 2.  RICH LAGNA (ASCENDANT) DESCRIPTIONS
# ===========================================================================

LAGNA_DEEP = {
    "Aries": {
        "body": "Lean, athletic, with a high colour in the face and often a scar or mark on the head. Walks quickly, head slightly forward.",
        "mind": "Direct, courageous, impatient with subtlety. You think in action verbs.",
        "life_path": "Your life is a series of fresh starts. You are happiest when pioneering — leading a project, starting a business, blazing a trail. Authority comes early but so do conflicts; learning to channel Mars constructively is the central work of your life.",
        "strengths": "Initiative, courage, leadership, honesty, raw vitality.",
        "shadows": "Impulsiveness, anger, burn-out, picking fights you didn't need to pick.",
        "lord": "Mars",
    },
    "Taurus": {
        "body": "Solid, well-proportioned, with a beautiful or prominent neck and throat. Often has a melodious voice and steady gaze.",
        "mind": "Patient, sensual, slow to anger but immovable once roused. You think in textures and sensations.",
        "life_path": "Your life is about accumulating real, lasting value — wealth, beauty, relationships, knowledge. You are not in a hurry. Comfort, family, and the arts matter deeply. The work is to avoid stagnation: keep moving toward refinement, not just possession.",
        "strengths": "Reliability, artistic taste, financial sense, loyalty, quiet strength.",
        "shadows": "Stubbornness, possessiveness, indulgence, resistance to change.",
        "lord": "Venus",
    },
    "Gemini": {
        "body": "Tall, slim, with expressive hands and a youthful look that lasts. Quick, darting eyes.",
        "mind": "Curious, witty, multi-tracked. You can hold two opposing ideas at once and enjoy the tension.",
        "life_path": "Your life is a study in communication — writing, teaching, trading, networking. You are meant to translate between worlds. The challenge is depth: with so many interests, you must consciously choose what to commit to so that your gifts crystallise rather than scatter.",
        "strengths": "Intelligence, adaptability, charm, learning ability, humour.",
        "shadows": "Restlessness, superficiality, nervous tension, double-talk.",
        "lord": "Mercury",
    },
    "Cancer": {
        "body": "Soft, rounded features, often with a moon-like face. The body holds water — weight comes and goes with mood.",
        "mind": "Emotional, intuitive, deeply memory-based. You feel before you think, and you remember everything.",
        "life_path": "Home, mother, lineage, and emotional security are the great themes of your life. You are a natural caretaker. Your moods are your weather — learn to ride them rather than fight them. Real estate, food, and family businesses suit you. Your spiritual work is detachment without losing tenderness.",
        "strengths": "Empathy, intuition, devotion to family, imagination, nurturing power.",
        "shadows": "Moodiness, clinging, defensiveness, dwelling on the past.",
        "lord": "Moon",
    },
    "Leo": {
        "body": "Upright, dignified bearing, broad shoulders, often a thick mane of hair. The eyes carry warmth and command.",
        "mind": "Generous, dramatic, principled. You think in terms of honour and dignity.",
        "life_path": "You are here to lead, create, and shine. Leo Lagna gives a kingly soul that needs a kingdom — a stage, a company, a family, a cause. Recognition is not optional for you; it is dharmic. The work is to lead with humility, so that your radiance lifts others rather than blinding them.",
        "strengths": "Magnanimity, leadership, integrity, creativity, warmth.",
        "shadows": "Pride, need for flattery, dramatic over-reaction, autocracy.",
        "lord": "Sun",
    },
    "Virgo": {
        "body": "Slim, neat, often with a youthful or scholarly look. Sensitive digestion. Eyes intelligent and observant.",
        "mind": "Analytical, discriminating, quietly perfectionist. You see the seams in everything.",
        "life_path": "Your life is about refinement and service. You are gifted at seeing flaws and fixing them — in systems, bodies, ideas, art. Health, healing, accounting, editing, and skilled craft are your fields. The challenge is self-criticism; you must learn to apply your scalpel with kindness, especially to yourself.",
        "strengths": "Intelligence, precision, helpfulness, modesty, communication.",
        "shadows": "Worry, criticism, perfectionism, hypochondria.",
        "lord": "Mercury",
    },
    "Libra": {
        "body": "Pleasing features, well-proportioned, often strikingly attractive. Graceful walk.",
        "mind": "Diplomatic, fair-minded, aesthetic. You think in terms of relationship and balance.",
        "life_path": "Partnership is your dharma — in marriage, in business, in art. You are here to harmonise opposites and create beauty out of negotiation. Law, design, counselling, and trade suit you. The challenge is decisiveness: you can see all sides so well that you stall. Choose, even imperfectly.",
        "strengths": "Charm, fairness, artistic sense, diplomacy, social grace.",
        "shadows": "Indecision, people-pleasing, hidden resentment, vanity.",
        "lord": "Venus",
    },
    "Scorpio": {
        "body": "Compact, powerful, with intense, penetrating eyes. Often a notable mark or birthmark.",
        "mind": "Intense, secretive, transformative. You see straight through the surface to the motive beneath.",
        "life_path": "Your life is a series of deaths and rebirths. Every decade brings a transformation that strips you of an old identity. You are drawn to mystery — the occult, psychology, surgery, research, finance. The work is to use your power of penetration for healing rather than control, and to forgive what you cannot forget.",
        "strengths": "Depth, loyalty, courage, occult insight, magnetism.",
        "shadows": "Jealousy, vengefulness, obsession, secretiveness.",
        "lord": "Mars",
    },
    "Sagittarius": {
        "body": "Tall, sometimes lanky, with an open expression and a noble forehead. Long limbs.",
        "mind": "Philosophical, optimistic, big-picture. You think in principles and stories.",
        "life_path": "You are a teacher and a traveller, in the literal or inner sense. Higher education, law, religion, publishing, and long journeys are your terrain. You are here to live by — and articulate — a personal dharma. The challenge is to keep your principles flexible enough to remain compassionate, and your vision grounded enough to be useful.",
        "strengths": "Wisdom, optimism, generosity, ethics, vision.",
        "shadows": "Self-righteousness, tactlessness, over-promising, restlessness.",
        "lord": "Jupiter",
    },
    "Capricorn": {
        "body": "Slim, often tall, with strong bone structure. Looks young when young, ages slowly into great dignity.",
        "mind": "Pragmatic, ambitious, structured. You think in long timelines and concrete results.",
        "life_path": "Your life is a long climb. Success comes later than for others, but it is real and permanent. You are here to build — institutions, careers, structures that outlast you. Saturn, your lord, asks for patience, discipline, and a willingness to fail forward. Your second half is far better than your first.",
        "strengths": "Discipline, endurance, responsibility, strategic vision, integrity.",
        "shadows": "Pessimism, coldness, workaholism, fear of joy.",
        "lord": "Saturn",
    },
    "Aquarius": {
        "body": "Tall or angular, with an unusual or distinctive look. Eyes often have a far-away quality.",
        "mind": "Independent, humanitarian, eccentric. You think in systems, networks, and futures.",
        "life_path": "You are a reformer. Your life is about serving the collective — through groups, technology, science, social causes. You are not built for conventional success; the herd is not your tribe. You will find your people, but they will be unusual. The work is to balance detachment with warmth, vision with action.",
        "strengths": "Originality, humanitarianism, independence, intelligence, loyalty to ideals.",
        "shadows": "Aloofness, stubbornness, rebellion for its own sake, emotional avoidance.",
        "lord": "Saturn",
    },
    "Pisces": {
        "body": "Soft, fluid features, often with luminous or dreamy eyes. Sensitive feet.",
        "mind": "Imaginative, compassionate, intuitive to the point of psychic. You think in images and feelings.",
        "life_path": "You are here to dissolve boundaries — between self and other, this world and the next. Art, healing, devotion, and service to the suffering are your callings. The danger is escapism: substances, fantasy, martyrdom. The work is to ground your vast inner life in a discipline — meditation, music, medicine, anything that channels the river without damming it.",
        "strengths": "Compassion, imagination, intuition, spirituality, artistic gift.",
        "shadows": "Escapism, victim-mentality, confusion, over-giving.",
        "lord": "Jupiter",
    },
}


# ===========================================================================
# 3.  HOUSE-BY-HOUSE LIFE THEMES
# ===========================================================================

HOUSE_DEEP = {
    1:  ("Self & body", "personality, vitality, appearance, the lens through which you meet the world"),
    2:  ("Wealth & speech", "savings, family of origin, food, voice, accumulated values"),
    3:  ("Courage & siblings", "younger siblings, short journeys, communication, hands-on skills, daring"),
    4:  ("Home & heart", "mother, home, vehicles, emotional foundation, formal education, real estate"),
    5:  ("Creativity & children", "intelligence, romance, children, mantra, speculation, past-life merit"),
    6:  ("Service & struggle", "enemies, debts, illness, daily work, conflicts won through effort"),
    7:  ("Partnership", "marriage, business partners, the public, open enemies, foreign travel"),
    8:  ("Transformation", "longevity, inheritance, occult, hidden things, sudden change, sexuality"),
    9:  ("Dharma & fortune", "father, guru, higher learning, long journeys, luck, philosophy, religion"),
    10: ("Career & action", "profession, status, public reputation, karma in the world"),
    11: ("Gains & networks", "income, elder siblings, friends, ambitions fulfilled, large groups"),
    12: ("Loss & liberation", "expenditure, foreign lands, isolation, the bed, monasteries, moksha"),
}


# ===========================================================================
# 4.  PLANET-IN-HOUSE NARRATIVE LIBRARY (D1)
# ===========================================================================
# Indexed by (planet, house). We keep the prose tight but evocative.

PLANET_HOUSE_NARRATIVE = {
    "Sun": {
        1: "A radiant, commanding personality. You carry authority in your body and presence. Father may have been a strong (or strongly absent) influence.",
        2: "Authority over wealth and family; can also indicate harsh or proud speech. Government or father-related income.",
        3: "Courageous, self-made, with strong willpower and capable of independent achievement. Can be hard on younger siblings.",
        4: "Pride and authority around home; may indicate difficulty with the mother's health or emotional warmth, but a strong public reputation.",
        5: "Creative, dignified intelligence. Recognition through children, teaching, or speculation. Can indicate few children or a delay.",
        6: "Excellent placement — destroys enemies, gives victory in litigation and over disease. Strong service ethic.",
        7: "Authority issues in marriage or partnership. Spouse may be dominant or in a position of power. Late or arranged marriage common.",
        8: "Challenges in early life around father or vitality, but deep transformation. Interest in the occult, research, or inheritance struggles.",
        9: "Fortunate. Strong dharma, good father, success in higher learning and through righteous action. Natural teacher or judge.",
        10: "Outstanding career placement. Authority, public recognition, government or executive success. Sun in dig-bala (directional strength) here.",
        11: "Steady gains through one's own effort and authority. Powerful friends in high places.",
        12: "Father-related loss or distance. Spiritual leanings, foreign residence, or work behind the scenes. Ego dissolves through service.",
    },
    "Moon": {
        1: "Soft, emotional, magnetic personality. Imagination is strong; moods are visible. The mother shapes your worldview.",
        2: "Sweet, persuasive speech; wealth flows in waves; strong family attachments and good food sense.",
        3: "Emotional courage, fondness for younger siblings, talent in communication, music, or short journeys.",
        4: "The Moon's own house — exceptional emotional well-being, strong mother-bond, beautiful home, public popularity.",
        5: "Creative imagination, romantic by nature, deep love for children. Excellent for mantra and meditation.",
        6: "Emotional sensitivity to conflict; can give worry or stomach issues. Healing or service work suits you.",
        7: "Beautiful, emotional, popular spouse. Public popularity is strong; partnerships are central to life.",
        8: "Emotional intensity around hidden matters; psychic sensitivity; can indicate emotional crises that lead to deep growth.",
        9: "Devotional nature, fortunate mother, love of pilgrimage, gentle dharma. A receptive and lucky mind.",
        10: "Public, popular career; the Moon in the 10th gives changeability but also visibility — politics, arts, hospitality, public service.",
        11: "Many friends, easy gains, emotional fulfilment through groups. Income flows steadily.",
        12: "Spiritual, imaginative, dreamy. Foreign residence common. Sleep, meditation, and the inner life are very rich.",
    },
    "Mars": {
        1: "Warrior physique and temperament. Strong, courageous, sometimes scarred. Be careful with anger and accidents (Mangal Dosha — see notes).",
        2: "Sharp speech, family conflict possible. Wealth through effort and possibly through engineering, military, or property.",
        3: "Excellent placement — fearless, energetic, very successful through one's own initiative. Strong, supportive younger siblings.",
        4: "Conflicts at home, restless about property; gives engineering ability and ownership of land or vehicles, but emotional turbulence.",
        5: "Sharp, strategic intelligence; passionate romances; intense relationship with children. Can give few or troubled children.",
        6: "Powerful — defeats enemies, wins court cases, conquers disease through sheer will. Athletic.",
        7: "Mangal Dosha placement: gives a passionate but combative marriage; partner is strong-willed. Marriage to another Manglik mitigates it.",
        8: "Risk of accidents or surgery; deep interest in occult or research; can give sudden inheritance or a transformative health event.",
        9: "Energetic dharma, possible conflict with father or guru; success in martial, athletic, or pioneering paths.",
        10: "Strong career placement — engineer, surgeon, soldier, executive, athlete. Action-oriented success.",
        11: "Strong gains through bold action; powerful, sometimes combative friends; younger siblings prosper.",
        12: "Mangal Dosha placement: hidden anger, secret enemies, expenditure on property or surgery; can indicate a foreign martial career.",
    },
    "Mercury": {
        1: "Youthful, intelligent, witty personality with a gift for words. You stay youthful-looking.",
        2: "Beautiful, persuasive speech; wealth through communication, writing, accounting, or trade.",
        3: "Skilled hands, talented in writing or media, courageous in communication, supportive siblings.",
        4: "Educated, well-read, intellectual mother or strong influence of education at home. Property dealings.",
        5: "Brilliant, analytical mind; success through writing, teaching, or speculation; clever children.",
        6: "Sharp tongue in arguments; success in service, accounting, medicine; can indicate skin or nerve sensitivity.",
        7: "Intelligent, communicative spouse, often younger or more youthful; partnership in business or media.",
        8: "Investigative, research-oriented mind; can study occult or hidden subjects; sudden inheritance through writing or contracts.",
        9: "Scholarly dharma, philosophical mind, intelligent father or guru, success in publishing or higher learning.",
        10: "Excellent for career in writing, media, business, accounting, IT, teaching. Versatile professional.",
        11: "Income through communication, networks, intelligent friends, multiple income streams.",
        12: "Spiritual study, foreign writing, work behind the scenes; can indicate study of mantras or scriptures.",
    },
    "Jupiter": {
        1: "Very fortunate — wise, optimistic, well-respected, with good health and a natural moral compass. The classical 'guru in the body.'",
        2: "Wealth, sweet truthful speech, scholarly family, food and resources flow in. One of the best placements for finance.",
        3: "Wise, ethical courage; supportive younger siblings; success in writing or teaching short courses.",
        4: "Beautiful, blessed home; devoted mother; large property; deep happiness and good vehicles. Excellent for emotional life.",
        5: "Outstanding — wise, devotional intelligence, bright children, success in mantra and teaching. Past-life merit ripens.",
        6: "Excellent for defeating enemies through wisdom and ethics; healing professions; steady service.",
        7: "Wise, learned, often older or paternal spouse; auspicious marriage; success in counselling or law as a partnership.",
        8: "Long life, ease in passing through transformations, possible inheritance, interest in scripture and the after-life.",
        9: "The most fortunate placement of all — devoted, dharmic, lucky father, great success in higher learning, religion, and travel.",
        10: "Outstanding — Jupiter in dig-bala here. Career as teacher, judge, advisor, finance professional. Public respect.",
        11: "Large gains, wealthy and influential friends, fulfilment of ambitions. One of the best placements for income.",
        12: "Spiritual liberation, generosity, charitable expenditure, success in foreign lands, deep meditation. Moksha placement.",
    },
    "Venus": {
        1: "Beautiful, charming, magnetic personality; refined tastes; love of comfort, art, and pleasure.",
        2: "Sweet speech, wealthy family, beautiful possessions, success through art, beauty, or finance. Good food and luxury.",
        3: "Artistic skill, charming communication, talented siblings; success in writing, music, or design.",
        4: "Beautiful home, devoted mother, vehicles, emotional warmth, real-estate gains, love of comfort.",
        5: "Romantic, creative, devoted to children; love of arts, music, and entertainment; possible love marriage.",
        6: "Service in beauty, fashion, or hospitality; can indicate love affairs with co-workers or service-related partners.",
        7: "Beautiful, devoted spouse; love marriage common; great success in any partnership business; harmonious home life.",
        8: "Sensual, intense; possible inheritance through spouse; interest in occult or mystical arts; strong sexuality.",
        9: "Devotional, refined dharma; love of beauty and pilgrimage; fortunate father; success through art-related travel.",
        10: "Career in arts, fashion, beauty, hospitality, design, entertainment. Pleasant, popular professional life.",
        11: "Gains through arts, women, luxury goods; fulfilment of romantic and creative desires; pleasant friends.",
        12: "Venus in dig-bala here — luxurious bed, refined sexuality, foreign lovers, spiritual love, secret pleasures.",
    },
    "Saturn": {
        1: "Serious, mature beyond your years, slow but steady. Body may be lean or marked; you carry responsibility from a young age.",
        2: "Difficulty in early family or speech; later wealth through hard work; restraint with food. Speech may be slow or cautious.",
        3: "Excellent — slow but strong courage, steady younger siblings, success through long-term effort in writing or trade.",
        4: "Distant from mother or home in early life; later acquires property; emotionally reserved but deep.",
        5: "Delayed children, serious or burdened intelligence; later success in research, teaching disciplined subjects.",
        6: "Outstanding — slow, sure victory over enemies, debts, and disease. Excellent for service careers and longevity.",
        7: "Late marriage common; spouse may be older, mature, or from a different background; partnership lasts but requires patience.",
        8: "Long life, slow chronic illnesses, deep occult capacity, inheritance after long delays. Strong placement for longevity.",
        9: "Serious dharma; possibly difficult father; later success through traditional or disciplined paths; pilgrimage in old age.",
        10: "Saturn in dig-bala — outstanding for slow, lasting career success. Government, judiciary, mining, real estate, large institutions. Late but durable rise.",
        11: "Slow but enormous gains over time; older or established friends; ambitions fulfilled in maturity.",
        12: "Renunciation, foreign residence, prison or hospital work, monastic tendencies, moksha through discipline.",
    },
    "Rahu": {
        1: "Unusual, magnetic personality; outsider energy; can give a striking or unconventional appearance. Foreign influences shape identity.",
        2: "Sudden wealth or losses; speech can be unusual or controversial; family of mixed background.",
        3: "Bold, ambitious courage; success in unconventional fields; powerful younger siblings or none.",
        4: "Restless about home; foreign residence; mother may be unusual or distant; sudden property gains.",
        5: "Unconventional intelligence, possible delay or unusual circumstances around children, speculation gains and losses.",
        6: "Excellent — defeats enemies through unusual means; success in research, technology, foreign service.",
        7: "Foreign or unconventional spouse; intense, sometimes turbulent partnerships; sudden marriage or separation.",
        8: "Deep occult ability; sudden transformations, surgeries, or inheritance; psychic sensitivity.",
        9: "Unconventional dharma, foreign guru, unusual religious path; tension with father possible.",
        10: "Sudden rise in career, often through foreign, technological, or unconventional means; political ambition.",
        11: "Excellent — large, sudden gains; powerful or foreign friends; ambitions fulfilled through unusual networks.",
        12: "Foreign residence very likely; spiritual seeking through unusual paths; secret enemies; psychic dreams.",
    },
    "Ketu": {
        1: "Detached, mystical personality; can feel different or invisible; past-life spiritual residue is strong.",
        2: "Detachment from family wealth; few words but penetrating speech; sudden financial shifts.",
        3: "Spiritual courage; can lose touch with younger siblings; talent in research or mystical writing.",
        4: "Detachment from home or mother; spiritual home life; possible foreign residence.",
        5: "Mystical intelligence, mantra siddhi, possible delay or loss around children, deep past-life learning.",
        6: "Excellent — destroys enemies and disease through spiritual or unseen means; healing ability.",
        7: "Detachment in marriage; spouse may be spiritual, distant, or absent; relationships test renunciation.",
        8: "Deep occult and psychic ability; near-death or transformative experiences; great longevity researcher.",
        9: "Profound dharma, possibly without organised religion; detached father; mystical pilgrimage.",
        10: "Career as healer, researcher, mystic, astrologer; can give sudden career shifts or renunciation.",
        11: "Sudden gains and losses; spiritual friends; ambitions fulfilled then released.",
        12: "Outstanding for moksha — natural renunciate, deep meditation, foreign spiritual life. Liberation placement.",
    },
}


# ===========================================================================
# 5.  D9 NAVAMSA NARRATIVE: marriage, dharma, planetary essence
# ===========================================================================
# In Navamsa, the 7th house = spouse. We describe the spouse based on the
# 7th lord of D1's Navamsa sign + planets in the D9 7th house.

NAVAMSA_LAGNA_NARRATIVE = {
    "Aries":       "an inner warrior — a soul that learns through courage, action, and direct truth-telling. Your dharma involves initiative.",
    "Taurus":      "an inner builder — your soul learns through patience, beauty, and the steady creation of value. Your dharma is to nourish.",
    "Gemini":      "an inner messenger — your soul learns through curiosity, exchange, and the bridging of opposites. Your dharma is communication.",
    "Cancer":      "an inner mother — your soul learns through tenderness, memory, and the protection of what is fragile. Your dharma is care.",
    "Leo":         "an inner king — your soul learns through generosity, dignity, and creative leadership. Your dharma is to shine without ego.",
    "Virgo":       "an inner servant — your soul learns through refinement, service, and the perfection of detail. Your dharma is purification.",
    "Libra":       "an inner diplomat — your soul learns through partnership, fairness, and the creation of harmony. Your dharma is balance.",
    "Scorpio":     "an inner alchemist — your soul learns through depth, transformation, and the courage to face the dark. Your dharma is truth.",
    "Sagittarius": "an inner sage — your soul learns through wisdom, faith, and the search for meaning. Your dharma is teaching.",
    "Capricorn":   "an inner ascetic — your soul learns through discipline, responsibility, and slow mastery. Your dharma is endurance.",
    "Aquarius":    "an inner reformer — your soul learns through detachment, vision, and service to the collective. Your dharma is innovation.",
    "Pisces":      "an inner mystic — your soul learns through compassion, surrender, and dissolution of the ego. Your dharma is devotion.",
}

SPOUSE_BY_7TH_SIGN = {
    "Aries":       "energetic, athletic, courageous, sometimes hot-tempered; possibly an athlete, soldier, surgeon, or entrepreneur. Independent and direct.",
    "Taurus":      "beautiful, sensual, stable, melodious-voiced; loves comfort, food, and the arts; financially capable and loyal.",
    "Gemini":      "intelligent, witty, communicative, youthful; often a writer, teacher, trader, or media person. Lively and changeable.",
    "Cancer":      "emotional, nurturing, family-oriented, intuitive; deeply attached to home and possibly to their mother. Caring and moody.",
    "Leo":         "dignified, generous, attractive, with leadership qualities; needs respect, often in a public-facing role.",
    "Virgo":       "intelligent, neat, service-oriented, analytical; possibly in healthcare, accounting, or detail-oriented work. Modest and helpful.",
    "Libra":       "refined, charming, beautiful, partnership-loving; aesthetically inclined; gives a harmonious married life if Venus is well placed.",
    "Scorpio":     "intense, magnetic, secretive, deeply loyal; possibly involved in research, occult, surgery, or finance. A passionate partner.",
    "Sagittarius": "philosophical, optimistic, well-travelled, ethical; often a teacher, advisor, or someone from a different culture or religion.",
    "Capricorn":   "mature, responsible, ambitious, disciplined; often older, established, or from a traditional background. Marriage may be later.",
    "Aquarius":    "unconventional, humanitarian, intellectual, independent; often from a different background or culture; values friendship in marriage.",
    "Pisces":      "compassionate, artistic, spiritual, sensitive; possibly in healing, art, or service; deeply intuitive and devotional.",
}


def _planet(planets: List[Dict], name: str) -> Optional[Dict]:
    return next((p for p in planets if p["name"] == name), None)


def _ordinal(n: int) -> str:
    return {1: "1st", 2: "2nd", 3: "3rd"}.get(n, f"{n}th")


# ===========================================================================
# 6.  D1 NARRATIVE BUILDER
# ===========================================================================

def detailed_d1_analysis(chart: Dict) -> Dict:
    planets = chart["planets"]
    lagna_sign = chart["lagna"]["sign"]
    lagna_data = LAGNA_DEEP[lagna_sign]
    moon = _planet(planets, "Moon")
    sun = _planet(planets, "Sun")
    asc_lord = lagna_data["lord"]
    asc_lord_planet = _planet(planets, asc_lord)

    sections: List[Dict] = []

    # 1. Personality (Lagna)
    sections.append({
        "title": "Personality & Physical Nature (Lagna)",
        "subtitle": f"{lagna_sign} ascendant, ruled by {asc_lord}",
        "paragraphs": [
            f"**Body & bearing.** {lagna_data['body']}",
            f"**Mind.** {lagna_data['mind']}",
            f"**Life path.** {lagna_data['life_path']}",
            f"**Strengths:** {lagna_data['strengths']}",
            f"**Shadows to watch:** {lagna_data['shadows']}",
        ],
    })

    # 2. Lagna lord placement
    if asc_lord_planet:
        h = asc_lord_planet["house"]
        h_name, h_keywords = HOUSE_DEEP[h]
        sections.append({
            "title": f"Direction of Life — {asc_lord} (Ascendant Lord) in House {h}",
            "subtitle": f"{asc_lord} sits in {asc_lord_planet['sign']}, the house of {h_name}",
            "paragraphs": [
                f"Because {asc_lord} carries the essence of your whole personality, "
                f"its placement in the **{_ordinal(h)} house** ({h_keywords}) shows where "
                f"your life-energy is most invested. Much of your effort, identity and "
                f"destiny will play out around these themes.",
                f"In **{asc_lord_planet['sign']}**, {asc_lord} is "
                f"{('strongly placed (' + asc_lord_planet['dignity'] + ')') if asc_lord_planet['dignity'] in ('Exalted','Own sign') else ('weakened (Debilitated) — though classical rules may grant Neecha-Bhanga cancellation') if asc_lord_planet['dignity']=='Debilitated' else 'in neutral dignity'}, "
                f"colouring your self-expression with the qualities of that sign.",
            ],
        })

    # 3. Soul (Sun)
    if sun:
        s_house = sun["house"]
        s_name, _ = HOUSE_DEEP[s_house]
        sun_narr = PLANET_HOUSE_NARRATIVE["Sun"][s_house]
        sections.append({
            "title": "Soul & Father (Sun)",
            "subtitle": f"Sun in {sun['sign']}, House {s_house} ({s_name})",
            "paragraphs": [
                f"The Sun is the *Atmakaraka* in a general sense — the indicator of soul, "
                f"vitality, ego, authority, and the father.",
                sun_narr,
                f"Your father's nature, your relationship to authority, and your own capacity to "
                f"command respect are all shaped by this placement. "
                f"{('The Sun is **' + sun['dignity'] + '** here, granting unusual strength to these matters.') if sun['dignity'] in ('Exalted','Own sign') else ('The Sun is **debilitated** here — there may be early struggles around father, authority, or self-confidence that mature into wisdom.') if sun['dignity']=='Debilitated' else ''}"
            ],
        })

    # 4. Mind (Moon + Nakshatra)
    if moon:
        m_house = moon["house"]
        m_name, _ = HOUSE_DEEP[m_house]
        nak = moon["nakshatra"]
        nak_data = NAKSHATRA_PROFILE.get(nak)
        moon_narr = PLANET_HOUSE_NARRATIVE["Moon"][m_house]
        para = [
            f"In Vedic astrology, the **Moon is the mind** — the *manas*. Its sign is your "
            f"emotional homeland, and its **nakshatra is the deepest description of your "
            f"inner character** that the chart provides.",
            moon_narr,
        ]
        if nak_data:
            para.append(
                f"**Janma Nakshatra — {nak} (pada {moon['nakshatra_pada']}):** "
                f"Deity *{nak_data['deity']}*, symbol *{nak_data['symbol']}*, "
                f"ruled by *{nak_data['lord']}*. {nak_data['narrative']}"
            )
        sections.append({
            "title": "Mind, Emotions & Mother (Moon)",
            "subtitle": f"Moon in {moon['sign']}, House {m_house} ({m_name}) — {nak} nakshatra",
            "paragraphs": para,
        })

    # 5. Other planets — narrative per house
    other_paragraphs = []
    for name in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"):
        p = _planet(planets, name)
        if not p:
            continue
        h = p["house"]
        h_name, _ = HOUSE_DEEP[h]
        narr = PLANET_HOUSE_NARRATIVE[name][h]
        dignity_note = ""
        if p["dignity"] == "Exalted":
            dignity_note = " *(Exalted — extra strength.)*"
        elif p["dignity"] == "Debilitated":
            dignity_note = " *(Debilitated — weakened; check for Neecha-Bhanga cancellation.)*"
        elif p["dignity"] == "Own sign":
            dignity_note = " *(Own sign — comfortably placed.)*"
        retro = " *(Retrograde — the planet's themes turn inward, repeat, or work karmically from the past.)*" if p.get("retrograde") else ""
        other_paragraphs.append(
            f"**{name} in House {h} ({h_name}) — {p['sign']}:** {narr}{dignity_note}{retro}"
        )
    sections.append({
        "title": "The Other Planetary Currents",
        "subtitle": "Mars · Mercury · Jupiter · Venus · Saturn · Rahu · Ketu",
        "paragraphs": other_paragraphs,
    })

    # 6. Yogas
    yoga_paragraphs = []
    jup = _planet(planets, "Jupiter")
    mars = _planet(planets, "Mars")
    if moon and jup:
        diff = (jup["sign_index"] - moon["sign_index"]) % 12
        if diff in (0, 3, 6, 9):
            yoga_paragraphs.append(
                "**Gaja-Kesari Yoga** — Jupiter sits in a Kendra (1st/4th/7th/10th) from the Moon. "
                "This classical yoga is said to give *gaja-kesari* (elephant-lion) qualities: "
                "intelligence, eloquence, fame, generosity, and respect in society. The native is "
                "often loved, and even after death their reputation lingers."
            )
    if moon and mars and moon["sign_index"] == mars["sign_index"]:
        yoga_paragraphs.append(
            "**Chandra-Mangala Yoga** — the Moon and Mars together create one of the classical "
            "yogas of *artha* (wealth-acquiring drive). The native has a powerful instinct for "
            "earning, dealing in commodities, real-estate, or commerce. The shadow is a hot "
            "temper, a tendency to clash with mother or women, and emotional volatility."
        )
    # Budha-Aditya
    mercury = _planet(planets, "Mercury")
    if sun and mercury and sun["sign_index"] == mercury["sign_index"]:
        diff_deg = abs(sun["longitude"] - mercury["longitude"])
        if diff_deg > 14:  # Mercury not combust
            yoga_paragraphs.append(
                "**Budha-Aditya Yoga** — Mercury and Sun together (with Mercury not too close to "
                "be combust) gives a brilliant intellect, eloquence, success in administration, "
                "writing, and analysis. The native is intelligent and well-respected."
            )
    # Kemadruma check
    if moon:
        prev_sign = (moon["sign_index"] - 1) % 12
        next_sign = (moon["sign_index"] + 1) % 12
        same_sign = moon["sign_index"]
        company = [p for p in planets
                   if p["name"] not in ("Moon", "Lagna", "Rahu", "Ketu")
                   and p["sign_index"] in (prev_sign, next_sign, same_sign)
                   and not (p["name"] == "Sun" and p["sign_index"] == same_sign)]
        if not company:
            yoga_paragraphs.append(
                "**Kemadruma Yoga** — the Moon has no planets in adjacent houses (and no planets "
                "with it apart from Sun/nodes). Classical texts associate this with periods of "
                "loneliness, financial ups and downs, or emotional isolation, *but* this yoga is "
                "easily cancelled by aspects from benefics, the Moon being in a Kendra, or other "
                "factors. Have a qualified Jyotishi check for cancellation before taking it at "
                "face value."
            )
    if not yoga_paragraphs:
        yoga_paragraphs.append("No major Parashari yogas detected from the basic ruleset. "
                               "(Many other classical yogas exist — a deeper reading is recommended.)")
    sections.append({
        "title": "Classical Yogas Detected",
        "subtitle": "Combinations praised (or warned about) in Parashara",
        "paragraphs": yoga_paragraphs,
    })

    return {"chart": "D1 — Rasi (Birth Chart)", "sections": sections}


# ===========================================================================
# 7.  D9 NAVAMSA NARRATIVE BUILDER
# ===========================================================================

def detailed_d9_analysis(d9_chart: Dict, d1_planets: List[Dict], gender: str = "unspecified") -> Dict:
    """d9_chart is the entry from compute_all_vargas() with code=='D9'.
    `gender` may be 'female', 'male' or 'unspecified' — customises spouse phrasing."""
    sections: List[Dict] = []
    # spouse_word is used in customised phrasings below
    spouse_word = {
        "female": "husband",
        "male": "wife",
    }.get(gender, "spouse")

    nav_lagna = d9_chart["lagna_sign"]
    sections.append({
        "title": "Inner Self & Dharma (Navamsa Lagna)",
        "subtitle": f"D9 Lagna: {nav_lagna}",
        "paragraphs": [
            "The **Navamsa (D9)** is the most important divisional chart after the Rasi. "
            "Classically it shows three things at once: (1) the **fruit** that the planets "
            "will deliver in maturity — what their D1 promise actually ripens into, "
            "(2) the **inner soul-character** beyond the outer personality, and (3) the "
            "**marriage and dharma** of the native.",
            f"Your Navamsa Lagna is **{nav_lagna}**, which means that beneath the personality "
            f"shown by the D1, you carry {NAVAMSA_LAGNA_NARRATIVE[nav_lagna]}",
            "After roughly the mid-thirties — and especially after marriage — the qualities "
            "of the Navamsa often become more visible than those of the Rasi. The chart "
            "you grow into is your Navamsa.",
        ],
    })

    # Vargottama planets
    vargottama = []
    for d1p in d1_planets:
        if d1p["name"] == "Lagna":
            continue
        d9p = next((x for x in d9_chart["planets"] if x["name"] == d1p["name"]), None)
        if d9p and d9p["sign"] == d1p["sign"]:
            vargottama.append(d1p["name"])

    vp = []
    if vargottama:
        vp.append(
            f"**Vargottama planets:** {', '.join(vargottama)}. A planet that occupies "
            f"the *same sign* in both D1 and D9 is called **Vargottama** ('best of the "
            f"divisions'). Such a planet is exceptionally strong — its promise is doubled "
            f"and its results manifest with great clarity in life. This is a notable strength "
            f"of your chart."
        )
    else:
        vp.append("No planets are Vargottama in this chart. Planetary strengths must be "
                  "judged from other factors (dignity, aspect, ashtakavarga).")
    sections.append({
        "title": "Vargottama — Doubled Strength",
        "subtitle": "Planets that hold the same sign in both D1 and D9",
        "paragraphs": vp,
    })

    # Marriage analysis: D9 7th house
    seventh_house = d9_chart["houses"][6]
    seventh_sign = seventh_house["sign"]
    seventh_planets = [p for p in d9_chart["planets"] if p["house"] == 7]
    spouse_para = [
        f"In the Navamsa, the **7th house describes the {spouse_word}** more reliably than in the D1. "
        f"Your D9 7th house is **{seventh_sign}**, suggesting a {spouse_word} who is "
        f"{SPOUSE_BY_7TH_SIGN[seventh_sign]}",
    ]
    if seventh_planets:
        names = [p["name"] for p in seventh_planets]
        spouse_para.append(
            f"Planets currently in your D9 7th house: **{', '.join(names)}**. "
            f"These planets directly colour the personality and circumstances of your {spouse_word}:"
        )
        for p in seventh_planets:
            traits = {
                "Sun":     "dignified, authoritative, possibly older or in government/leadership; the marriage may carry ego tests.",
                "Moon":    "emotional, caring, popular, with a strong mother-bond; sweet but moody.",
                "Mars":    "energetic, passionate, sometimes combative; possibly an athlete, surgeon, or executive — Mangal Dosha consideration.",
                "Mercury": "intelligent, communicative, youthful; spouse may be involved in writing, business, or media.",
                "Jupiter": "wise, ethical, often older or paternal; deeply auspicious for a happy and respected marriage.",
                "Venus":   "extremely beautiful, refined, devoted; the classic indicator of a love-filled marriage.",
                "Saturn":  "mature, serious, often older or from a different background; marriage is steady but slow to warm.",
                "Rahu":    "unusual, foreign, or unconventional spouse; sudden marriage; possibly inter-cultural.",
                "Ketu":    "spiritual, detached, or distant spouse; the marriage tests renunciation; may face periods of emotional distance.",
            }
            spouse_para.append(f"  • **{p['name']}**: {traits.get(p['name'],'')}")
    else:
        spouse_para.append(
            f"No planets sit in your D9 7th house. Your {spouse_word}'s nature is then read primarily "
            f"from the sign on the 7th and from the lord of the 7th — a more general but still valid reading."
        )
    sections.append({
        "title": f"{spouse_word.capitalize()} & Marriage",
        "subtitle": f"D9 7th house: {seventh_sign}",
        "paragraphs": spouse_para,
    })

    # Quality of marriage based on Venus and 7th lord placement
    venus_d9 = next((p for p in d9_chart["planets"] if p["name"] == "Venus"), None)
    venus_para = []
    if venus_d9:
        # Venus = karaka of wife; for women the corresponding karaka is Jupiter (husband-karaka).
        # We keep the Venus paragraph (it is also the general karaka of marital happiness) and add a Jupiter note for women.
        venus_para.append(
            f"**Venus in your Navamsa** sits in **{venus_d9['sign']}**, House {venus_d9['house']}. "
            f"Venus in the D9 is the general indicator of marital happiness "
            f"{'(and traditionally the karaka of the wife).' if gender == 'male' else '(and traditionally also the karaka of the wife — here used as the general marital-happiness karaka).'} "
            f"{'Its placement here is auspicious — pleasant relationships, a beautiful partner, and harmony at home.' if venus_d9['house'] in (1,2,4,5,7,9,10,11) else 'Its placement here is challenging — relationships may require extra care; classical remedies (worship of Lakshmi, Friday observance, charity to women) are recommended.'}"
        )
    if gender == "female":
        # Add Jupiter as the husband-karaka for female natives
        jup_d9 = next((p for p in d9_chart["planets"] if p["name"] == "Jupiter"), None)
        if jup_d9:
            venus_para.append(
                f"**Jupiter in your Navamsa** — the classical karaka of the **husband** for a female native — sits in "
                f"**{jup_d9['sign']}**, House {jup_d9['house']}. "
                f"{'Its placement here is auspicious — a wise, supportive, dharmic husband and a respected marriage.' if jup_d9['house'] in (1,2,4,5,7,9,10,11) else 'Its placement here is challenging — the husband-significator is under pressure; classical remedies (Thursday observance, recitation of the Brihaspati or Vishnu mantras, yellow-coloured offerings) help.'}"
            )
    sections.append({
        "title": "Karakas of Marriage — Venus & Jupiter in D9" if gender == "female" else "Karaka of Marriage — Venus in D9",
        "subtitle": "Marital-happiness indicators in the Navamsa",
        "paragraphs": venus_para or ["Venus position not available."],
    })

    # Dharma: 9th house in D9
    ninth_house = d9_chart["houses"][8]
    ninth_planets = [p for p in d9_chart["planets"] if p["house"] == 9]
    dh = [
        f"The **9th house of the Navamsa** shows your soul-level dharma — the path your "
        f"inner being is most aligned with. Your D9 9th sign is **{ninth_house['sign']}**, "
        f"suggesting a dharma flavoured by {NAVAMSA_LAGNA_NARRATIVE[ninth_house['sign']]}",
    ]
    if ninth_planets:
        dh.append(f"Planets in your D9 9th house: {', '.join(p['name'] for p in ninth_planets)}. "
                  f"These planets describe the energies that guide and bless your inner path.")
    sections.append({
        "title": "Inner Dharma (D9 9th house)",
        "subtitle": f"D9 9th sign: {ninth_house['sign']}",
        "paragraphs": dh,
    })

    return {"chart": "D9 — Navamsa (Marriage & Dharma)", "sections": sections}
