# -*- coding: utf-8 -*-
"""Batch 27 manifest: the top 25 Red Hot Chili Peppers songs by views.

One card per song: when the same song has several videos, the most viewed
video wins. A song that already has a card is dropped - the check is on the
title tokens of the video ("Soul To Squeeze" vs the card "Soul To Squeeze"),
not on the extracted name, so "Soul Squeeze" does not sneak back in.

    py -3.14 _b29_manifest.py            # prints the candidates
    py -3.14 _b29_manifest.py --write    # writes _b29_manifest.json
"""
import json
import os
import re
import sys

R = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, R)
import _b29_list as L

N = 25
GROUP = {'red hot chili peppers', 'rhcp'}

# the same song from two videos (a solo version, a live version) is ONE card
MERGE = {
    'wet sand solo': 'wet sand',
    'wet sand solo live at fuji rock': 'wet sand',
    'my lovely man rock': 'my lovely man',
    'my lovely man solo rock': 'my lovely man',
    'minor thing': 'minor thing',
    'dani california alternative rock': 'dani california',
}

# the title of the card - the official spelling of the song
CANON = {
    'wet sand': 'Wet Sand',
    'parallel universe': 'Parallel Universe',
    'goodbye angels': 'Goodbye Angels',
    'hey': 'Hey',
    "don't forget me": "Don't Forget Me",
    'aeroplane': 'Aeroplane',
    'minor thing': 'Minor Thing',
    'suck my kiss': 'Suck My Kiss',
    'my lovely man': 'My Lovely Man',
    'the heavy wing': 'The Heavy Wing',
    "she's only 18": "She's Only 18",
    'venice queen': 'Venice Queen',
    'purple stain': 'Purple Stain',
    'dosed': 'Dosed',
    'these are the ways': 'These Are The Ways',
    'especially in michigan': 'Especially In Michigan',
    'she looks to me': 'She Looks To Me',
    'torture me': 'Torture Me',
    'blood sugar sex magik': 'Blood Sugar Sex Magik',
    'if you have to ask': 'If You Have To Ask',
    'so much i': 'So Much I',
    'i could die for you': 'I Could Die For You',
    'bicycle song': 'Bicycle Song',
    'the greeting song': 'The Greeting Song',
    'show me your soul': 'Show Me Your Soul',
    'dani california': 'Dani California',
    'behind the sun': 'Behind The Sun',
    'detroit': 'Detroit',
    'savior': 'Savior',
    'look around': 'Look Around',
    'roulette': 'Roulette',
    'around the world': 'Around The World',
    'dark necessities': 'Dark Necessities',
    "road trippin'": "Road Trippin'",
    'road trippin': 'Road Trippin\'',
    'funky monks': 'Funky Monks',
    'tell me baby': 'Tell Me Baby',
    'higher ground': 'Higher Ground',
    'charlie': 'Charlie',
    'readymade': 'Readymade',
    'knock me down': 'Knock Me Down',
    'easily': 'Easily',
    'eddie ending solo': 'Eddie Ending',
    'power of equality': 'Power Of Equality',
    'desecration smile': 'Desecration Smile',
    'good time boys': 'Good Time Boys',
    'fortune faded': 'Fortune Faded',
    'hard to concentrate': 'Hard To Concentrate',
    'save the population': 'Save The Population',
    'apache rose peacock': 'Apache Rose Peacock',
    'bicycle song': 'Bicycle Song',
}


MIN_CUE = re.compile(r"\b(guitar|tab|tabs|lesson|lessons|tutorial|cover|chords|"
                     r"chord|strumming|sheet|music|version|official|audio|hd|mv|"
                     r"by|with|w)\b", re.I)

# the manual top 25, by video id - the most viewed RHCP lesson videos, one card
# per song. "Eddie Ending Solo" is a solo excerpt, not a song, so it is out.
PICKS = [
    'COGJNhNusjs',  # Dark Necessities
    'v_EtPTvvjMU',  # Wet Sand
    '13puwpse0IQ',  # Road Trippin'
    'oDEQes_Ffss',  # Funky Monks
    'Dt800EUYcHI',  # Tell Me Baby
    'QuNqlrIZwKE',  # Parallel Universe
    'KzpI5qPrgyA',  # Goodbye Angels
    'C5NI0fNaNjA',  # Hey
    'SxUXyHkDPxQ',  # Higher Ground
    'Cfu3QWUIAS8',  # Give It Away
    '02pLGo3zULc',  # Charlie
    'T6V1z7_a1W0',  # Don't Forget Me
    'zPVWXYCKjZ8',  # Aeroplane
    'BvknVt-NKcQ',  # Scar Tissue
    '1sEXYFCnXAI',  # Minor Thing
    'IaQr2XPDwG0',  # Readymade
    'gyQ0O6x229I',  # Suck My Kiss
    'bcVjhJ2IOLc',  # Knock Me Down
    'C9Gsyk_j6XM',  # Easily
    'E8dHPpkqjcs',  # Sick Love
    'al_XBqF6axI',  # Power Of Equality
    'OsmqflQr3Nc',  # Desecration Smile
    'n6MnL7rFCFw',  # My Lovely Man
    '1wwfJTy50nw',  # The Heavy Wing
    'AEtG0bhYLVg',  # She's Only 18
]


