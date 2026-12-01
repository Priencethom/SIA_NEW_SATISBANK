"""User-approved Comparison presentation bands; Phase 7 scoring is unchanged."""
from decimal import Decimal
from recommendation_config import DEFAULT
from recommendation_engine import number
FLAG_POLICY_APPROVED=True
BEST_MATCH=Decimal("75")
SUITABLE_MATCH=Decimal("60")
COPY={
    "best":("Best Recommended","The bank that best matches your banking preferences among the selected banks."),
    "alternative":("Good Alternative","A suitable bank that matches several of your banking preferences."),
    "less":("Less Suitable","A bank that has a lower match with your specific banking preferences. This does not assess bank safety."),
    "insufficient":("Insufficient Data","There is not enough verified information to determine how well this bank matches your banking preferences."),
    "pending":("Classification Pending","An eligible preference score is available; presentation bands require approval.")
}
def flags(result,selected):
    eligible={r["bank_id"]:r for r in result.get("results",[]) if r.get("qualified") is True
        and number(r.get("score")) is not None and 0<=number(r["score"])<=100
        and number(r.get("coverage")) is not None and number(r["coverage"])>=DEFAULT.minimum_coverage
        and r.get("supported_count",0)>=DEFAULT.minimum_assessable_criteria}
    if result.get("state")!="available":eligible={}
    scores=[number(eligible[bank]["score"]) for bank in selected if bank in eligible]
    highest=max(scores) if scores else None
    evaluated={r["bank_id"]:r for r in result.get("evaluated",[])}
    output={}
    for bank in selected:
        item=eligible.get(bank)
        state="insufficient"
        if item:
            score=number(item["score"])
            if not FLAG_POLICY_APPROVED:state="pending"
            elif score>=BEST_MATCH and score==highest:state="best"
            elif score>=SUITABLE_MATCH:state="alternative"
            else:state="less"
        label,explanation=COPY[state]
        matched=[c for c in (item or {}).get("criteria",[]) if c["state"] in ("matched","partially_matched")]
        if matched:explanation+=" Supported matches: "+", ".join(c["label"] for c in matched[:2])+"."
        assessed=item or evaluated.get(bank)
        output[bank]=dict(state=state,label=label,explanation=explanation,
            score=item["score"] if item else None,coverage=assessed.get("coverage") if assessed else None,
            matched=matched[:3],
            unmatched=[c for c in (assessed or {}).get("criteria",[]) if c["state"]=="confirmed_not_matched"][:3],
            missing=[c for c in (assessed or {}).get("criteria",[]) if c["state"] in ("unknown","unsupported")][:3])
    return output
