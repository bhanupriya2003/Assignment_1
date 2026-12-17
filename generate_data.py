"""Generates the SYNTHETIC raw library dataset (15,000 valid loans + deliberate errors).
Seed is fixed, so output is reproducible. Run from this folder:  python3 generate_data.py"""
import json, os, random
from datetime import date, timedelta
random.seed(42)
os.makedirs("data", exist_ok=True)
N_MEMBERS, N_BOOKS, N_LOANS = 2000, 1500, 15000

first = "Aarav Diya Rohan Ananya Kabir Isha Vivaan Meera Arjun Sara Aditya Kavya Ishaan Riya Dev Nisha Karan Pooja Rahul Sneha Yash Tara Neil Aisha Om Zoya Varun Priya Sam Leela Nikhil Anjali Harsh Divya Manav Kiara Siddharth Naina Akash Simran".split()
last = "Sharma Patel Nair Khan Iyer Das Mehta Reddy Gupta Joshi Rao Singh Verma Menon Bose Kulkarni Chopra Pillai Shah Kapoor".split()
cities = [("Mumbai","400001"),("Pune","411001"),("Bengaluru","560001"),("Delhi","110001")]
members = []
for i in range(N_MEMBERS):
    c,p = random.choice(cities); f,l = random.choice(first), random.choice(last)
    members.append(dict(member_id=f"M{i+1:04}", name=f"{f} {l}", email=f"{f.lower()}.{l.lower()}{i+1}@example.com",
        membership_type=random.choice(["Student","Faculty","Public"]),
        join_date=str(date(2023,1,1)+timedelta(random.randrange(900))), address=dict(city=c, pincode=p)))

genres = ["Fiction","Science","History","Technology","Business"]
A = "Silent Modern Hidden Practical Brief Essential Northern Applied Ancient Bright Distant Open Quiet Rising Broken Golden Complete Early Global Living Lost New Little Great Simple Deep Southern Eastern Western Urban Rural Digital Common Secret Public Final First Changing Endless Unseen".split()
B = "Rivers Systems Empires Markets Atoms Cities Machines Stories Networks Gardens Roads Minds Numbers Stars Borders Letters Signals Oceans Kingdoms Ideas Engines Forests Voices Trades Cells Maps Harbours Codes Seasons Islands Theories Ledgers Journeys Planets Archives Bridges Fields Patterns Mountains Records Frontiers Proofs Villages Circuits Legends Ventures Waves Treaties Models Horizons".split()
titles = random.sample([f"{a} {b}" for a in A for b in B], N_BOOKS)
books = []
for i,t in enumerate(titles):
    books.append(dict(book_id=f"B{i+1:04}", title=t, genre=genres[i%5],
        authors=random.sample([f"{f} {l}" for f in first for l in last], random.choice([1,1,2])),
        published_year=random.randint(1990,2025), price_inr=random.randrange(250,1500,25),
        location=dict(floor=random.randint(1,3), shelf=f"{genres[i%5][0]}-{random.randint(1,12):02}")))

loans = []
for i in range(N_LOANS):
    d = date(2025,1,1)+timedelta(random.randrange(540)); st = random.choices(["returned","active","lost"],[78,18,4])[0]
    r = d+timedelta(random.randint(2,35)) if st=="returned" else None
    late = max(0,(r-d).days-14) if r else 0
    loans.append(dict(loan_id=f"L{i+1:05}", member_id=random.choice(members)["member_id"], book_id=random.choice(books)["book_id"],
        issue_date=str(d), due_date=str(d+timedelta(14)), return_date=str(r) if r else None, status=st, fine_inr=late*5))

# ---- inject known problems (each problem gets its own, non-overlapping set of rows) ----
def dmy(s): y,m,d = s.split("-"); return f"{d}/{m}/{y}"
def pick(pool, *sizes):
    s = random.sample(pool, sum(sizes)); out = []
    for n in sizes: out.append(s[:n]); s = s[n:]
    return out

a,b,c = pick(range(N_MEMBERS), 150, 200, 120)
variants = {"Student":["student ","STUDENT","Studnet"], "Faculty":[" FACULTY","faculty","Facluty"], "Public":["public","PUBLIC"," Public "]}
for i in a: members[i]["membership_type"] = random.choice(variants[members[i]["membership_type"]])
for i in b: members[i]["join_date"] = dmy(members[i]["join_date"])
for i in c: members[i]["email"] = random.choice(["", None, "  "])

a,b,c = pick(range(N_BOOKS), 120, 100, 40)
gvar = {"Fiction":["FICTION","fiction "], "Science":["sceince","science "], "History":[" History","history"],
        "Technology":["technology","TECHNOLOGY"], "Business":["Buisness","business"]}
for i in a: books[i]["genre"] = random.choice(gvar[books[i]["genre"]])
for i in b: books[i]["price_inr"] = str(books[i]["price_inr"])
for i in c: books[i]["published_year"] = random.choice([0, 2099, 3025, 19])

ret = [j for j,x in enumerate(loans) if x["status"]=="returned"]
a,b,c,clean = pick(ret, 600, 500, 400, 450)
for j in a: loans[j]["status"] = random.choice(["Returned","RETURNED","returned ","retruned"])
for j in b: loans[j]["issue_date"] = dmy(loans[j]["issue_date"])
for j in c: loans[j]["fine_inr"] = str(loans[j]["fine_inr"])

bad = []
for k,j in enumerate(clean):
    x = dict(loans[j], loan_id=f"L{90001+k}")
    if   k < 120: x["member_id"] = f"M{random.randint(9000,9999)}"
    elif k < 240: x["book_id"] = f"B{random.randint(9000,9999)}"
    elif k < 360:
        d = date.fromisoformat(x["issue_date"]); x["return_date"] = str(d-timedelta(random.randint(1,30)))
    else: x["fine_inr"] = -random.randrange(5,200,5)
    bad.append(x)

loans += [dict(x) for x in random.sample(loans, 300)] + bad; random.shuffle(loans)
members += [dict(x) for x in random.sample(members, 60)]
books += [dict(x) for x in random.sample(books, 40)]
for n,x in dict(members=members,books=books,loans=loans).items():
    json.dump(x, open(f"data/{n}_raw.json","w"), indent=1); print(n, len(x))
