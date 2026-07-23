import json, os, smtplib, requests
from bs4 import BeautifulSoup
from email.message import EmailMessage
from pathlib import Path

URL="https://the-raptors.com/careers"
STORE=Path("data/jobs.json")

def scrape():
    html=requests.get(URL,timeout=30,headers={"User-Agent":"Mozilla/5.0"}).text
    soup=BeautifulSoup(html,"html.parser")
    jobs=[]
    for a in soup.find_all("a",href=True):
        txt=" ".join(a.get_text(" ",strip=True).split())
        if txt and ("job" in txt.lower() or "career" in txt.lower() or a["href"].startswith("http")):
            jobs.append({"title":txt,"link":requests.compat.urljoin(URL,a["href"])})
    seen=set(); out=[]
    for j in jobs:
        k=(j["title"],j["link"])
        if k not in seen:
            seen.add(k); out.append(j)
    return out

current=scrape()
old=json.loads(STORE.read_text()) if STORE.exists() else []
oldset={(j["title"],j["link"]) for j in old}
new=[j for j in current if (j["title"],j["link"]) not in oldset]
if new:
    msg=EmailMessage()
    msg["Subject"]="New Raptors job postings"
    msg["From"]=os.environ["EMAIL_USERNAME"]
    msg["To"]=os.environ["EMAIL_TO"]
    body="New jobs:\\n\\n" + "\\n".join(f'- {j["title"]}: {j["link"]}' for j in new)
    msg.set_content(body)
    with smtplib.SMTP(os.environ["SMTP_SERVER"],int(os.environ["SMTP_PORT"])) as s:
        s.starttls(); s.login(os.environ["EMAIL_USERNAME"],os.environ["EMAIL_PASSWORD"]); s.send_message(msg)
STORE.write_text(json.dumps(current,indent=2))