def song_of(title, artist):
    t = title
    # Dotti: 【ARTIST】[ SONG ] cover by X | LESSON | GUITAR TAB
    m = re.search(r"[【\[]([^】\]]{2,60})[】\]]", title)
    if m:
        inner = title[m.end():]
        m2 = re.search(r"[【\[]([^】\]]{2,60})[】\]]", inner)
        if m2:
            return MIN_CUE.sub(" ", m2.group(1)).strip(" -|,.&/")
    if artist:
        i = t.lower().find(artist.lower())
        if i >= 0:
            t = t[:i] + ' ' + t[i + len(artist):]
    t = re.sub(r"[【】]", " ", t)
    t = t.strip(" -–—|~")
    t = re.sub(r"\(\s*[^)]*\).*$", " ", t)      # "(lesson w/ tabs)" and friends
    t = re.sub(r"\[[^\]]*\]", " ", t)
    t = re.split(r"\s+\+\s+|\s+w/\s*|\s+-\s+", t)[0]   # "+ Slane Castle", "w/"
    t = re.sub(r"[|=].*$", " ", t)
    t = MIN_CUE.sub(" ", t)
    t = re.sub(r"[()\[\]{}]", " ", t)
    t = re.sub(r"\s+", " ", t).strip(" -|,.&/")
    return t


# the card title per picked video id - the official spelling of the song
TITLES = {
    'COGJNhNusjs': 'Dark Necessities',
    'v_EtPTvvjMU': 'Wet Sand',
    '13puwpse0IQ': "Road Trippin'",
    'oDEQes_Ffss': 'Funky Monks',
    'Dt800EUYcHI': 'Tell Me Baby',
    'QuNqlrIZwKE': 'Parallel Universe',
    'KzpI5qPrgyA': 'Goodbye Angels',
    'C5NI0fNaNjA': 'Hey',
    'SxUXyHkDPxQ': 'Higher Ground',
    'Cfu3QWUIAS8': 'Give It Away',
    '02pLGo3zULc': 'Charlie',
    'T6V1z7_a1W0': "Don't Forget Me",
    'zPVWXYCKjZ8': 'Aeroplane',
    'BvknVt-NKcQ': 'Scar Tissue',
    '1sEXYFCnXAI': 'Minor Thing',
    'IaQr2XPDwG0': 'Readymade',
    'gyQ0O6x229I': 'Suck My Kiss',
    'bcVjhJ2IOLc': 'Knock Me Down',
    'C9Gsyk_j6XM': 'Easily',
    'E8dHPpkqjcs': 'Sick Love',
    'al_XBqF6axI': 'Power Of Equality',
    'OsmqflQr3Nc': 'Desecration Smile',
    'n6MnL7rFCFw': 'My Lovely Man',
    '1wwfJTy50nw': 'The Heavy Wing',
    'AEtG0bhYLVg': "She's Only 18",
}


def out_path(song):
    s = re.sub(r"[^A-Za-z0-9]+", "-", song).strip("-")
    return 'out_gz/Red-Hot-Chili-Peppers-%s.png' % s


def published_titles():
    """the card titles of this band, as token sequences"""
    out = []
    for s in json.load(open(os.path.join(R, 'songs.json'), encoding='utf-8')):
        if L.norm(s.get('artist', '')) in GROUP:
            out.append(L.toks(s.get('title', '')))
    return out


def main():
    rows = json.load(open(os.path.join(R, '_b29_views.json'), encoding='utf-8'))
    pub = published_titles()

    best = {}
    for r in rows:
        t = L.toks(r['title'])
        if any(p and L.seq_in(t, p) for p in pub):
            continue                      # the song already has a card
        if not r.get('views'):
            continue
        song = song_of(r['title'], r.get('artist', ''))
        if not song:
            continue
        k = L.norm(song)
        k = MERGE.get(k, k)
        r['song'] = CANON.get(k, song)
        cur = best.get(k)
        if cur is None or r['views'] > cur['views']:
            best[k] = r
    ranked = sorted(best.values(), key=lambda r: -r['views'])
    for i, r in enumerate(ranked[:45], 1):
        print('%2d. %-30s %-24s %-12s %8d  %s'
              % (i, r['song'][:30], r['channel'][:24], r['id'], r['views'],
                 r['title'][:52]))

    if '--write' in sys.argv:
        byid = {r['id']: r for r in rows}
        man = []
        for vid in PICKS:
            r = byid[vid]
            song = TITLES[vid]
            man.append({'song': song, 'id': vid, 'channel': r['channel'],
                        'title': r['title'], 'views': r.get('views', 0),
                        'artist': 'Red Hot Chili Peppers',
                        'out': out_path(song)})
        with open(os.path.join(R, '_b29_manifest.json'), 'w', encoding='utf-8') as fh:
            json.dump(man, fh, ensure_ascii=False, indent=1)
        print('\nwrote _b29_manifest.json: %d rows' % len(man))


if __name__ == '__main__':
    main()
