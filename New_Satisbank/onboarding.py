"""Database catalogs, compatibility reading and transactional onboarding preferences."""
from collections import defaultdict
from dataclasses import dataclass
import json
import re

OTHER = "Other"
UNSURE = "Not sure yet"
NO_ACCESS = "No specific preference"
ACCESS = ["Physical bank branches", "Nearby ATMs", "Mobile banking applications", "Online banking websites", NO_ACCESS]
RATINGS = {"service_quality":"Service quality importance", "trust_security":"Trust and security importance",
           "digital_banking":"Digital banking importance"}
SCALE = ["Not important at all","Slightly important","Moderately important","Very important","Extremely important"]
GROUPS = ["current_banks","services","preferences","accessibility"]
TEXT_FIELDS = ["other_bank","other_service"]
LABELS = dict(client_type="Client type",current_banks="Current banks",services="Preferred services",
              preferences="Banking priorities",**RATINGS,accessibility="Preferred accessibility")


class CatalogUnavailable(Exception):
    pass


def pairs(cur,sql):
    cur.execute(sql)
    return dict(cur.fetchall())


def canonical_banks(cur):
    return pairs(cur,"SELECT bank_id,official_name FROM sb_bank_identities ORDER BY official_name,bank_id")


def canonical_services(cur):
    return pairs(cur,"SELECT service_id,service_name FROM sb_service_categories ORDER BY service_name,service_id")


def compatibility_mappings(cur):
    cur.execute("""SELECT question_code,original_value,mapping_status,COALESCE(bank_id,service_id,canonical_value)
                   FROM sb_onboarding_option_mappings ORDER BY question_code,canonical_value,original_value""")
    result=defaultdict(dict)
    for question,value,status,target in cur.fetchall():
        result[question][value]=target if status=="RESOLVED" else None
    return result


@dataclass
class Catalog:
    banks: dict
    services: dict
    priorities: dict
    mappings: dict
    bank_aliases: dict
    service_aliases: dict

    def resolve_bank(self,value):
        if value in self.banks:
            return value
        if value in self.mappings["Q2"]:
            return self.mappings["Q2"][value]
        return self.bank_aliases.get(value.casefold())

    def resolve_service(self,value):
        if value in self.services:
            return value
        if value in self.mappings["Q3"]:
            return self.mappings["Q3"][value]
        return self.service_aliases.get(re.sub(r"[^a-z0-9]","",value.casefold()))


def load_catalog(conn):
    with conn.cursor() as cur:
        banks=canonical_banks(cur)
        services=canonical_services(cur)
        mappings=compatibility_mappings(cur)
        priorities={code:label for label,code in mappings["Q4"].items() if code}
        cur.execute("SELECT normalized_alias,alias_value,bank_id FROM sb_bank_aliases")
        aliases=defaultdict(set)
        for slug,name,bank in cur.fetchall():
            for value in (slug,name):
                aliases[value.casefold()].add(bank)
        cur.execute("SELECT legacy_bank_id,legacy_bank_name,bank_id FROM sb_legacy_bank_crosswalk")
        for slug,name,bank in cur.fetchall():
            for value in (slug,name):
                aliases[value.casefold()].add(bank)
        bank_aliases={key:next(iter(ids)) for key,ids in aliases.items() if len(ids)==1}
        service_aliases=pairs(cur,"SELECT alias_normalized,service_id FROM sb_service_aliases")
    if not banks or not services or len(priorities)!=10 or not mappings["Q2"] or not mappings["Q3"]:
        raise CatalogUnavailable("Incomplete onboarding catalog")
    return Catalog(banks,services,priorities,mappings,bank_aliases,service_aliases)


def unique(values):
    return list(dict.fromkeys(values))


def normalize(raw,catalog):
    """Read a saved document without writing. Unmapped strings keep their exact spelling."""
    if raw.get("version",1) not in (1,2):
        raise CatalogUnavailable("Unsupported preference version")
    if raw.get("version")==2:
        return raw["onboarding"]
    answers={k:str(raw.get(k,"")) for k in ["client_type",*RATINGS,*TEXT_FIELDS]}
    legacy={}
    for name,resolve in [("current_banks",catalog.resolve_bank),("services",catalog.resolve_service),
                         ("preferences",catalog.mappings["Q4"].get),
                         ("accessibility",lambda v:v if v in ACCESS else None)]:
        values=[]
        unmatched=[]
        for original in raw.get(name,[]):
            if (name=="current_banks" and original==OTHER) or (name=="services" and original in (OTHER,UNSURE)):
                values.append(original)
                continue
            target=resolve(original)
            (values if target else unmatched).append(target or original)
        answers[name]=unique(values)
        legacy[name]=unique(unmatched)
    answers["legacy"]=legacy
    return answers


def read_form(form,legacy):
    answers={k:form.getlist(k) for k in GROUPS}
    answers.update({k:form.get(k,"").strip() for k in ["client_type",*RATINGS,*TEXT_FIELDS]})
    answers["legacy"]=legacy
    if answers["client_type"]=="prospective":
        answers["current_banks"]=[]
        answers["other_bank"]=""
    for group,key in [("current_banks","other_bank"),("services","other_service")]:
        if OTHER not in answers[group]:
            answers[key]=""
    return answers


