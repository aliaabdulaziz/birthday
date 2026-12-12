import json,re,sys,math,os
M=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'match.json')))
# extra constraints per brand: allowed primary tag values, or stricter name regex
ALLOW={"Golden Village":{"cinema"},"GSC Cinemas":{"cinema"},"IKEA Family":{"furniture"},"Holiday Inn Singapore Atrium":{"hotel"},
"Furama Bukit Bintang":{"hotel"},"Dorsett Hotels":{"hotel"},"Red Box Karaoke":{"karaoke_box","karaoke","nightclub","bar","pub"},
"Mandai Wildlife Reserve":{"zoo","attraction","theme_park"},"Zoo Negara":{"zoo"},"Universal Studios Singapore":{"theme_park","attraction"},
"LEGOLAND Malaysia":{"theme_park"},"i-City Theme Park":{"theme_park","attraction","amusement_arcade","water_park"},"KL Tower":{"attraction","viewpoint"},
"Wild Wild Wet":{"water_park","theme_park"},"Timezone":{"amusement_arcade"},"Watsons":{"chemist","pharmacy","cosmetics","beauty"},"Guardian":{"chemist","pharmacy","cosmetics","beauty"},"Polar Puffs & Cakes":{"pastry","bakery","confectionery","cafe"},
"Big Pharmacy":{"chemist","pharmacy"},"Machines":{"electronics","mobile_phone","computer"},"H&M":{"clothes","department_store"},"Sephora":{"cosmetics","perfumery","beauty"},
"7-Eleven":{"convenience"},"FamilyMart":{"convenience"},"emart24":{"convenience"},"SuperPark Malaysia":{"amusement_arcade","sports_centre","playground","trampoline_park","attraction","indoor_play"},
"Sunway Pyramid Ice":{"ice_rink","sports_centre"},"Monkeys Canopy (Kajang)":{"attraction","amusement_arcade","playground","sports_centre","park","indoor_play"},
"Drawbridge Terengganu":{"attraction","viewpoint","museum","gallery"},"Uniqlo":{"clothes"},"UNIQLO":{"clothes"},"Cotton On & Co.":{"clothes"},"Cotton On":{"clothes"},
"MUJI":{"variety_store","department_store","houseware","clothes","general","furniture"},"The Body Shop":{"cosmetics","beauty","chemist"},"Innisfree":{"cosmetics","beauty"},
"Don Don Donki":{"variety_store","department_store","supermarket","general","convenience"}}
STRICT={"KOI Thé":r"^koi( th[eé].*)?$","LiHO":r"^liho\b(?! here)","Polar Puffs & Cakes":r"^polar( puffs.*)?$","Golden Village":r"^(golden village|gv )",
"Drawbridge Terengganu":r"drawbridge","Bar BQ Plaza":r"bar ?b ?q plaza","Red Box Karaoke":r"^red ?box","OGA":r"^oga( |$)","Furama Bukit Bintang":r"bukit bintang","i-City Theme Park":r"^i-?city theme park","LEGOLAND Malaysia":r"^legoland malaysia$","65°C Ondo":r"^(65.{0,3}c\s*)?ondo\b","FamilyMart":r"^family ?mart","7-Eleven":r"^7-? ?eleven","Watsons":r"^watsons","Guardian":r"^guardian","Gong Cha":r"^gong ?cha","Big Pharmacy":r"^big pharmacy"}
DENY={"car_rental","money_lender","office","atm","bank","parking","fuel","charging_station","vending_machine","post_box"}
def latin(s): return bool(re.search(r'[A-Za-z]',s))
def build(cc,raw):
    pats=[(b,re.compile(r,re.I)) for b,r in M[cc]]
    out={};skipped=[]
    for e in raw['elements']:
        t=e.get('tags',{});la=e.get('lat',e.get('center',{}).get('lat'));lo=e.get('lon',e.get('center',{}).get('lon'))
        if la is None: continue
        prim=t.get('amenity') or t.get('shop') or t.get('tourism') or t.get('leisure') or t.get('craft')
        if not prim or prim in DENY: continue
        if t.get('disused:shop') or t.get('disused:amenity'): continue
        cands=[t.get('name',''),t.get('name:en','')]
        if not latin(t.get('name','')): cands.append(t.get('brand',''))
        hit=None
        for s in cands:
            if not s: continue
            for b,p in pats:
                if p.search(s): hit=(b,s);break
            if hit: break
        if not hit: continue
        b,s=hit
        if b in ALLOW and prim not in ALLOW[b]: skipped.append((b,s,prim));continue
        if b in STRICT and not re.search(STRICT[b],s,re.I): skipped.append((b,s,prim));continue
        lab=t.get('branch','')
        if not lab and prim in {"cinema","zoo","attraction","theme_park","hotel","water_park"}: lab=t.get('name','')
        if not lab and cc=="my": lab=t.get('addr:city','')
        out.setdefault(b,[]).append([round(la,4),round(lo,4),lab])
    # dedupe within ~40m
    for b,pts in out.items():
        keep=[]
        for p in pts:
            if any(abs(p[0]-q[0])<0.00036 and abs(p[1]-q[1])<0.00036 for q in keep):
                for q in keep:
                    if abs(p[0]-q[0])<0.00036 and abs(p[1]-q[1])<0.00036 and not q[2] and p[2]: q[2]=p[2]
                continue
            keep.append(p)
        out[b]=sorted(keep)
    return out,skipped
if __name__=="__main__":
    cc=sys.argv[1];raw=json.load(open(sys.argv[2]))
    out,sk=build(cc,raw)
    print(raw.get('osm3s',{}).get('timestamp_osm_base'))
    for b,_ in M[cc]: print(f"{len(out.get(b,[])):5d} {b}")
    print("skipped sample:",sk[:40])
    json.dump(out,open(os.path.join(os.path.dirname(__file__),f'P_{cc}.json'),'w'),ensure_ascii=False,separators=(',',':'))
