"""Build review files from public evidence; no database mutation."""
import csv,json,hashlib
from collections import Counter
from pathlib import Path

OUT=Path(__file__).resolve().parents[1]
APP=OUT.parents[2]
DAY="2026-11-27"
UNTIL="2026-12-27"
PENDING="HUMAN_APPROVAL_PENDING"
IDS=[187844,187845,187865,187878,187892,187896,187899,187901,187884,187921,187936,187938,187943,187944,187964,187976,187995,188006,188017,188038,188057,188069,188074,188104,188113,188118,188122,188133,188120,188139,188152,188157,188162,188164,188175,188184,188187,188203,188259,188291,188344,188362,188388,188008,188067,188100,188375,188390,188394]
def bid(n): return f"SB-{n:03}"
def read(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def write(p,v): p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def csvout(name,rows,fields=None):
    with (OUT/name).open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields or list(rows[0]),extrasaction="ignore");w.writeheader();w.writerows(rows)

def build():
    old=read(OUT/"evidence/existing_identity_inventory.json")
    wrapper=read(OUT/"evidence/bsp_institutions_public.json")
    raw=wrapper.get("selected_records",wrapper.get("response",{}).get("value",[]))
    directory={x["Id"]:x for x in raw}
    selected=[dict(directory[k],canonical_bank_id=b["bank_id"]) for b,k in zip(old,IDS)]
    write(OUT/"evidence/bsp_institutions_public.json",dict(source_url=wrapper["source_url"],access_date=DAY,
        capture_method="Public BSP GET; only 49 relevant records retained from 580 public institutions. Explicit reviewed Id mapping; no automatic fuzzy matching.",
        directory_max_modified_observed="2026-11-23T11:03:38Z",selected_records=selected))
    sources=[]
    def source(k,url,org,title,owners,scope,observation,asof="",published="",status="REVIEWED",limitations="",local=""):
        r=dict(source_id=k,source_url=url,source_organization=org,source_title=title,
            canonical_bank_ownership="|".join(bid(n) if isinstance(n,int) else n for n in owners),
            evidence_scope=scope,source_publication_date=published,evidence_as_of_date=asof,
            actual_access_date=DAY,access_status=status,relevant_observation=observation,limitations=limitations,
            local_evidence_file=local,verification_decision="AUTOMATED_RESEARCH_SUPPORT" if status=="REVIEWED" else "NOT_VERIFICATION_SUPPORT",
            proposed_valid_from=DAY if status=="REVIEWED" else "",proposed_valid_until=UNTIL if status=="REVIEWED" else "",
            validity_basis="Proposed research recheck deadline only; historical evidence retains original date.",
            reviewer_status=PENDING,approved_reviewer="",approval_date="")
        sources.append(r)
    alln=list(range(1,50))
    source("S001",wrapper["source_url"],"Bangko Sentral ng Pilipinas","Public Institutions list behind BSP Directory",alln,
        "IDENTITY|CLASSIFICATION_CODE|REGULATORY_LISTING|BUSINESS_ADDRESS|WEBSITE_ATTRIBUTION",
        "49 reviewed institution records have explicit Id, title, category code and business address. Last modified 23 November 2026.",
        limitations="Modified is maintenance metadata, not publication or license issuance. Directory alone does not prove active banking services.",
        local="evidence/bsp_institutions_public.json")
    source("S002",read(OUT/"evidence/bsp_classification_codes.json")["source_url"],"Bangko Sentral ng Pilipinas",
        "Public Financial Institution code dictionary",alln,"CLASSIFICATION",
        "InstitutionTypeID2: 2 Universal, 6 Commercial, 10 Thrift, 12 Rural, 13 Cooperative, 14 Digital.",
        limitations="Joined to bank-specific codes; no classification inferred from name.",local="evidence/bsp_classification_codes.json")
    ip=[2,4,5,6,7,9,11,12,13,16,20,21,22,23,25,26,27,28,29,30,31,41,43,44,45,47,48,49]
    pn=sorted(set(ip+[34,39,40,42]))
    source("S003","https://www.bsp.gov.ph/PaymentAndSettlement/Instapay%20Participants.pdf?grab_external=true","BSP; underlying participant data PPMI",
        "InstaPay ACH Participants",ip,"DATED_PAYMENT_PARTICIPATION","Matching banks are listed as sender/receiver participants as of 31 October 2026.",
        asof="2026-10-31",limitations="Combined Universal/Commercial section does not separate licenses. No local branch or product quality proof.")
    source("S004","https://www.bsp.gov.ph/PaymentAndSettlement/PESONet%20Participants.pdf","BSP; underlying participant data PPMI",
        "PESONet ACH Participants",pn,"DATED_PAYMENT_PARTICIPATION","Adds Angeles, Mangaldan, Rosario (La Union) and Summit among sender/receiver participants.",
        asof="2026-10-31",limitations="Payment activity inference only. PSBank name varies in this list; current directory is preferred for legal title.")
    for key,group,owners,obs in [
        ("S005","Commercial",[2,4,7,9,12,16,20,22,23,26,27,31,41,43],"Fourteen selected banks are in the combined Universal/Commercial reporting group."),
        ("S006","Thrift",[6,11,13,14,21,25,28,29,30],"Selected thrift banks include BDO Network Bank and Malayan Savings Bank."),
        ("S007","Rural",[5,8,17,18,19,34,38,40,42],"Nine selected institutions appear in the top-100 Rural/Cooperative reporting group; absence of smaller institutions is not closure evidence.")]:
        source(key,f"https://www.bsp.gov.ph/Statistics/Financial%20Statements/{group}/assets.aspx","Bangko Sentral ng Pilipinas",
            group+" banks by total assets",owners,"DATED_FINANCIAL_REPORTING|GROUP_CLASSIFICATION",obs,"2026-06-30","2026-09-30",
            limitations="Quarter-end financial reporting cannot alone prove November operation.")
    source("S008","https://www.bsp.gov.ph/Lists/Directories/Attachments/18/BDA.pdf","Bangko Sentral ng Pilipinas","Basic Deposit Account provider list",
        [5,8,9,10,11,20,26,31,33,35,36,38,40,47],"DATED_PROVIDER_LIST|WEBSITE_ATTRIBUTION",
        "Q2 2026 list includes selected rural providers and bank websites. BHF and BINHI rows reuse contact/domain cells.",
        "2026-06-30",limitations="Quarter endpoint, not publication date. Contact reuse is not legal identity proof.")
    source("S009","https://www.bsp.gov.ph/Lists/Directories/Attachments/5/fcdu.pdf","Bangko Sentral ng Pilipinas","FCDU/EFCDU authority list",
        [2,4,7,9,11,12,14,16,20,21,22,23,25,26,27,28,29,30,31,41,43,44,45,46,47,48,49],
        "DATED_AUTHORITY|DIGITAL_CLASSIFICATION|NAMING_CONFLICT","Digital section names the six selected digital institutions. Malayan retains its older legal name here.",
        "2026-06-30",limitations="Not a complete bank registry or present operating-status certificate.")
    source("S010","https://www.bsp.gov.ph/Lists/Factbook%20The%20Philippine%20Banking%20System/Attachments/21/FACTBOOK_2021V1.pdf",
        "Bangko Sentral ng Pilipinas","2021 Factbook Volume I, head-office directory pages 105-107",
        [1,3,8,15,17,19,24,32,33,35,36,37,38,39,40,42],"HISTORICAL_IDENTITY|HISTORICAL_ADDRESS",
        "Separately identifies Pangasinan Bank and Bangko Pangasinan; rural-bank names and addresses are historical.",
        "2021-12-31",limitations="Superseded for current identity and address by S001. Access today does not refresh historical facts.")
    source("S011","https://www.bsp.gov.ph/Regulations/Issuances/2023/CL-2023-033.pdf","Bangko Sentral ng Pilipinas",
        "CL-2023-033: Bangko Pangasinan receivership",["EXTERNAL:Bangko Pangasinan - A Rural Bank, Inc."],"DATED_CLOSURE|DISAMBIGUATION",
        "Prohibits banking business of Bangko Pangasinan - A Rural Bank, Inc. and appoints PDIC receiver. This is distinct from SB-024.",
        "2023-06-01","2023-06-01")
    source("S012","https://chs.pdic.gov.ph/hc/en-us/articles/61265670561049-Corporate-Name-Change-of-Rural-Bank-of-Atimonan-Inc",
        "Philippine Deposit Insurance Corporation","Corporate name change of Rural Bank of Atimonan",[5],"HISTORICAL_RENAME|EXPLICIT_OPERATION",
        "PDIC describes currently operating Bayanihan Bank, Inc., formerly Rural Bank of Atimonan. SEC name change was 27 August 2020.",
        "2026-08-19",limitations="19 August 2026 is page update date, not original publication or rename effective date.")
    source("S013","https://www.bpi.com.ph/about-bpi/one-bpi/merger-notice","Bank of the Philippine Islands","BPI Family Savings merger notice",
        [9,"LEGACY:family-savings-bank"],"HISTORICAL_MERGER|CONDITIONAL_SUCCESSOR",
        "BPI absorbed BPI Family Savings Bank effective 1 January 2022. Generic legacy Family Savings Bank lacks proof of the BPI qualifier.","2022-01-01")
    source("S014","https://www.producersbank.com.ph/company-profile/brief-company-history/","Producers Savings Bank Corporation",
        "Company Information: merger history",[28,"LEGACY:rural-bank-of-san-fabian"],"HISTORICAL_MERGER|SUCCESSOR_PROPOSAL|PROFILE",
        "History identifies Rural Bank of San Fabian, Pangasinan among acquisitions and states SEC merger approval with Producers on 23 November 2016.",
        "2016-11-23",limitations="Direct public HTML retrieved after web-reader timeout. Successor relationship does not mean same legal identity.",
        local="evidence/producers_history_public.html")
    source("S015","https://www.unionbankph.com/sites/default/files/2020-01/PSE%20Disclosure%20Form%204-23%20re%20SEC%20Approval%20merger%20CSB%20and%20PR%20Savings~03-04-2019.pdf",
        "Union Bank of the Philippines","SEC Form 17-C: CitySavings/PR Savings merger",[13,43,"LEGACY:pr-bank"],"HISTORICAL_MERGER|CONDITIONAL_SUCCESSOR",
        "PR Savings was absorbed into City Savings effective 28 February 2019. Generic PR Bank label is not conclusively identified.","2019-02-28","2019-03-04")
    source("S016","https://psa.gov.ph/content/psa-integrates-landbank-bank-national-id-streamlines-digital-bank-account-opening","Philippine Statistics Authority",
        "National ID integration of LANDBANK and OFBank",[20,46],"DATED_BANK_ACTIVITY|DIGITAL_CHANNEL",
        "Release describes mobile account opening integration, signed 14 August 2026 and announced 11 September 2026.","2026-09-11","2026-09-11")
    source("S017","https://www.bsp.gov.ph/Statistics/Financial%20Statements/Digital/OVERSEAS%20FILIPINO%20BANK%20INC%20A%20DIGITAL%20BANK%20OF%20LANDBANK.aspx",
        "Bangko Sentral ng Pilipinas","OFBank published balance sheet",[46],"DATED_REPORTING|DIGITAL_IDENTITY",
        "Names Overseas Filipino Bank, Inc., A Digital Bank of LANDBANK; balance sheet as of 30 June 2026.","2026-06-30")
    source("S018","https://www.bsp.gov.ph/Regulations/Issuances/2020/c1105.pdf","Bangko Sentral ng Pilipinas","Circular 1105 digital bank framework",
        [44,45,46,47,48,49],"DIGITAL_MODEL_DEFINITION",
        "End-to-end digital model excludes banking branches but permits a head office and qualified cash agents. Kiosks and eligibility are separate questions.",
        "2020-11-26",limitations="Historical framework, not a complete audit of later regulatory amendments.")
    sites=[
        (19,2,"https://www.aub.com.ph/privacyPolicy","AUB privacy policy","Identifies AUB as licensed universal bank operating in the Philippines."),
        (20,4,"https://www.bankcom.com.ph/news/smcs-bankcom-officially-conferred-universal-banking-authority/","Universal banking authority","BankCom states it became a universal bank; dated 2 November 2022."),
        (21,6,"https://www.bdo.com.ph/bdonetworkbank","BDO Network Bank parent-site page","Distinguishes Network Bank from BDO Unibank; parent universal-bank navigation is not subsidiary classification."),
        (22,7,"https://www.bdo.com.ph/about-bdo/corporate-profile","BDO corporate profile","Universal bank serving corporate and retail customers with branch and digital channels."),
        (23,8,"https://www.bhfruralbank.com/branches/","BHF branch locator","Dagupan head office and Pangasinan branches in Dagupan, Lingayen, Urdaneta, Tayug, Mangatarem and Alaminos; Rosario is La Union."),
        (24,9,"https://www.bpi.com.ph/about-bpi/overview","BPI overview","Universal bank serving retail/corporate clients with domestic branches and electronic channels."),
        (25,11,"https://www.cbs.com.ph/","China Bank Savings homepage","Publishes deposit and lending channels."),
        (26,12,"https://www.chinabank.ph/chinabank-about-us","Chinabank about page","Private universal bank; business address 8745 Paseo de Roxas corner Villar Street, Makati."),
        (27,16,"https://www.eastwestbanker.com/INDEX.PHP/about","About EastWest","Universal bank focused on consumer and corporate middle markets; network totals refer to earlier periods."),
        (28,17,"https://www.ficobank.com/corpoprofile.htm","FICOBank corporate profile","Cooperative bank with a network serving Pangasinan and other northern Luzon provinces; financial totals date to 2022."),
        (29,19,"https://ichooseiccb.com/","Self-published ICCB site","Matching institution title and Candon address; placeholder contact@mysite.com remains in footer; independent domain ownership pending."),
        (30,21,"https://www.malayanbank.com/","Malayan homepage","Uses Malayan Savings Bank branding; maintenance notice dated 11 November 2026."),
        (31,21,"https://www.malayanbank.com/About.html","About Malayan","Describes savings and lending products; no reviewed legal name-change effective date."),
        (32,22,"https://www.maybank.com.ph/en/about-us/corporate-profile.page","Maybank Philippines profile","Full-service commercial bank with retail/corporate, digital and branch channels."),
        (33,23,"https://www.metrobank.com.ph/about-us/company-overview","Metrobank overview","Universal bank serving retail/corporate/SME clients; ownership figures as of June 2026."),
        (34,24,"https://www.pangasinanbank.com/branches/","Pangasinan Bank branches","Mangaldan main and Alaminos, Binmaley, Malasiqui, San Fabian in Pangasinan; Rosario in La Union."),
        (35,24,"https://www.pangasinanbank.com/1997-2/","PDIC signage advisory","5 October 2026 notice describes PDIC signage displayed at bank premises."),
        (36,26,"https://www.pnb.com.ph/about-us/","About PNB","Universal bank with domestic/overseas operations; page includes November 2026 bank news."),
        (37,27,"https://www.philtrustbank.com/bank-info/corporate-profile","Philtrust corporate profile","Publicly listed universal bank serving retail, middle-market and corporate customers."),
        (38,27,"https://www.philtrustbank.com/","Philtrust homepage","Foreign exchange display dated 27 November 2026; rates not imported."),
        (39,28,"https://www.producersbank.com.ph/branch-directory/","Producers branch directory","Directory as of 6 August 2026 lists Pangasinan branches including Alaminos, San Fabian, Urdaneta and San Carlos."),
        (40,29,"https://www.psbank.com.ph/","PSBank homepage","Publishes banking products and channels."),
        (41,30,"https://www.queenbank.com.ph/","Queenbank homepage","Publishes banking products; dated chairman material is from 2024 and cannot alone establish current operation."),
        (42,31,"https://www.rcbc.com/our-company","RCBC company profile","Universal bank offering consumer/corporate services and digital banking; asset figures are dated March 2025."),
        (43,34,"https://philjobnet.gov.ph/job-vacancies/company/rural-bank-of-angeles-inc-447530","RBA employer profile on PhilJobNet","Government-hosted employer publication identifies rba.com.ph and a Pangasinan branch footprint; not a current regulator branch inspection."),
        (44,41,"https://www.securitybank.com/about-us/business-profile/","Security Bank business profile","Universal bank serving retail, MSME, wholesale and financial markets; branch statistics dated June 2026."),
        (45,43,"https://edge.pse.com.ph/companyInformation/form.do?cmpy_id=167","UnionBank issuer profile on PSE","Issuer describes universal bank; cites SEC Form 17-A 2025."),
        (46,44,"https://www.gotyme.com.ph/","GoTyme homepage","App-based banking with physical kiosk touchpoints; digital license does not mean no physical facilities."),
        (47,45,"https://www.mayabank.ph/","Maya Bank homepage","Bank publishes digital channels; bank identity kept separate from other Maya group entities."),
        (48,47,"https://www.tonikbank.com/","Tonik homepage","Publishes app-based deposit/lending banking channels.")]
    for key,n,url,title,obs in sites:
        org=old[n-1]["official_name"]
        if key==43: org="DOLE Bureau of Local Employment / employer publication"
        if key==45: org="Philippine Stock Exchange / issuer disclosure"
        if key==29: org="Self-published ICCB website, ownership pending"
        dt={20:"2022-11-02",35:"2026-10-05",39:"2026-08-06"}.get(key,"")
        source(f"S{key:03}",url,org,title,[n],"PROFILE|WEBSITE_ATTRIBUTION|SCOPED_BANK_PUBLICATION",obs,dt,
            dt if key in [20,35] else "",status="SUPPORTING_SELF_PUBLICATION" if key==29 else "REVIEWED",
            limitations="Publication date unknown unless populated. Locator listing is not independent proof of active branch service.")
    attempts=[
        ("https://www.bsp.gov.ph/SitePages/FinancialStability/DirBanksFIList.aspx","BSP","JS_ONLY","Dynamic template; underlying records retrieved as S001/S002."),
        ("https://www.bsp.gov.ph/SitePages/InclusiveFinance/ConsumerAffairsDir.aspx","BSP","JS_ONLY","Category page dated 10 March 2026; no bank-level panel verification."),
        ("https://www.pdic.gov.ph/files/BSDStats/Bank%20Directory_RB%20_website.pdf","PDIC","BLOCKED_403","Search snippets not accepted as reviewed PDF."),
        ("https://www.pdic.gov.ph/files/BSDStats/RB%20Bank%20Directory_website.pdf","PDIC","BLOCKED_403","Older PDF unavailable."),
        ("https://www.aub.com.ph/aboutUs/company","AUB","TIMEOUT","Use S019 instead."),
        ("https://www.bankcom.com.ph/wp-content/uploads/2026/08/BankCom-Annual-Report-2025-latest-07-14.pdf","BankCom","TOO_LARGE","Reader refused 137 MB report; use reviewed S020."),
        ("https://www.citysavings.com.ph/","City Savings","BLOCKED_403","No attributable current page reviewed."),
        ("https://www.citystatesavings.com/","Citystate","FETCH_502","Domain separately attributed by BSP."),
        ("https://www.csfirstbank.com/","CSFirst","TIMEOUT","Also tried bare domain; no readable page."),
        ("https://www.gmbank.com.ph/","GM Bank","TIMEOUT","Domain separately attributed by BSP."),
        ("https://www.bayanihanbank.com/","Bayanihan","INACCESSIBLE","Bare-domain website attributed in BSP BDA list."),
        ("https://www.landbank.com/about-landbank/corporate-profile","LANDBANK","JS_ONLY","BSP attributes domain; PSA supports digital activity."),
        ("https://www.pbb.com.ph/","PBB","BLOCKED_403","Domain separately attributed by BSP."),
        ("https://www.rba.com.ph/","RBA","TIMEOUT","Government-hosted employer profile reviewed instead."),
        ("https://www.unionbankph.com/about/who-we-are","UnionBank","JS_ONLY","BSP and PSE used."),
        ("https://www.ofbank.com.ph/","OFBank","TIMEOUT","BSP and PSA used; domain remains unconfirmed here."),
        ("https://www.uniondigitalbank.io/","UnionDigital","PAGE_404","Footer not sufficient for complete website verification."),
        ("https://www.uniondigitalbank.io/en/about-us","UnionDigital","PAGE_404","No substantive profile."),
        ("https://www.uno.bank/","UNO","BLOCKED_403","No substantive website verification."),
        ("https://www.producersbank.com.ph/wp-content/uploads/2026/06/AR-2020-with-AFS-Compressed-file.pdf","Producers","TOO_LARGE","Use directly reviewed history S014."),
        ("https://www.bsp.gov.ph/Lists/Factbook%20The%20Philippine%20Banking%20System/Attachments/12/FACTBOOK_2016V1.pdf","BSP","DOWNLOADED_TEXT_UNREADABLE","Public PDF preserved; merger-page extraction garbled. Facts use S014, not search snippets."),
        ("https://elibrary.judiciary.gov.ph/thebookshelf/showdocs/10/67394","Supreme Court E-Library","FETCH_502","No claim used concerning Alaminos Laguna.")]
    for key,(url,org,status,obs) in enumerate(attempts,49):
        source(f"S{key:03}",url,org,"Access attempt",[],"ACCESS_ATTEMPT_ONLY",obs,status=status,
            local="evidence/BSP_FACTBOOK_2016V1.pdf" if "FACTBOOK_2016" in url else "")
    reg={s["source_id"]:s for s in sources}

    profile_sources={n:f"S{key:03}" for key,n,_,_,_ in sites if key not in [29,30,35,38,39,43,45]}
    profile_sources[28]="S014";profile_sources[43]="S045"
    profile_text={n:reg[s]["relevant_observation"] for n,s in profile_sources.items()}
    web_sources=dict(profile_sources)
    web_sources.update({5:"S008",14:"S001",18:"S001",20:"S001",25:"S001",34:"S043",43:"S001"})
    web_override={5:"https://bayanihanbank.com/index.php",6:"https://www.bdo.com.ph/bdonetworkbank",
        8:"https://www.bhfruralbank.com/",11:"https://www.cbs.com.ph/",12:"https://www.chinabank.ph/",
        21:"https://www.malayanbank.com/",22:"https://www.maybank.com.ph/",24:"https://www.pangasinanbank.com/",
        27:"https://www.philtrustbank.com/",30:"https://www.queenbank.com.ph/",34:"https://rba.com.ph/",
        41:"https://www.securitybank.com/",44:"https://www.gotyme.com.ph/",45:"https://www.mayabank.ph/",47:"https://www.tonikbank.com/"}
    classes={"2":"Universal Bank","6":"Commercial Bank","10":"Thrift Bank","12":"Rural Bank","13":"Cooperative Bank","14":"Digital Bank"}
    claims=[];banks=[];missing=[];conflicts=[]
    def claim(bank,field,value,refs,observation,scope,asof=""):
        for ref in refs.split("|"):
            s=reg[ref]
            claims.append(dict(claim_id=f"C{len(claims)+1:04}",canonical_bank_id=bank,field=field,value=value,
                source_id=ref,source_url=s["source_url"],source_organization=s["source_organization"],source_title=s["source_title"],
                source_publication_date=s["source_publication_date"],actual_access_date=DAY,
                evidence_as_of_date=asof or s["evidence_as_of_date"],relevant_observation=observation,evidence_scope=scope,
                verification_decision="SUPPORTED_AUTOMATED_RESEARCH",proposed_valid_from=DAY,proposed_valid_until=UNTIL,
                validity_basis="30-day proposed recheck only; original evidence dates unchanged.",reviewer_status=PENDING,approved_reviewer="",approval_date=""))
    def gap(bank,field,reason,next_step,status="OPEN"):
        missing.append(dict(canonical_bank_id=bank,field=field,reason=reason,required_follow_up=next_step,status=status))
    def conflict(bank,kind,first,second,refs,resolution):
        conflicts.append(dict(conflict_id=f"F{len(conflicts)+1:03}",canonical_bank_id=bank,conflict_type=kind,
            existing_or_first_observation=first,official_or_second_observation=second,source_ids=refs,
            research_resolution=resolution,resolution_status=PENDING,live_records_changed="NO"))
    for i,(b,k) in enumerate(zip(old,IDS),1):
        d=directory[k];bank=b["bank_id"];cls=classes[d["InstitutionTypeID2"]]
        claim(bank,"official_legal_name",d["Title"],"S001",f"Reviewed exact title of public BSP institution record {k}.","LEGAL_IDENTITY",d["Modified"][:10])
        claim(bank,"bank_classification",cls,"S001|S002",f"InstitutionTypeID2={d['InstitutionTypeID2']}; joined regulator code dictionary, no name inference.","CLASSIFICATION",d["Modified"][:10])
        claim(bank,"regulatory_listing_status","LISTED_IN_CURRENT_BSP_DIRECTORY","S001","Bank-specific record maintained 23 November 2026; maintenance metadata is not a license effective date.","REGULATORY_LISTING",d["Modified"][:10])
        claim(bank,"regulator_business_address",d["Address"] or "","S001","Business address listed by regulator; head-office role is a separate assertion.","BUSINESS_ADDRESS",d["Modified"][:10])
        opref="S003" if i in ip else "S004" if i in pn else "S016" if i==46 else "S035" if i==24 else ""
        opdate=reg[opref]["evidence_as_of_date"] if opref else ""
        op="Verified operating" if opref else "Insufficient evidence"
        reason=("Dated payment participation or explicit banking activity within 90 days, matched to current regulatory identity. Automated research inference; not human-approved live verification."
            if opref else "Current regulatory identity found, but no separately reviewed explicit banking-activity evidence within 90 days. Directory, locator and undated site alone do not prove current operation.")
        if opref:claim(bank,"current_operating_status",op,opref,reason,"CURRENT_BANK_OPERATION",opdate)
        else:gap(bank,"current_operating_status",reason,"Obtain a recent bank-owned advisory or authoritative explicit operating-status statement.")
        regweb=(d["Website"] or "").strip()
        website=web_override.get(i,regweb)
        if i in [19,46,48,49]:website=""
        if not website and i in web_sources and reg[web_sources[i]]["source_url"].split("/")[2] not in ["edge.pse.com.ph"]:
            if i in profile_sources:website=reg[profile_sources[i]]["source_url"]
        if website and not website.startswith("http"):website="https://"+website
        webref=web_sources.get(i,"S001") if website else ""
        webmode=("BANK_CONTENT_REVIEWED" if i in profile_sources and i!=43 else "REGULATOR_OR_GOVERNMENT_ATTRIBUTED_CONTENT_UNCONFIRMED") if website else "UNCONFIRMED"
        if website:claim(bank,"official_website",website,webref,"Attributed website; content reachability is tracked separately from official attribution.","WEBSITE_ATTRIBUTION")
        else:gap(bank,"official_website","No sufficiently attributable official website reviewed; blank does not mean none exists.","Confirm domain with regulator/bank-signed publication and inspect reachable content.")
        desc=profile_text.get(i,"");pref=profile_sources.get(i,"")
        if desc:claim(bank,"official_description",desc,pref,"Short paraphrase of official profile; no rates, rankings or quality scores adopted.","PROFILE_INFORMATION")
        else:gap(bank,"official_description","No substantive attributable profile reviewed.","Obtain official profile; do not generate description from bank class.")
        branchref={8:"S023",24:"S034",28:"S039"}.get(i,"")
        localaddress="pangasinan" in (d["Address"] or "").lower()
        provinceref={17:"S028",34:"S043"}.get(i,"")
        if branchref:
            presence="PHYSICAL_BRANCH_LISTED_BY_BANK";localref=branchref;localobs=reg[branchref]["relevant_observation"]
        elif localaddress:
            presence="BSP_PANGASINAN_BUSINESS_ADDRESS_ONLY";localref="S001"
            localobs="BSP institution business address in Pangasinan. This supports address association; customer-facing branch activity remains unverified."
        elif provinceref:
            presence="PROVINCE_PRESENCE_CLAIM_ONLY";localref=provinceref;localobs=reg[provinceref]["relevant_observation"]
        elif cls=="Digital Bank":
            presence="DIGITAL_MODEL_LOCAL_ELIGIBILITY_UNCONFIRMED";localref="S001|S002|S018"
            localobs="Digital license model verified; no local branch or particular resident eligibility inferred."
        else:
            presence="UNCONFIRMED_LOCAL_PRESENCE";localref="";localobs="National registration does not prove Pangasinan branches."
        if localref:claim(bank,"pangasinan_scope",presence,localref,localobs,"PANGASINAN_LISTING")
        if not branchref:gap(bank,"pangasinan_branch_operation","No detailed bank-owned local locator reviewed for this bank.","Phase 9C: confirm facility, real address, active operation and independently checked coordinates.","DEFERRED_PHASE9C")
        physical=i in [7,8,9,16,17,22,23,24,26,27,28,31]
        digital="BSP_DIGITAL_BANK_MODEL; PHYSICAL_TOUCHPOINTS_NOT_EXCLUDED" if cls=="Digital Bank" else "NO; BANK_DESCRIBES_BRANCH_NETWORK" if physical else "UNKNOWN"
        digitalref="S001|S002|S018" if cls=="Digital Bank" else pref if physical else ""
        if digitalref:claim(bank,"digital_only_status",digital,digitalref,"Bank license model is separate from kiosk, head-office and local eligibility evidence.","DIGITAL_MODEL")
        if digital=="UNKNOWN":gap(bank,"digital_only_status","Bank class alone does not establish the channel operating model.","Obtain an explicit bank-owned channel/branch model statement.")
        hq="2F BHF Bank Building, Mac Arthur Highway, Dagupan City, Pangasinan" if i==8 else ""
        if hq:claim(bank,"head_office_information",hq,"S023","Explicit Head Office label in bank locator.","HEAD_OFFICE")
        else:gap(bank,"head_office_role","Regulator business address preserved; independent head-office designation not reviewed.","Check institution-signed head-office disclosure.")
        channel="OFFICIAL_DIGITAL_CHANNEL_PUBLISHED; LOCAL_CUSTOMER_ELIGIBILITY_UNCONFIRMED" if i in [7,9,16,20,22,26,31,44,45,46,47] else "UNKNOWN"
        channelref={20:"S016",46:"S016"}.get(i,pref) if channel!="UNKNOWN" else ""
        if channelref:claim(bank,"digital_channel",channel,channelref,"Official publication describes digital channel; Pangasinan coverage is not established.","DIGITAL_CHANNEL")
        if channel=="UNKNOWN":gap(bank,"digital_banking_availability","No scoped attributable digital-channel statement reviewed.","Verify channel and resident eligibility separately; do not infer from national registration.")
        row=dict(canonical_bank_id=bank,existing_bank_name=b["official_name"],existing_legal_name=b["legal_name"],
            verified_official_legal_name=d["Title"],legal_name_scope="Exact BSP registered institution title; not an SEC certificate transcription.",
            common_or_trade_name=b["official_name"],common_name_basis="Existing display label; separate official trade-name registration unverified.",
            existing_classification=b["bank_classification"],bank_classification=cls,current_operating_status=op,
            operating_status_source_ids=opref,operating_evidence_as_of=opdate,operating_status_rationale=reason,
            regulatory_listing_status="LISTED_IN_CURRENT_BSP_DIRECTORY",regulatory_institution_id=k,
            regulatory_record_last_modified=d["Modified"],regulatory_website_verbatim=regweb,
            official_website=website,website_source_ids=webref,website_verification_mode=webmode,
            official_bank_description=desc,profile_source_ids=pref,head_office_information=hq,head_office_source_ids="S023" if hq else "",
            regulator_listed_business_address=d["Address"],business_address_scope="BSP institution address; head-office and customer-facing branch roles separate.",
            pangasinan_presence_status=presence,pangasinan_source_ids=localref,pangasinan_observation=localobs,
            physical_branch_listing_supported="YES" if branchref else "NO",
            local_business_address_or_branch_supported="YES" if localaddress or branchref else "NO",
            branch_current_operation_verified="NO",digital_banking_availability=channel,digital_channel_source_ids=channelref,
            digital_only_status=digital,digital_model_source_ids=digitalref,identity_source_ids="S001",classification_source_ids="S001|S002",
            source_url=reg["S001"]["source_url"],source_organization="Bangko Sentral ng Pilipinas",source_publication_date="",
            source_access_date=DAY,verification_scope="BANK_IDENTITY_AND_STATUS_RESEARCH; NO_OPERATIONAL_RELEASE",
            evidence_validity_period=f"PROPOSED_RECHECK {DAY} through {UNTIL}; source event dates remain unchanged.",
            proposed_valid_from=DAY,proposed_valid_until=UNTIL,reviewer_status=PENDING,approved_reviewer="",approval_date="",
            verification_decision="IDENTITY_AND_CLASS_SUPPORTED; "+("OPERATION_SUPPORTED_AUTOMATED" if opref else "OPERATION_WITHHELD"),
            conflict_notes="",missing_information="")
        banks.append(row)
        if cls!=b["bank_classification"]:
            conflict(bank,"CLASSIFICATION_MISMATCH",b["bank_classification"],cls,"S001|S002","Propose BSP class only; preserve live/original values until separately approved.")
    conflict("SB-021","LEGAL_NAME_AND_SOURCE_NAMING_CONFLICT","Existing and June FCDU: Malayan Bank Savings and Mortgage Bank, Inc.",
        "Current directory and June thrift assets: Malayan Savings Bank, Inc.","S001|S006|S009|S031","Prefer current regulator title in review; name-change instrument/effective date still missing. Do not assert proven rename event.")
    conflict("SB-006","OLD_LEGAL_ANNOTATION_AND_DOMAIN","Existing legal name includes A Rural Bank / classified thrift; BSP website points to One Network Bank.",
        "BSP title BDO Network Bank, Inc., Thrift; current parent-site Network Bank page reviewed.","S001|S002|S006|S021","Preserve both; propose current title/current parent-site URL. No claim of domain retirement or redirect.")
    conflict("SB-024","SIMILAR_NAME_CLOSURE_COLLISION","Generic legacy labels can collide with Bangko Pangasinan.",
        "Closure names Bangko Pangasinan; SB-024 Pangasinan Bank separately listed and publishes recent activity.","S001|S010|S011|S034|S035","Do not apply closure to SB-024; keep generic legacy labels unresolved.")
    conflict("SB-008","CONTACT_REUSE_ACROSS_INSTITUTIONS","BSP BDA BHF and BINHI rows reuse domain/contact cells.",
        "Separate legal institutions cannot be merged on reused contacts.","S001|S008|S023","Use bank-specific regulator Id, not contact equality.")
    conflict("LEGACY:family-savings-bank","GENERIC_LEGACY_LABEL","Family Savings Bank","Official merger concerns BPI Family Savings Bank.","S013","Conditional successor only; original label provenance missing.")
    conflict("LEGACY:pr-bank","GENERIC_ABBREVIATED_LABEL","PR Bank","Official merger concerns PR Savings / Philippine Resources Savings Banking Corporation.","S015","Conditional City Savings successor only; original acronym provenance missing.")
    conflict("SB-022","GROUP_VERSUS_LOCAL_WEBSITE","BSP lists maybank2u.com.","Philippine corporate profile uses maybank.com.ph.","S001|S032","Keep group and local URLs separately; no ownership dispute assumed.")
    gap("SB-021","legal_name_change_effective_date","Official sources use older and newer legal titles without reviewed change instrument.","Obtain SEC/BSP formal name-change notice.")
    gap("SB-019","website_ownership","Self-published site matches name/address but has a placeholder contact value.","Confirm domain independently; exclude from verified website count.")
    for b in banks:
        b["conflict_notes"]=" | ".join(x["conflict_id"]+": "+x["conflict_type"] for x in conflicts if x["canonical_bank_id"]==b["canonical_bank_id"])
        b["missing_information"]=" | ".join(x["field"]+": "+x["status"] for x in missing if x["canonical_bank_id"]==b["canonical_bank_id"])
    legacy=[
        ("family-savings-bank","Family Savings Bank","AMBIGUOUS_IDENTITY","SB-009","CONDITIONAL_SUCCESSOR","S013","2022-01-01","BPI qualifier is absent from original label."),
        ("bank-of-pangasinan","Bank of Pangasinan","AMBIGUOUS_IDENTITY","","NONE","S001|S010|S011|S035","","Similar names do not prove identity; closed Bangko Pangasinan is distinct."),
        ("pr-bank","PR Bank","AMBIGUOUS_IDENTITY","SB-013","CONDITIONAL_SUCCESSOR","S015","2019-02-28","PR Bank acronym is insufficient to identify PR Savings."),
        ("rural-bank-of-pangasinan","Rural Bank of Pangasinan","AMBIGUOUS_IDENTITY","","NONE","S001|S010|S011","","Bank class plus province does not identify a unique legal institution."),
        ("rural-bank-of-san-fabian","Rural Bank of San Fabian","HISTORICAL_BANK_ABSORBED","SB-028","SUPPORTED_SUCCESSOR_PROPOSAL","S014","2016-11-23","Producers official history confirms Pangasinan bank and SEC merger approval. Successor is not same legal identity.")]
    unresolved=[dict(legacy_bank_id=k,original_legacy_bank_name=name,existing_live_bank_id="",existing_live_mapping_status="UNRESOLVED",
        research_outcome=state,proposed_successor_canonical_bank_id=target,relationship=rel,source_ids=refs,
        source_urls="|".join(reg[s]["source_url"] for s in refs.split("|")),relevant_observation=obs,source_event_date=dt,
        actual_access_date=DAY,proposed_valid_from=DAY,proposed_valid_until=UNTIL,reviewer_status=PENDING,approved_mapping="NO",
        live_mapping_changed="NO",preference_values_preserved="YES",required_follow_up="Approve any successor relation separately; never automatically replace user preferences.")
        for k,name,state,target,rel,refs,dt,obs in legacy]
    proposals=[]
    for i,b in enumerate(banks,1):
        candidate=b["current_operating_status"]=="Verified operating" and i not in [6,21,22,24]
        disposition="REVIEW_CANDIDATE_ONLY" if candidate else "WITHHELD_IDENTITY_OR_WEBSITE_REVIEW" if b["current_operating_status"]=="Verified operating" else "WITHHELD_INSUFFICIENT_OPERATION"
        proposals.append(dict(canonical_bank_id=b["canonical_bank_id"],proposed_legal_name=b["verified_official_legal_name"],
            proposed_classification=b["bank_classification"],research_operating_status=b["current_operating_status"],
            disposition=disposition,is_review_candidate="YES" if candidate else "NO",proposed_evidence_scope="CURRENT_BANK_OPERATION",
            identity_source_ids="S001",classification_source_ids="S001|S002",operating_source_ids=b["operating_status_source_ids"],
            proposed_verified_on=DAY if candidate else "",proposed_valid_until=UNTIL if candidate else "",proposed_reviewer="",
            reviewer_status=PENDING,live_schema_eligible_now="NO",live_operational_release_authorized="NO",
            required_before_release="Human evidence approval, approved reviewer/validity, issue review, isolated release/expiry tests and separate live-release authorization.",
            open_issues=b["conflict_notes"]+" | "+b["missing_information"],recommendation_eligible="NO",
            recommendation_limitation="No verified service, product, fee, rate, customer-quality or branch-coordinate evidence supplied by Phase 9A.",
            promotion_sql_included="NO",live_records_written=0))
    csvout("bank_identity_verification.csv",banks)
    groups={
        "bank_operating_status.csv":["canonical_bank_id","existing_bank_name","current_operating_status","operating_status_source_ids","operating_evidence_as_of","operating_status_rationale","regulatory_listing_status","regulatory_record_last_modified","source_access_date","reviewer_status","verification_decision","proposed_valid_from","proposed_valid_until","conflict_notes"],
        "bank_classification_verification.csv":["canonical_bank_id","existing_bank_name","existing_classification","bank_classification","regulatory_institution_id","classification_source_ids","regulatory_record_last_modified","source_access_date","reviewer_status","conflict_notes"],
        "bank_profile_verification.csv":["canonical_bank_id","existing_bank_name","verified_official_legal_name","legal_name_scope","common_or_trade_name","common_name_basis","official_website","website_source_ids","website_verification_mode","regulatory_website_verbatim","official_bank_description","profile_source_ids","head_office_information","head_office_source_ids","regulator_listed_business_address","business_address_scope","source_access_date","reviewer_status","missing_information"],
        "pangasinan_scope_verification.csv":["canonical_bank_id","existing_bank_name","pangasinan_presence_status","pangasinan_source_ids","pangasinan_observation","physical_branch_listing_supported","local_business_address_or_branch_supported","branch_current_operation_verified","digital_banking_availability","digital_channel_source_ids","digital_only_status","digital_model_source_ids","source_access_date","reviewer_status","proposed_valid_from","proposed_valid_until"]}
    for name,fields in groups.items():csvout(name,banks,fields)
    for name,rows in [("unresolved_bank_identity_review.csv",unresolved),("official_source_registry.csv",sources),("evidence_conflicts.csv",conflicts),("missing_information.csv",missing),("proposed_operational_release.csv",proposals),("evidence/field_claims.csv",claims)]:csvout(name,rows)
    summary=dict(bank_identities_reviewed=len(banks),supported_operating_status=sum(bool(b["operating_status_source_ids"]) for b in banks),
        current_operation_insufficient=sum(not b["operating_status_source_ids"] for b in banks),canonical_banks_confirmed_closed=0,canonical_banks_confirmed_absorbed=0,
        canonical_banks_with_documented_historical_rename=1,external_closed_bank_disambiguated=1,legacy_supported_merger_successor_proposals=1,
        classifications_verified=len(banks),classifications=dict(Counter(b["bank_classification"] for b in banks)),
        classification_discrepancies=sum(b["existing_classification"]!=b["bank_classification"] for b in banks),
        official_websites_attributed=sum(bool(b["official_website"]) for b in banks),
        official_website_content_reviewed=sum(b["website_verification_mode"]=="BANK_CONTENT_REVIEWED" for b in banks),
        official_descriptions_reviewed=sum(bool(b["official_bank_description"]) for b in banks),
        pangasinan_address_or_branch_supported=sum(b["local_business_address_or_branch_supported"]=="YES" for b in banks),
        pangasinan_bank_owned_branch_lists=3,pangasinan_province_only_claims=2,independently_confirmed_active_local_branches=0,
        unresolved_legacy_reviewed=5,research_supported_successor_relationships=1,ambiguous_legacy_identifiers=4,live_legacy_mappings_added=0,
        official_documents_reviewed=sum(s["access_status"]=="REVIEWED" for s in sources),registered_source_urls=len(sources),
        non_supporting_access_attempts=sum(s["access_status"]!="REVIEWED" for s in sources),
        conflict_records=len(conflicts),conflicted_canonical_banks=len({x["canonical_bank_id"] for x in conflicts if x["canonical_bank_id"].startswith("SB-")}),
        missing_information_items=len(missing),proposed_review_candidates=sum(p["is_review_candidate"]=="YES" for p in proposals),
        review_dispositions=dict(Counter(p["disposition"] for p in proposals)),access_date=DAY,proposed_recheck_date=UNTIL,
        human_approvals=0,live_writes=0,phase9b_started=False)
    write(OUT/"evidence/research_summary.json",summary)
    obs=["# Source observations","","Accessed 27 November 2026 (Asia/Taipei). Short researcher paraphrases; human approvals remain pending.",
        "Publication date blanks mean unknown. Search snippets and failed pages are not verification. Field-specific ownership and scope are recorded in field_claims.csv.",""]
    for s in sources:
        obs.extend([f"## {s['source_id']}: {s['source_title']}",f"\n[{s['source_organization']}]({s['source_url']})",
            f"\nAccess: {s['access_status']}; evidence as of: {s['evidence_as_of_date'] or 'unstated'}; publication: {s['source_publication_date'] or 'unknown'}.",
            "\n"+s["relevant_observation"],"\n"+s["limitations"],""])
    (OUT/"evidence/SOURCE_OBSERVATIONS.md").write_text("\n".join(obs),encoding="utf-8")
    return summary

if __name__=="__main__":
    print(json.dumps(build(),indent=2))