def validate(answers,catalog,form):
    errors=[]
    if any(len(form.getlist(k))>1 for k in ["client_type",*RATINGS,*TEXT_FIELDS,"intent"]):
        errors.append("Submit one value for each single-answer question.")
    if answers["client_type"] not in ("existing","prospective"):
        errors.append("Choose a client type.")
    choices={"current_banks":set(catalog.banks)|{OTHER},"services":set(catalog.services)|{OTHER,UNSURE},
             "preferences":set(catalog.priorities),"accessibility":set(ACCESS)}
    for group,allowed in choices.items():
        selected=answers[group]
        if len(selected)!=len(set(selected)) or not set(selected)<=allowed:
            errors.append("Choose distinct listed options for "+LABELS[group].lower()+".")
        if not selected and not answers["legacy"].get(group) and (group!="current_banks" or answers["client_type"]=="existing"):
            errors.append("Choose at least one option for "+LABELS[group].lower()+".")
    for group,key,label in [("current_banks","other_bank","bank"),("services","other_service","service")]:
        if OTHER in answers[group] and not 1<=len(answers[key])<=120:
            errors.append("Enter an other "+label+" name of 1 to 120 characters.")
    if UNSURE in answers["services"] and len(answers["services"])!=1:
        errors.append("Select Not sure yet on its own.")
    if NO_ACCESS in answers["accessibility"] and len(answers["accessibility"])!=1:
        errors.append("Select No specific preference on its own.")
    for key,label in RATINGS.items():
        if answers[key] not in ("1","2","3","4","5"):
            errors.append("Choose an importance from 1 to 5 for "+label.lower()+".")
    return errors


def readable(answers,catalog):
    report={"client_type":{"existing":"Existing bank client","prospective":"Prospective bank client"}.get(answers["client_type"],"")}
    for group,labels in [("current_banks",catalog.banks),("services",catalog.services),("preferences",catalog.priorities),("accessibility",{})]:
        report[group]=[labels.get(v,v) for v in answers[group]]
        other=answers.get({"current_banks":"other_bank","services":"other_service"}.get(group,""))
        if OTHER in answers[group] and other:
            report[group]=[("Other — "+other) if v==OTHER else v for v in report[group]]
        if group=="current_banks" and answers["client_type"]=="prospective":
            report[group]=[]
    for key in RATINGS:
        value=str(answers[key])
        report[key]=value+" — "+SCALE[int(value)-1] if value in ("1","2","3","4","5") else ""
    return report


def saved_document(answers,old,catalog):
    # Keep the original v1 document available after an intentional edit.
    archive=old.get("legacy_original") if old.get("version")==2 else old or None
    profile={**answers,**{k:int(answers[k]) for k in RATINGS}}
    document=dict(client_type=answers["client_type"],current_banks=list(answers["current_banks"]),
                  preferences=[catalog.priorities[v] for v in answers["preferences"]],accessibility=answers["accessibility"],
                  services=[catalog.services.get(v,v) for v in answers["services"]],**{k:str(answers[k]) for k in RATINGS},
                  version=2,onboarding=profile)
    if archive:
        document["legacy_original"]=archive
    return document


def fetch_preferences(conn,user_id,lock=False):
    with conn.cursor() as cur:
        # Serialize by account, including the first submission before a preference row exists.
        cur.execute("SELECT onboarding_completed FROM users WHERE id=%s"+(" FOR UPDATE" if lock else ""),(user_id,))
        account=cur.fetchone()
        if account is None:
            raise LookupError("Account unavailable")
        cur.execute("SELECT responses,updated_at FROM user_preferences WHERE user_id=%s",(user_id,))
        row=cur.fetchone()
    return (json.loads(row[0]) if row else {}),bool(account[0]),row[1] if row else None


def save_preferences(conn,user_id,document):
    from notification_service import enabled,queue_event,semantic
    event=None
    if enabled():
        previous,completed,_=fetch_preferences(conn,user_id,lock=True)
        catalog=load_catalog(conn)
        if not completed:event="onboarding_completed"
        elif semantic(normalize(previous,catalog))!=semantic(normalize(document,catalog)):
            event="preferences_updated"
    with conn.cursor() as cur:
        cur.execute("""INSERT INTO user_preferences(user_id,responses) VALUES (%s,%s)
                       ON DUPLICATE KEY UPDATE responses=VALUES(responses)""",(user_id,json.dumps(document,ensure_ascii=False)))
        cur.execute("UPDATE users SET onboarding_completed=1 WHERE id=%s",(user_id,))
    if event:queue_event(conn,user_id,event)
    conn.commit()


def get_user_preferences(conn,user_id):
    """Call with the authenticated session ID. Returns a read-only view for application consumers."""
    catalog=load_catalog(conn)
    raw,completed,updated=fetch_preferences(conn,user_id)
    answers=normalize(raw,catalog)
    return dict(answers=answers,display=readable(answers,catalog),legacy=answers["legacy"],
                importance_weights={k:int(answers[k]) for k in RATINGS if str(answers[k]) in ("1","2","3","4","5")},
                completed=completed,updated_at=updated)

