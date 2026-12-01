"""Prioritize topics separately for events and books using explicit heuristics."""

def rank_topics(topics, kind, limit=10):
    if kind not in ('event','book'):
        raise ValueError('Unknown initiative type')
    ranked=[]
    for t in topics:
        if t['interested_members']<5:
            continue
        current=t["current_interest"]
        future=t['forecast_interest']
        demand=current if future is None else future
        gap=max(0,t['goal_rate']-t['skill_rate'])
        growth=max(0,demand-current)
        supply=t[kind+'_supply']
        # Supply proxy only: counts, not quality, availability or reach.
        score=(0.65*demand+0.20*gap+0.15*growth)/(1+0.25*supply)
        ranked.append({'topic_id':t['topic_id'],'topic_name':t['topic_name'],'initiative_type':kind,'priority_score':score,'current_interest':current,'forecast_interest':future,'growth':growth,'goal_skill_gap':gap,'available_services':supply,'direction':t['direction'],'evidence':t['method'],'interested_members':t['interested_members']})
    return sorted(ranked,key=lambda x:(-x['priority_score'],x['topic_id']))[:limit]
